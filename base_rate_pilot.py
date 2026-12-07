#!/usr/bin/env python3
"""base_rate_pilot.py v1.0 -- how often is a strict duel on the board in real games?

QUESTION.  In positions that actually occur in real games (Lichess CC0 database), what fraction are strict duels
for the side to move?  Reported per 100,000 positions and per game.  A PILOT: one sample, one source, descriptive.

PRE-REGISTERED DEFINITIONS (fixed before this script was run on real games; do not tune after seeing results)
  Position    every position reached after a move (ply 1, 2, 3, ...) of each sampled game, except the final one
              (game over).  The starting position is not counted.  Both sides' positions count.
  Colour      when Black is to move the position is mirrored (board flipped, colours swapped), which is an exact
              symmetry, so the side to move is always called "White".
  Eligible    White (the side to move) is not in check.  Positions where the mover is in check are counted
              separately and are in no denominator (the project predicate is defined for a mover not in check).
  Strict duel (the project predicate, full chess rules including pawns, castling, en passant, promotion):
              1. no root move mates in 1;  2. no LOUD root (check or capture) forces mate in at most 2;
              3. >= 1 QUIET root forces mate in exactly 2;  4. >= 1 CHECKING root forces mate in exactly 3.
              Same as corner_window.classify.  "Forces mate in n" = oracle.Solver.len_after(...) == n.
  Method      NO ENGINE.  Cheap necessary conditions are tested first, in this order, with the project oracle's
              Solver (so they are exact for the predicate, not approximations):
                 mate_in_1            -> not a duel
                 no_quiet_mate_in_2   -> not a duel
                 no_checking_mate_in_3-> not a duel
              every position that survives all three gets the full corner_window.classify verdict, and that
              verdict is the one reported (DUEL, loud_mate_in_2, or UNKNOWN if the solver budget runs out).
  Validation  (a) before sampling, every position of --gate must come out DUEL, in both colours (the mirror path),
              and built-in controls must come out as expected; any failure exits 2.
              (b) during the run, a deterministic 1-in-V subsample of distinct positions (V = --validate-every)
              also gets the full corner_window.classify; any disagreement on duel / not duel is reported and the
              results are marked NOT INTERPRETABLE (exit 2).  UNKNOWN full verdicts are counted, not compared.
  Sampling    games are read in file order from the source; every STRIDE-th game is kept (--stride) until
              --max-games are kept.  Optional filters: --min-elo (both players), --min-plies.  The sample is NOT
              random over the month; it is the next games in the file.
  Statistics  rate per 100,000 eligible positions with a Wilson 95% interval treating positions as independent
              (they are not: positions in one game are correlated, and many early positions repeat across games);
              duels per game with a 95% interval from a bootstrap over games (2000 resamples, seed 1).  With zero
              hits the upper bound is the rule of three.  Strata (time control, ply, piece count) are descriptive.
  Limits      Lichess players are not a normal game population; time control and rating change the rate.  A duel on
              the board is not a duel that was found or played.  UNKNOWN positions are counted but not assigned.

USAGE   python base_rate_pilot.py --source SRC --oracle oracle.py --gate GATE.json --outdir NEW_DIR
            [--max-games 500] [--stride 1] [--min-elo 0] [--min-plies 10] [--workers 6]
            [--budget 5000000] [--validate-every 200]
SRC     a local .pgn, .pgn.bz2 or .pgn.zst file, or an https:// URL of a .pgn.zst (streamed: only as much as is
        needed is downloaded; needs   pip install zstandard   ).
GATE    JSON list of {"id","fen"} positions that must all be strict duels (white to move).
Imports corner_window.py (same folder).  Output (NEW directory, refused if it exists): per_game.csv, duels.csv,
results.json, findings.md, run_provenance.json, SHA256SUMS.txt.
Evidence status: a sandbox run is a hypothesis; a run on the project machine with the project oracle is the finding.
"""
import argparse
import bz2
import csv
import hashlib
import io
import json
import math
import os
import platform
import random
import sys
import time
import urllib.request
from collections import Counter, defaultdict
from multiprocessing import Pool

