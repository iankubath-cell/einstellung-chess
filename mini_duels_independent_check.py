# mini_duels_independent_check.py v1.0
# Independent re-judgement of mini_worlds/mini_duels_export/mini_duels_bundle.json.
#
# It does NOT import embed_census, oracle or export_mini_duels. It has its own board
# representation, move generator and mate search (written separately from embed_census.Mini).
# For every record in the bundle it re-derives, from the piece list alone:
#   - strict-duel verdict (no mate in 1; no capture-or-check first move forces mate in <=2;
#     >=1 quiet first move forces mate in exactly 2; >=1 checking first move forces mate in exactly 3),
#   - the set of quiet mate-in-2 keys and checking mate-in-3 keys (UCI, SAN, mate_in),
#   - the number of legal first moves, the FEN and the piece_lines text,
#   - both kings not in check at the start (the census excludes such positions),
# and compares each with what the bundle says. It also checks ids, per-source counts,
# duplicates, and (optionally) each source small_duels.txt hash and content against the bundle.
#
# Before judging anything it runs gates against python-chess (move generation on random 8x8
# pawnless positions, perft depth 1 to 3, and mate-search root tables on king-and-queen /
# king-and-rook positions). If a gate fails the run stops with exit code 2.
#
# usage:
#   python mini_duels_independent_check.py --bundle mini_worlds\mini_duels_export\mini_duels_bundle.json
#          --outdir mini_worlds\mini_duels_independent_check [--repo-root .] [--workers 4]
# The outdir must not exist (evidence folders are never overwritten).
# Exit codes: 0 = every record matches, 1 = at least one mismatch, 2 = setup or gate failure.

import argparse
import csv
import hashlib
import json
import os
import platform
import random
import sys
import time
from datetime import datetime, timezone
from multiprocessing import Pool

VERSION = "1.0"
FILES = "abcdefgh"
ORTH = [(1, 0), (-1, 0), (0, 1), (0, -1)]
DIAG = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
KN = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]
TAGS = {"mini_worlds/embed_4x4_k1": "m4k1", "mini_worlds/embed_5x5_k1": "m5k1",
        "mini_worlds/embed_4x4_k2_exact": "m4k2"}

_GEOM = {}


class Geom(object):
    def __init__(self, n):
        self.n = n
        self.rays = []
        self.knight = []
        self.king = []
        for r in range(n):
            for c in range(n):
                rays = []
                for dr, dc in ORTH + DIAG:
                    ray = []
                    rr, cc = r + dr, c + dc
                    while 0 <= rr < n and 0 <= cc < n:
                        ray.append(rr * n + cc)
                        rr += dr
                        cc += dc
                    rays.append(ray)
                self.rays.append(rays)
                self.knight.append([(r + a) * n + (c + b) for a, b in KN
                                    if 0 <= r + a < n and 0 <= c + b < n])
                self.king.append([(r + a) * n + (c + b) for a, b in ORTH + DIAG
                                  if 0 <= r + a < n and 0 <= c + b < n])


def geom(n):
    g = _GEOM.get(n)
    if g is None:
        g = _GEOM[n] = Geom(n)
    return g