import chess
import chess.pgn
import corner_window as cw

VERSION = "1.0"
ELIGIBLE_CODES = ("mate_in_1", "no_quiet_mate_in_2", "no_checking_mate_in_3", "loud_mate_in_2", "DUEL", "UNKNOWN")
CTL = {}            # per-process settings
CACHE = {}          # per-process cache: normalised EPD -> (code, extra)


def _init(oracle_path, budget, validate_every):
    cw._init(oracle_path, budget)
    CTL["budget"] = budget
    CTL["V"] = validate_every


# ------------------------------------------------------------------ the position judge
def normalise(board):
    """return (white_to_move_board, mirrored)"""
    if board.turn == chess.WHITE:
        return board.copy(), False
    return board.mirror(), True


def judge_white(b):
    """b: white to move.  returns (code, info).  codes: INELIGIBLE, mate_in_1, no_quiet_mate_in_2,
    no_checking_mate_in_3, loud_mate_in_2, DUEL, UNKNOWN.  info: dict (keys for DUEL)."""
    if b.is_check():
        return "INELIGIBLE", {}
    roots = list(b.legal_moves)
    if not roots:
        return "INELIGIBLE", {}
    S = cw.O.Solver(CTL["budget"])
    try:
        for mv in roots:
            b.push(mv)
            mate = b.is_checkmate()
            b.pop()
            if mate:
                return "mate_in_1", {}
        quiet2 = False
        for mv in roots:
            if b.gives_check(mv) or b.is_capture(mv):
                continue
            if S.len_after(b, mv, 2) == 2:
                quiet2 = True
                break
        if not quiet2:
            return "no_quiet_mate_in_2", {}
        chk3 = False
        for mv in roots:
            if b.gives_check(mv) and S.len_after(b, mv, 3) == 3:
                chk3 = True
                break
        if not chk3:
            return "no_checking_mate_in_3", {}
    except cw.O.BudgetExceeded:
        return "UNKNOWN", {"stage": "prefilter"}
    r = cw.classify(b.fen())
    if r["status"] == "DUEL":
        rows = r["roots"]
        return "DUEL", {"quiet_keys": sorted(u for u, (L, loud, chk) in rows.items() if L == 2 and not loud),
                        "check_keys": sorted(u for u, (L, loud, chk) in rows.items() if chk and L == 3)}
    if r["status"] == "UNKNOWN":
        return "UNKNOWN", {"stage": "classify"}
    if r["status"] == "NOT_DUEL":
        return r["code"], {}
    return "UNKNOWN", {"stage": "classify:" + str(r["status"]) + "/" + str(r.get("code"))}


def judge_cached(board):
    b, mirrored = normalise(board)
    key = b.epd()
    hit = CACHE.get(key)
    if hit is None:
        code, info = judge_white(b)
        v = None
        V = CTL.get("V", 0)
        if V and int(hashlib.sha1(key.encode()).hexdigest()[:8], 16) % V == 0 and code != "INELIGIBLE":
            full = cw.classify(b.fen())
            v = {"full_status": full["status"], "full_code": full.get("code")}
            if full["status"] in ("DUEL", "NOT_DUEL"):
                v["agree"] = int((full["status"] == "DUEL") == (code == "DUEL"))
            else:
                v["agree"] = None
        hit = (code, info, v, key)
        CACHE[key] = hit
        fresh = True
    else:
        fresh = False
    return hit, mirrored, b, fresh


def do_game(task):
    gid, hdr, fens = task
    t0 = time.time()
    rows, duels, vals = [], [], []
    for ply, fen in fens:
        board = chess.Board(fen)
        (code, info, v, key), mirrored, b, fresh = judge_cached(board)
        npieces = len(board.piece_map())
        rows.append((ply, npieces, code, int(fresh)))
        if code == "DUEL":
            duels.append({"game": gid, "site": hdr.get("Site", ""), "ply": ply, "mirrored": int(mirrored),
                          "fen": fen, "fen_white_to_move": b.fen(), "pieces": npieces,
                          "has_pawns": int(bool(board.pawns)),
                          "castling_rights": int(bool(board.castling_rights)),
                          "quiet_keys": " ".join(info["quiet_keys"]), "check_keys": " ".join(info["check_keys"])})
        if v is not None and fresh:
            vals.append({"game": gid, "ply": ply, "fen_white_to_move": b.fen(), "mine": code, **v})
    return gid, hdr, rows, duels, vals, round(time.time() - t0, 2)


# ------------------------------------------------------------------ source reading
class Tee:
    """wraps a binary stream: counts bytes and hashes them"""
    def __init__(self, raw):
        self.raw = raw
        self.n = 0
        self.h = hashlib.sha256()

    def read(self, k=-1):
        d = self.raw.read(k)
        self.n += len(d)
        self.h.update(d)
        return d


def open_source(src):
    """returns (text_stream, tee_or_None)"""
    if src.lower().startswith(("http://", "https://")):
        try:
            import zstandard
        except ImportError:
            sys.exit("STOP: streaming a .pgn.zst needs   pip install zstandard")
        req = urllib.request.Request(src, headers={"User-Agent": "einstellung-chess-base-rate-pilot/1.0"})
        tee = Tee(urllib.request.urlopen(req, timeout=120))
        rd = zstandard.ZstdDecompressor().stream_reader(tee, read_across_frames=True)
        return io.TextIOWrapper(rd, encoding="utf-8", errors="replace"), tee
    if src.lower().endswith(".zst"):
        try:
            import zstandard
        except ImportError:
            sys.exit("STOP: reading a .pgn.zst needs   pip install zstandard")
        tee = Tee(open(src, "rb"))
        rd = zstandard.ZstdDecompressor().stream_reader(tee, read_across_frames=True)
        return io.TextIOWrapper(rd, encoding="utf-8", errors="replace"), tee
    if src.lower().endswith(".bz2"):
        return io.TextIOWrapper(bz2.open(src, "rb"), encoding="utf-8", errors="replace"), None
    return open(src, encoding="utf-8", errors="replace"), None


def event_class(ev):
    e = (ev or "").lower()
    for k in ("ultrabullet", "bullet", "blitz", "rapid", "classical", "correspondence"):
        if k in e:
            return k
    return "other"


def games(stream, a):
    """yield (gid, headers, [(ply, fen)...]) for kept games"""
    idx = kept = 0
    while kept < a.max_games:
        idx += 1
        if (idx - 1) % a.stride != 0:
            if not chess.pgn.skip_game(stream):
                return
            continue
        g = chess.pgn.read_game(stream)
        if g is None:
            return
        h = dict(g.headers)
        try:
            if a.min_elo and (int(h.get("WhiteElo", "0")) < a.min_elo or int(h.get("BlackElo", "0")) < a.min_elo):
                continue
        except ValueError:
            continue
        b = g.board()
        fens = []
        ply = 0
        for mv in g.mainline_moves():
            b.push(mv)
            ply += 1
            if b.is_game_over(claim_draw=False):
                break
            fens.append((ply, b.fen()))
        if ply < a.min_plies or not fens:
            continue
        kept += 1
        yield h.get("Site", f"game{idx}"), h, fens


# ------------------------------------------------------------------ statistics
def wilson(k, n, z=1.959964):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def boot_mean(vals, B=2000, seed=1):
    if not vals:
        return (float("nan"), float("nan"))
    rnd = random.Random(seed)
    n = len(vals)
    ms = sorted(sum(vals[rnd.randrange(n)] for _ in range(n)) / n for _ in range(B))
    return (ms[int(0.025 * B)], ms[int(0.975 * B) - 1])


def per100k(k, n):
    return 100000.0 * k / n if n else float("nan")