def sqname(n, s):
    return FILES[s % n] + str(s // n + 1)


def attacked(b, sq, by_white, g):
    if by_white:
        K, Q, R, B, N = "K", "Q", "R", "B", "N"
    else:
        K, Q, R, B, N = "k", "q", "r", "b", "n"
    for t in g.knight[sq]:
        if b[t] == N:
            return True
    for t in g.king[sq]:
        if b[t] == K:
            return True
    rays = g.rays[sq]
    for i in range(8):
        for t in rays[i]:
            p = b[t]
            if p != ".":
                if i < 4:
                    if p == R or p == Q:
                        return True
                else:
                    if p == B or p == Q:
                        return True
                break
    return False


def legal_moves(b, white, g):
    """List of (from, to, captured_char) for the side to move; board restored on return."""
    own_king = "K" if white else "k"
    out = []
    for sq in range(len(b)):
        p = b[sq]
        if p == "." or p.isupper() != white:
            continue
        kind = p.upper()
        if kind == "K":
            cands = [[t] for t in g.king[sq]]
        elif kind == "N":
            cands = [[t] for t in g.knight[sq]]
        else:
            idx = {"R": range(0, 4), "B": range(4, 8), "Q": range(0, 8)}[kind]
            cands = [g.rays[sq][i] for i in idx]
        for ray in cands:
            for t in ray:
                q = b[t]
                if q != ".":
                    if q.isupper() == white or q.upper() == "K":
                        break
                b[t] = p
                b[sq] = "."
                ks = t if kind == "K" else b.index(own_king)
                ok = not attacked(b, ks, not white, g)
                b[sq] = p
                b[t] = q
                if ok:
                    out.append((sq, t, q))
                if q != ".":
                    break
    return out


def loses(b, k, g):
    """Black to move; True if White has mated or forces mate within k more White moves
    (the White move just played counts as the first)."""
    rep = legal_moves(b, False, g)
    if not rep:
        return attacked(b, b.index("k"), True, g)
    if k <= 1:
        return False
    for f, t, c in rep:
        p = b[f]
        b[t] = p
        b[f] = "."
        ok = wins(b, k - 1, g)
        b[f] = p
        b[t] = c
        if not ok:
            return False
    return True


def wins(b, k, g):
    """White to move; True if White can force mate within k moves."""
    mv = legal_moves(b, True, g)
    kb = b.index("k")
    for f, t, c in mv:
        p = b[f]
        b[t] = p
        b[f] = "."
        try:
            if k == 1:
                if not attacked(b, kb, True, g):
                    continue
            if loses(b, k, g):
                return True
        finally:
            b[f] = p
            b[t] = c
    return False


def root_table(b, g, deep=3):
    """For every legal White move: (from, to, cap, gives_check, k) with k in 1, 2, 3 or None.
    k=3 is only tested for checking moves (all that the strict predicate needs)."""
    kb = b.index("k")
    rows = []
    for f, t, c in legal_moves(b, True, g):
        p = b[f]
        b[t] = p
        b[f] = "."
        chk = attacked(b, kb, True, g)
        k = None
        if loses(b, 1, g):
            k = 1
        elif loses(b, 2, g):
            k = 2
        elif chk and deep >= 3 and loses(b, 3, g):
            k = 3
        b[f] = p
        b[t] = c
        rows.append((f, t, c, p, chk, k))
    return rows


def parse_pieces(line, n):
    b = ["."] * (n * n)
    order = []
    for tok in line.split():
        ch = tok[0]
        sq = tok[1:]
        if ch.upper() not in "KQRBN" or len(sq) < 2 or sq[0] not in FILES or not sq[1:].isdigit():
            raise ValueError("bad token %r" % tok)
        c = FILES.index(sq[0])
        r = int(sq[1:]) - 1
        if not (0 <= r < n and 0 <= c < n):
            raise ValueError("square off board %r" % tok)
        if b[r * n + c] != ".":
            raise ValueError("two pieces on %s" % tok[1:])
        b[r * n + c] = ch
        order.append(tok)
    return b, order


def board_fen(b, n):
    ranks = []
    for r in range(n - 1, -1, -1):
        row = ""
        empty = 0
        for c in range(n):
            p = b[r * n + c]
            if p == ".":
                empty += 1
            else:
                if empty:
                    row += str(empty)
                    empty = 0
                row += p
        if empty:
            row += str(empty)
        ranks.append(row)
    return "/".join(ranks) + " w - - 0 1"


def piece_lines(order):
    w = [t for t in order if t[0].isupper()]
    bl = [t for t in order if t[0].islower()]
    parts = []
    if w:
        parts.append("white: " + " ".join(w))
    if bl:
        parts.append("black: " + " ".join(bl))
    return "; ".join(parts)


def judge_record(rec):
    """Worker: returns a dict of everything derived independently, plus comparison flags."""
    t0 = time.time()
    n = rec["board"]
    g = geom(n)
    out = {"id": rec["id"], "source": rec["source"], "problems": []}
    try:
        b, order = parse_pieces(rec["pieces"], n)
    except ValueError as e:
        out.update(verdict="UNPARSEABLE", problems=["parse: %s" % e], ok=False, secs=0.0)
        return out
    wk, bk = b.count("K"), b.count("k")
    if wk != 1 or bk != 1:
        out["problems"].append("king count white %d black %d" % (wk, bk))
        out.update(verdict="BAD_KINGS", ok=False, secs=time.time() - t0)
        return out
    out["white_in_check"] = attacked(b, b.index("K"), False, g)
    out["black_in_check"] = attacked(b, b.index("k"), True, g)
    if out["white_in_check"] or out["black_in_check"]:
        out["problems"].append("a king is in check at the start (white %s, black %s)"
                               % (out["white_in_check"], out["black_in_check"]))
    rows = root_table(b, g)
    mate1 = [r for r in rows if r[5] == 1]
    loud2 = [r for r in rows if (r[2] != "." or r[4]) and r[5] == 2]
    quiet = [r for r in rows if r[2] == "." and not r[4] and r[5] == 2]
    check3 = [r for r in rows if r[4] and r[5] == 3]
    if mate1:
        verdict = "mate1"
    elif loud2:
        verdict = "loud2"
    elif not quiet:
        verdict = "no_quiet_mate2"
    elif not check3:
        verdict = "no_check_mate3"
    else:
        verdict = "DUEL"

    def key(r, mate_in):
        san = r[3].upper() + ("x" if r[2] != "." else "") + sqname(n, r[1])
        if r[5] == 1:
            san += "#"
        elif r[4]:
            san += "+"
        return {"uci": sqname(n, r[0]) + sqname(n, r[1]), "san": san, "mate_in": mate_in}

    mine_q = sorted((key(r, 2) for r in quiet), key=lambda d: d["uci"])
    mine_c = sorted((key(r, 3) for r in check3), key=lambda d: d["uci"])
    bq = sorted(rec.get("quiet_keys", []), key=lambda d: d["uci"])
    bc = sorted(rec.get("check_keys", []), key=lambda d: d["uci"])
    keys_ok = ([(d["uci"], d["mate_in"]) for d in mine_q] == [(d["uci"], d["mate_in"]) for d in bq]
               and [(d["uci"], d["mate_in"]) for d in mine_c] == [(d["uci"], d["mate_in"]) for d in bc])
    san_ok = ([d["san"] for d in mine_q] == [d["san"] for d in bq]
              and [d["san"] for d in mine_c] == [d["san"] for d in bc])
    fen_ok = board_fen(b, n) == rec.get("fen")
    lines_ok = piece_lines(order) == rec.get("piece_lines")
    legal_ok = len(rows) == rec.get("legal_first_moves")
    if verdict != "DUEL":
        out["problems"].append("not a strict duel: " + verdict)
    if not keys_ok:
        out["problems"].append("key sets differ")
    if not san_ok:
        out["problems"].append("SAN differs")
    if not fen_ok:
        out["problems"].append("FEN differs")
    if not lines_ok:
        out["problems"].append("piece_lines differs")
    if not legal_ok:
        out["problems"].append("legal_first_moves differs (mine %d, bundle %s)"
                               % (len(rows), rec.get("legal_first_moves")))
    if out["white_in_check"] or out["black_in_check"]:
        pass
    out.update(verdict=verdict, keys_ok=keys_ok, san_ok=san_ok, fen_ok=fen_ok, lines_ok=lines_ok,
               legal_ok=legal_ok, legal_mine=len(rows),
               quiet_mine=" ".join(d["uci"] for d in mine_q),
               check_mine=" ".join(d["uci"] for d in mine_c),
               quiet_bundle=" ".join(d["uci"] for d in bq),
               check_bundle=" ".join(d["uci"] for d in bc),
               ok=not out["problems"], secs=round(time.time() - t0, 4))
    return out


# ---------------------------------------------------------------- gates against python-chess

def rand_position(rng, n_extra, white_to_move):
    """Random pawnless 8x8 position as a python-chess FEN, or None if not usable."""
    import chess
    squares = list(range(64))
    rng.shuffle(squares)
    pieces = {}
    pieces[squares.pop()] = "K"
    pieces[squares.pop()] = "k"
    for _ in range(n_extra):
        pieces[squares.pop()] = rng.choice("QRBNqrbn")
    bd = chess.Board(None)
    for s, ch in pieces.items():
        bd.set_piece_at(s, chess.Piece.from_symbol(ch))
    bd.turn = chess.WHITE if white_to_move else chess.BLACK
    if not bd.is_valid():
        return None
    return bd


def to_list(bd):
    b = ["."] * 64
    for s, p in bd.piece_map().items():
        b[s] = p.symbol()
    return b


def uci_of(f, t):
    return sqname(8, f) + sqname(8, t)


def pychess_gate(seed=20261224):
    import chess
    rng = random.Random(seed)
    g = geom(8)
    msgs = []
    # 1. legal move sets, both sides to move
    tested = 0
    while tested < 400:
        bd = rand_position(rng, rng.randint(0, 5), rng.random() < 0.5)
        if bd is None:
            continue
        tested += 1
        b = to_list(bd)
        mine = sorted(uci_of(f, t) for f, t, c in legal_moves(b, bd.turn == chess.WHITE, g))
        ref = sorted(m.uci() for m in bd.legal_moves)
        if mine != ref:
            return False, "legal-move mismatch on %s: mine %s ref %s" % (bd.fen(), mine, ref)
        # board unchanged by generation
        if b != to_list(bd):
            return False, "move generator left the board changed on " + bd.fen()
    msgs.append("legal move sets equal on 400 random 8x8 positions (both sides)")

    # 2. perft depth 2 on 150 positions and depth 3 on 40 (White to move)
    def my_perft(b, white, depth):
        mv = legal_moves(b, white, g)
        if depth == 1:
            return len(mv)
        tot = 0
        for f, t, c in mv:
            p = b[f]
            b[t] = p
            b[f] = "."
            tot += my_perft(b, not white, depth - 1)
            b[f] = p
            b[t] = c
        return tot

    def ref_perft(bd, depth):
        if depth == 0:
            return 1
        tot = 0
        for m in list(bd.legal_moves):
            bd.push(m)
            tot += ref_perft(bd, depth - 1)
            bd.pop()
        return tot

    done = 0
    while done < 190:
        bd = rand_position(rng, rng.randint(1, 4), True)
        if bd is None:
            continue
        depth = 3 if done < 40 else 2
        done += 1
        if my_perft(to_list(bd), True, depth) != ref_perft(bd, depth):
            return False, "perft depth %d mismatch on %s" % (depth, bd.fen())
    msgs.append("perft depth 2 (150 positions) and depth 3 (40 positions) equal")

    # 3. root tables (k=1, 2 and, for checks, 3) against a python-chess recursion
    def ref_black_loses(bd, k):
        if bd.is_checkmate():
            return True
        if bd.is_stalemate() or k <= 1:
            return False
        for m in list(bd.legal_moves):
            bd.push(m)
            ok = ref_white_wins(bd, k - 1)
            bd.pop()
            if not ok:
                return False
        return True

    def ref_white_wins(bd, k):
        for m in list(bd.legal_moves):
            bd.push(m)
            ok = ref_black_loses(bd, k)
            bd.pop()
            if ok:
                return True
        return False

    rtested = 0
    mates_seen = 0
    while rtested < 90:
        extra = rng.choice([["Q"], ["R"], ["Q", "N"], ["R", "B"], ["R", "R"]])
        squares = list(range(64))
        rng.shuffle(squares)
        bd = chess.Board(None)
        bd.set_piece_at(squares.pop(), chess.Piece.from_symbol("K"))
        bd.set_piece_at(squares.pop(), chess.Piece.from_symbol("k"))
        for ch in extra:
            bd.set_piece_at(squares.pop(), chess.Piece.from_symbol(ch))
        bd.turn = chess.WHITE
        if not bd.is_valid():
            continue
        rtested += 1
        b = to_list(bd)
        table = {uci_of(f, t): (chk, k) for f, t, c, p, chk, k in root_table(b, g)}
        for m in list(bd.legal_moves):
            u = m.uci()
            bd.push(m)
            chk = bd.is_check()
            if bd.is_checkmate():
                rk = 1
            elif ref_black_loses(bd, 2):
                rk = 2
            elif chk and ref_black_loses(bd, 3):
                rk = 3
            else:
                rk = None
            bd.pop()
            if table.get(u) != (chk, rk):
                return False, "root table mismatch on %s move %s: mine %s ref %s" % (
                    bd.fen(), u, table.get(u), (chk, rk))
            if rk:
                mates_seen += 1
    msgs.append("root tables equal on 90 random king+queen/rook positions (%d roots with a forced mate)"
                % mates_seen)
    if mates_seen < 50:
        return False, "gate too weak: only %d mating roots seen" % mates_seen
    return True, "; ".join(msgs)


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--repo-root", default=None,
                    help="repo root, to check each source small_duels.txt (hash and content)")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--no-pychess-gate", action="store_true")
    ap.add_argument("--limit", type=int, default=0, help="judge only the first N records (testing)")
    args = ap.parse_args()

    if os.path.exists(args.outdir):
        sys.exit("STOP: output folder exists: " + args.outdir)
    if not os.path.isfile(args.bundle):
        sys.exit("STOP: bundle not found: " + args.bundle)
    started = datetime.now(timezone.utc)
    t_start = time.time()
    bundle_hash = sha256_file(args.bundle)
    with open(args.bundle, encoding="utf-8") as f:
        bundle = json.load(f)
    records = bundle["records"]
    print("bundle sha256", bundle_hash, "records", len(records), "declared count", bundle.get("count"))

    gate_msg = "skipped (--no-pychess-gate)"
    if not args.no_pychess_gate:
        try:
            import chess  # noqa: F401
        except ImportError:
            sys.exit("STOP: python-chess is not installed; install it or pass --no-pychess-gate")
        ok, gate_msg = pychess_gate()
        print("python-chess gate:", "PASS" if ok else "FAIL", "-", gate_msg)
        if not ok:
            sys.exit(2)

    bundle_problems = []
    if bundle.get("count") != len(records):
        bundle_problems.append("count field %s but %d records" % (bundle.get("count"), len(records)))
    per_source = {}
    for r in records:
        per_source[r["source"]] = per_source.get(r["source"], 0) + 1
    for s in bundle.get("sources", []):
        if per_source.get(s["folder"]) != s["duels"]:
            bundle_problems.append("source %s: %s records, header says %s"
                                   % (s["folder"], per_source.get(s["folder"]), s["duels"]))
    if sum(s["duels"] for s in bundle.get("sources", [])) != len(records):
        bundle_problems.append("source duel counts do not sum to the record count")
    # id sequence and duplicates
    seq = {}
    seen_pos = set()
    for r in records:
        tag = TAGS.get(r["source"])
        seq[r["source"]] = seq.get(r["source"], 0) + 1
        want = "%s-%04d" % (tag, seq[r["source"]]) if tag else None
        if want != r["id"]:
            bundle_problems.append("id %s, expected %s" % (r["id"], want))
        k = (r["source"], tuple(sorted(r["pieces"].split())))
        if k in seen_pos:
            bundle_problems.append("duplicate position " + r["id"])
        seen_pos.add(k)
        if len(bundle_problems) > 50:
            break

    source_report = []
    if args.repo_root:
        for s in bundle.get("sources", []):
            p = os.path.join(args.repo_root, s["folder"].replace("/", os.sep), "small_duels.txt")
            if not os.path.isfile(p):
                source_report.append("%s: small_duels.txt not found at %s" % (s["folder"], p))
                bundle_problems.append("source file missing: " + p)
                continue
            h = sha256_file(p)
            with open(p, "rb") as f:
                lines = [l.strip() for l in f.read().decode("utf-8").splitlines() if l.strip()]
            recs = [r["pieces"] for r in records if r["source"] == s["folder"]]
            same_hash = h == s["small_duels_sha256"]
            same_lines = lines == recs
            source_report.append("%s: hash %s (%s), %d lines, same lines in same order as the records: %s"
                                 % (s["folder"], h[:8] + "..." + h[-4:], "equals bundle" if same_hash
                                    else "DIFFERS from bundle", len(lines), same_lines))
            if not same_hash:
                bundle_problems.append("source hash differs: " + s["folder"])
            if not same_lines:
                bundle_problems.append("source lines differ from the records: " + s["folder"])

    todo = records[:args.limit] if args.limit else records
    results = []
    print("judging %d records with %d workers" % (len(todo), args.workers))
    with Pool(args.workers) as pool:
        for i, res in enumerate(pool.imap(judge_record, todo, chunksize=8), 1):
            results.append(res)
            if i % 500 == 0 or i == len(todo):
                bad = sum(1 for x in results if not x["ok"])
                print("  %d/%d done, %d with problems, %.0fs" % (i, len(todo), bad, time.time() - t_start),
                      flush=True)

    os.makedirs(args.outdir)
    cols = ["id", "source", "verdict", "ok", "keys_ok", "san_ok", "fen_ok", "lines_ok", "legal_ok",
            "legal_mine", "quiet_mine", "quiet_bundle", "check_mine", "check_bundle", "problems", "secs"]
    with open(os.path.join(args.outdir, "per_record.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols)
        for r in results:
            row = []
            for c in cols:
                v = r.get(c, "")
                if c == "problems":
                    v = " | ".join(v)
                row.append(v)
            w.writerow(row)

    verdicts = {}
    for r in results:
        verdicts[r["verdict"]] = verdicts.get(r["verdict"], 0) + 1
    n_ok = sum(1 for r in results if r["ok"])
    flags = {k: sum(1 for r in results if r.get(k) is False)
             for k in ("keys_ok", "san_ok", "fen_ok", "lines_ok", "legal_ok")}
    in_check = sum(1 for r in results if r.get("white_in_check") or r.get("black_in_check"))
    bad = [r for r in results if not r["ok"]]
    all_ok = n_ok == len(results) and not bundle_problems and len(todo) == len(records)
    finished = datetime.now(timezone.utc)
    summary = {
        "script": "mini_duels_independent_check.py", "version": VERSION,
        "bundle": os.path.basename(args.bundle), "bundle_sha256": bundle_hash,
        "records_in_bundle": len(records), "records_judged": len(todo),
        "records_all_match": n_ok, "verdict_counts": verdicts, "mismatch_flags": flags,
        "records_with_a_king_in_check": in_check, "bundle_level_problems": bundle_problems,
        "source_report": source_report, "pychess_gate": gate_msg,
        "all_match": all_ok,
    }
    with open(os.path.join(args.outdir, "results.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, indent=1)
    lines = ["# mini_duels_independent_check v%s" % VERSION, "",
             "Bundle: %s (sha256 %s)" % (os.path.basename(args.bundle), bundle_hash), "",
             "Records judged: %d of %d. Records where everything matches the bundle: %d." % (
                 len(todo), len(records), n_ok), "",
             "Independent verdicts: " + ", ".join("%s %d" % (k, v) for k, v in sorted(verdicts.items())), "",
             "Mismatch counts: " + ", ".join("%s %d" % (k, v) for k, v in flags.items()),
             "Records with a king in check at the start: %d." % in_check, "",
             "python-chess gate: " + gate_msg, ""]
    if source_report:
        lines += ["Source lists:"] + ["- " + s for s in source_report] + [""]
    lines += ["Bundle-level problems: " + (str(len(bundle_problems)) if bundle_problems else "none")]
    for p in bundle_problems[:30]:
        lines.append("- " + p)
    lines.append("")
    if bad:
        lines.append("First records with problems:")
        for r in bad[:30]:
            lines.append("- %s: %s" % (r["id"], "; ".join(r["problems"])))
        lines.append("")
    lines.append("RESULT: " + ("ALL MATCH" if all_ok else "MISMATCHES FOUND"))
    with open(os.path.join(args.outdir, "findings.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    prov = {"script_sha256": sha256_file(os.path.abspath(__file__)), "argv": sys.argv,
            "python": sys.version, "platform": platform.platform(), "workers": args.workers,
            "started_utc": started.isoformat(), "finished_utc": finished.isoformat(),
            "seconds": round(time.time() - t_start, 1)}
    with open(os.path.join(args.outdir, "run_provenance.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(prov, f, indent=1)
    sums = []
    for name in sorted(os.listdir(args.outdir)):
        sums.append("%s  %s" % (sha256_file(os.path.join(args.outdir, name)), name))
    with open(os.path.join(args.outdir, "SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(sums) + "\n")
    print()
    print("\n".join(lines[:12]))
    print("RESULT:", "ALL MATCH" if all_ok else "MISMATCHES FOUND", "- outputs in", args.outdir)
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()