def piece_bucket(n):
    for hi, name in ((6, "<=6"), (10, "7-10"), (16, "11-16"), (24, "17-24"), (32, "25-32")):
        if n <= hi:
            return name
    return ">32"


def ply_bucket(p):
    for hi, name in ((20, "1-20"), (40, "21-40"), (60, "41-60")):
        if p <= hi:
            return name
    return "61+"


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


# ------------------------------------------------------------------ gate
CONTROLS = [
    ("start position", chess.STARTING_FEN, "no_quiet_mate_in_2"),
    ("back-rank mate in 1", "6k1/5ppp/8/8/8/8/8/R3K3 w - - 0 1", "mate_in_1"),
    ("white in check", "4k3/8/8/8/8/8/4r3/4K3 w - - 0 1", "INELIGIBLE"),
]


def run_gate(gate_path):
    problems = []
    for name, fen, want in CONTROLS:
        code, _ = judge_white(chess.Board(fen))
        if code != want:
            problems.append(f"control '{name}': expected {want}, got {code}")
    gate = cw.read_input(gate_path)
    for p in gate:
        for colour in ("as_given", "mirrored_to_black"):
            bd = chess.Board(p["fen"])
            if colour == "mirrored_to_black":
                bd = bd.mirror()
            b, _ = normalise(bd)
            code, _ = judge_white(b)
            if code != "DUEL":
                problems.append(f"gate {p['id']} ({colour}): expected DUEL, got {code}")
    return gate, problems


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--source", required=True)
    ap.add_argument("--oracle", required=True)
    ap.add_argument("--gate", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--max-games", type=int, default=500)
    ap.add_argument("--stride", type=int, default=1)
    ap.add_argument("--min-elo", type=int, default=0)
    ap.add_argument("--min-plies", type=int, default=10)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--budget", type=int, default=5_000_000)
    ap.add_argument("--validate-every", type=int, default=200)
    a = ap.parse_args()
    if os.path.exists(a.outdir):
        sys.exit(f"STOP: {a.outdir} already exists; choose a new name (evidence is never overwritten).")
    _init(a.oracle, a.budget, 0)
    gate, problems = run_gate(a.gate)
    print(f"gate: {len(gate)} positions x 2 colours + {len(CONTROLS)} controls -> "
          f"{'PASS' if not problems else 'FAIL'}", flush=True)
    if problems:
        for p in problems:
            print("  GATE PROBLEM:", p)
        print("GATE FAILED: nothing was sampled.")
        sys.exit(2)
    _init(a.oracle, a.budget, a.validate_every)
    os.makedirs(a.outdir)
    out = lambda n: os.path.join(a.outdir, n)
    stream, tee = open_source(a.source)
    t_start = time.time()

    def gen():
        for gid, h, fens in games(stream, a):
            yield gid, h, fens

    pg_f = open(out("per_game.csv"), "w", newline="", encoding="utf-8")
    pg = csv.writer(pg_f)
    pg.writerow(["site", "event", "white_elo", "black_elo", "plies", "positions", "eligible", "duels", "unknown",
                 "secs"])
    du_f = open(out("duels.csv"), "w", newline="", encoding="utf-8")
    dcols = ["game", "site", "ply", "mirrored", "pieces", "has_pawns", "castling_rights", "quiet_keys", "check_keys",
             "fen", "fen_white_to_move"]
    du = csv.DictWriter(du_f, fieldnames=dcols, extrasaction="ignore")
    du.writeheader()

    funnel = Counter()
    funnel_distinct = Counter()
    by_event = defaultdict(Counter)
    by_pieces = defaultdict(Counter)
    by_ply = defaultdict(Counter)
    game_duels = []
    val_all = []
    ngames = 0
    with Pool(a.workers, initializer=_init, initargs=(a.oracle, a.budget, a.validate_every)) as pool:
        for gid, hdr, rows, duels, vals, secs in pool.imap_unordered(do_game, gen(), chunksize=1):
            ngames += 1
            ev = event_class(hdr.get("Event"))
            nel = nd = nu = 0
            for ply, npieces, code, fresh in rows:
                funnel[code if code != "INELIGIBLE" else "mover_in_check"] += 1
                if fresh:
                    funnel_distinct[code] += 1
                if code == "INELIGIBLE":
                    continue
                nel += 1
                for tab, key in ((by_event, ev), (by_pieces, piece_bucket(npieces)), (by_ply, ply_bucket(ply))):
                    tab[key]["eligible"] += 1
                    if code == "DUEL":
                        tab[key]["duel"] += 1
                    if code == "UNKNOWN":
                        tab[key]["unknown"] += 1
                nd += code == "DUEL"
                nu += code == "UNKNOWN"
            game_duels.append(nd)
            val_all.extend(vals)
            for d in duels:
                du.writerow(d)
            pg.writerow([gid, hdr.get("Event", ""), hdr.get("WhiteElo", ""), hdr.get("BlackElo", ""),
                         rows[-1][0] if rows else 0, len(rows), nel, nd, nu, secs])
            if ngames % 25 == 0:
                el = sum(funnel.values()) - funnel["mover_in_check"]
                print(f"  {ngames} games, {el} eligible positions, {funnel['DUEL']} duels, {funnel['UNKNOWN']} unknown, "
                      f"{time.time() - t_start:.0f}s", flush=True)
    pg_f.close()
    du_f.close()
    secs_total = round(time.time() - t_start, 1)

    n_total = sum(funnel.values())
    n_in_check = funnel["mover_in_check"]
    n_el = n_total - n_in_check
    k = funnel["DUEL"]
    lo, hi = wilson(k, n_el)
    glo, ghi = boot_mean(game_duels)
    n_games_with = sum(1 for x in game_duels if x > 0)
    val_checked = [v for v in val_all if v["agree"] is not None]
    val_bad = [v for v in val_checked if v["agree"] == 0]
    val_unknown = [v for v in val_all if v["agree"] is None]

    def table(tab):
        return {key: {"eligible": c["eligible"], "duels": c["duel"], "unknown": c["unknown"],
                      "per_100k": round(per100k(c["duel"], c["eligible"]), 2)} for key, c in sorted(tab.items())}

    res = {"version": VERSION, "games": ngames, "positions": n_total, "mover_in_check": n_in_check,
           "eligible": n_el, "duels": k, "unknown": funnel["UNKNOWN"],
           "per_100k": per100k(k, n_el), "wilson95_per_100k": [100000 * lo, 100000 * hi],
           "rule_of_three_upper_per_100k": (300000.0 / n_el if k == 0 and n_el else None),
           "duels_per_game": (sum(game_duels) / ngames if ngames else None), "duels_per_game_boot95": [glo, ghi],
           "games_with_a_duel": n_games_with, "funnel_all_occurrences": dict(funnel),
           "funnel_distinct_positions": dict(funnel_distinct),
           "by_time_control": table(by_event), "by_piece_count": table(by_pieces), "by_ply": table(by_ply),
           "validation": {"distinct_positions_fully_checked": len(val_all), "compared": len(val_checked),
                          "disagreements": len(val_bad), "full_verdict_unknown": len(val_unknown),
                          "disagreement_rows": val_bad[:20]},
           "settings": {"max_games": a.max_games, "stride": a.stride, "min_elo": a.min_elo, "min_plies": a.min_plies,
                        "budget": a.budget, "validate_every": a.validate_every}}
    json.dump(res, open(out("results.json"), "w", encoding="utf-8"), indent=1)

    md = [f"# base_rate_pilot v{VERSION}: strict duels in real-game positions\n",
          f"Source: {a.source}.  Games kept: {ngames}.  Positions: {n_total} (mover in check, excluded: {n_in_check}; "
          f"eligible: {n_el}).\n",
          f"Strict duels found: **{k}** ({res['per_100k']:.1f} per 100,000 eligible positions; Wilson 95% "
          f"{res['wilson95_per_100k'][0]:.1f} to {res['wilson95_per_100k'][1]:.1f}, positions treated as independent, "
          f"which they are not).",
          (f"Zero hits: rule-of-three upper bound {res['rule_of_three_upper_per_100k']:.1f} per 100,000.\n"
           if k == 0 and n_el else ""),
          f"Per game: {res['duels_per_game']:.4f} duel positions per game (bootstrap over games 95%: {glo:.4f} to "
          f"{ghi:.4f}); games with at least one: {n_games_with} of {ngames}.\n" if ngames else "",
          f"Unknown (solver budget exhausted, not assigned): {funnel['UNKNOWN']}.\n",
          "## Funnel (all occurrences)\n", "| outcome | positions |", "|---|---|"]
    md += [f"| {c} | {funnel[c]} |" for c in ("mover_in_check",) + ELIGIBLE_CODES]
    md += ["\n## By time control (descriptive)\n", "| class | eligible | duels | per 100k |", "|---|---|---|---|"]
    md += [f"| {kk} | {v['eligible']} | {v['duels']} | {v['per_100k']} |" for kk, v in res["by_time_control"].items()]
    md += ["\n## By piece count (descriptive)\n", "| pieces | eligible | duels | per 100k |", "|---|---|---|---|"]
    md += [f"| {kk} | {v['eligible']} | {v['duels']} | {v['per_100k']} |" for kk, v in res["by_piece_count"].items()]
    md += ["\n## By ply (descriptive)\n", "| ply | eligible | duels | per 100k |", "|---|---|---|---|"]
    md += [f"| {kk} | {v['eligible']} | {v['duels']} | {v['per_100k']} |" for kk, v in res["by_ply"].items()]
    vd = res["validation"]
    md += [f"\n## Validation\nDistinct positions fully re-judged with corner_window.classify: "
           f"{vd['distinct_positions_fully_checked']}; compared: {vd['compared']}; disagreements: "
           f"{vd['disagreements']}; full verdict UNKNOWN: {vd['full_verdict_unknown']}.\n",
           "## What this is not\nOne sample of the next games in one file from one site; Lichess players, not a "
           "normal population; positions within a game are correlated and early positions repeat; a duel on the "
           "board is not a duel found or played; the strict-duel predicate is the project's, not a chess rule. "
           "Descriptive only. A sandbox run is a hypothesis; only a run on the project machine counts as a finding.\n"]
    open(out("findings.md"), "w", encoding="utf-8").write("\n".join(md))

    prov = {"version": VERSION, "python": sys.version, "python_chess": chess.__version__, "platform": platform.platform(),
            "source": a.source, "oracle": os.path.abspath(a.oracle), "oracle_sha256_raw": sha(a.oracle),
            "corner_window_sha256_raw": sha(cw.__file__), "script_sha256_raw": sha(os.path.abspath(__file__)),
            "gate": os.path.abspath(a.gate), "gate_sha256_raw": sha(a.gate), "workers": a.workers,
            "compressed_bytes_read": tee.n if tee else None, "compressed_bytes_read_sha256": tee.h.hexdigest() if tee else None,
            "seconds": secs_total, "argv": sys.argv}
    json.dump(prov, open(out("run_provenance.json"), "w", encoding="utf-8"), indent=1)
    with open(out("SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n") as f:
        for n in sorted(os.listdir(a.outdir)):
            if n != "SHA256SUMS.txt":
                f.write(f"{sha(out(n))}  {n}\n")

    print(f"games {ngames}, eligible positions {n_el}, duels {k} ({res['per_100k']:.1f} per 100k), "
          f"unknown {funnel['UNKNOWN']}, validation disagreements {vd['disagreements']}, {secs_total}s")
    if vd["disagreements"]:
        print("VALIDATION FAILED: pipeline and full classify disagree; results NOT interpretable.")
        sys.exit(2)


if __name__ == "__main__":
    main()