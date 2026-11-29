#!/usr/bin/env python3
"""embed_census.py -- mini-world duels dropped into the real 8x8 board (runs on the project machine).

QUESTION.  Take every strict duel found on a small N x N board (pawnless: two kings + K pieces, each Q/R/B/N of either
colour, white to move).  Place it unchanged on an otherwise empty 8x8 board at every offset.  How many are still strict
duels under the PROJECT oracle?  Does the answer depend on how many of the original board walls the placement keeps
(corner offset = 2 walls kept, edge offset = 1, interior offset = 0)?

PRE-REGISTERED DEFINITIONS (fixed before this script was run on the project machine)
  Small-board position  N x N, white to move, no pawns/castling/en passant, kings not adjacent, black king not attacked,
                        white king not in check (such positions are excluded, as in the earlier C census).
  Strict duel           1. no root move mates in 1;  2. no LOUD root (check or capture) forces mate within 2;
                        3. >= 1 QUIET root forces mate in exactly 2;  4. >= 1 CHECKING root forces mate in exactly 3.
                        Stalemate is not a win.  (Same predicate as corner_window.py.)
  STAGE A  finds the small-board duels with a pure-Python solver written independently of both the C census and the
           project oracle.  mode exact: every raw position (feasible for K=1).  mode sample: S uniformly random raw
           positions drawn with a fixed seed (for K>=2); the duels found are a sample, not the full set.
  STAGE B  every duel is embedded at every offset (dr, df), 0 <= dr, df <= 8-N, and judged by corner_window.classify
           (python-chess + project oracle.Solver).  Offset class: corner (offset touches a rank edge AND a file edge of
           the 8x8), edge (exactly one kind), interior (neither).  Statuses: DUEL, NOT_DUEL(code), INVALID, UNKNOWN.
  STAGE C  every XEVERY-th embedded trial is ALSO judged by the pure-Python solver on a full 8x8 board; the two
           must agree on the category.  Any disagreement is a GATE FAILURE (exit 2).
  GATE     (i) exact mode with (N, K) in EXPECTED: the number of legal positions and of duels must equal the C-census
           values; (ii) exact mode with an EXPECTED_EMBED entry: the embedding category counts must equal the C-census
           values; (iii) stage C has zero disagreements.  A failed gate means the results are NOT interpretable.
  Reporting  descriptive only: counts, survival rate by offset class, the full offset grid.  No thresholds.
  Limits     no pawns; strict-predicate reading is mine (it matches corner_window.py); sampled-mode duels are a sample;
             an embedded position is one rigid placement, so trials of one duel are not independent.

USAGE    python embed_census.py --small 5 --k 1 --oracle oracle.py --outdir NEW_DIR [--workers 4]
         python embed_census.py --small 4 --k 2 --mode sample --samples 20000 --seed 1 --oracle oracle.py --outdir NEW_DIR
Imports corner_window.py (same folder).  Output (NEW directory, refused if it exists): results.json, per_trial.csv,
pooled_by_offset_class.csv, offset_grid.csv, small_duels.txt, findings.md, run_provenance.json, SHA256SUMS.txt.
Evidence status: a sandbox run is a hypothesis; a run on the project machine with the project oracle is the finding.
"""
import argparse
import csv
import itertools
import json
import os
import platform
import random
import sys
import time
from multiprocessing import Pool

import chess

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import corner_window as v1  # noqa: E402

VERSION = "1.0"
# values from the C census (cross-checked against an independent Python re-implementation and 1150 oracle positions)
EXPECTED = {(4, 1): (11184, 116), (5, 1): (58656, 232), (4, 2): (386176, 6008)}   # (legal, duels)
EXPECTED_EMBED_8 = {  # embedded into 8x8 at all offsets: category counts, from the C census
    (4, 1): {"trials": 2900, "mate_in_1": 40, "loud_mate_in_2": 8, "no_quiet_mate_in_2": 2520,
             "no_checking_mate_in_3": 192, "DUEL": 140},
    (5, 1): {"trials": 3712, "mate_in_1": 0, "loud_mate_in_2": 40, "no_quiet_mate_in_2": 3016,
             "no_checking_mate_in_3": 376, "DUEL": 280},
    (4, 2): {"trials": 150200, "mate_in_1": 704, "loud_mate_in_2": 1048, "no_quiet_mate_in_2": 120200,
             "no_checking_mate_in_3": 13632, "DUEL": 14616},
}
ORTH = [(1, 0), (-1, 0), (0, 1), (0, -1)]
DIAG = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
KN = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]
LABELS = [(c, t) for c in "wb" for t in "QRBN"]
CODEMAP = {"mate1": "mate_in_1", "loud2+": "loud_mate_in_2", "nomate2": "no_quiet_mate_in_2",
           "nocheck3": "no_checking_mate_in_3", "duel+": "DUEL", "degenerate": "no_legal_move", None: "INVALID"}


# ------------------------------------------------------------------ pure-Python n x n solver (independent of C and oracle)
class Mini:
    def __init__(self, n):
        self.n = n

    def pseudo(self, board, side):
        n = self.n
        for (r, c), (col, t) in list(board.items()):
            if col != side:
                continue
            if t == "K":
                dirs, slide = ORTH + DIAG, False
            elif t == "Q":
                dirs, slide = ORTH + DIAG, True
            elif t == "R":
                dirs, slide = ORTH, True
            elif t == "B":
                dirs, slide = DIAG, True
            else:
                dirs, slide = KN, False
            for dr, dc in dirs:
                rr, cc = r + dr, c + dc
                while 0 <= rr < n and 0 <= cc < n:
                    o = board.get((rr, cc))
                    if o is not None:
                        if o[0] != side and o[1] != "K":
                            yield (r, c), (rr, cc)
                        break
                    yield (r, c), (rr, cc)
                    if not slide:
                        break
                    rr += dr
                    cc += dc

    def attacks_king(self, board, attacker):
        n = self.n
        target = next(sq for sq, (col, t) in board.items() if col != attacker and t == "K")
        for (r, c), (col, t) in board.items():
            if col != attacker:
                continue
            if t == "K":
                if max(abs(r - target[0]), abs(c - target[1])) == 1:
                    return True
                continue
            if t == "N":
                if (target[0] - r, target[1] - c) in KN:
                    return True
                continue
            for dr, dc in {"Q": ORTH + DIAG, "R": ORTH, "B": DIAG}[t]:
                rr, cc = r + dr, c + dc
                while 0 <= rr < n and 0 <= cc < n:
                    if (rr, cc) == target:
                        return True
                    if (rr, cc) in board:
                        break
                    rr += dr
                    cc += dc
        return False

    @staticmethod
    def play(board, mv):
        b = dict(board)
        b[mv[1]] = b.pop(mv[0])
        return b

    def legal(self, board, side):
        other = "b" if side == "w" else "w"
        res = []
        for mv in self.pseudo(board, side):
            nb = self.play(board, mv)
            if not self.attacks_king(nb, other):
                res.append((mv, nb))
        return res

    def mates(self, board, side, n):
        if side == "w":
            if n == 0:
                return False
            return any(self.mates(nb, "b", n) for _, nb in self.legal(board, "w"))
        replies = self.legal(board, "b")
        if not replies:
            return self.attacks_king(board, "w")
        if n == 1:
            return False
        return all(self.mates(nb, "w", n - 1) for _, nb in replies)

    def classify(self, board):
        """None = excluded/illegal; else one of mate1, loud2+, nomate2, nocheck3, duel+, degenerate."""
        if self.attacks_king(board, "w") or self.attacks_king(board, "b"):
            return None
        roots = self.legal(board, "w")
        if not roots:
            return "degenerate"
        info = [(board.get(mv[1]) is not None, self.attacks_king(nb, "w"), nb) for mv, nb in roots]
        if any(self.mates(nb, "b", 1) for _, _, nb in info):
            return "mate1"
        quiet2 = loud2 = False
        for cap, chk, nb in info:
            if self.mates(nb, "b", 2):
                if cap or chk:
                    loud2 = True
                else:
                    quiet2 = True
        if loud2:
            return "loud2+"
        if not quiet2:
            return "nomate2"
        if any(chk and self.mates(nb, "b", 3) for cap, chk, nb in info):
            return "duel+"
        return "nocheck3"


def pos_to_str(board):
    def sq(rc):
        return "abcdefgh"[rc[1]] + str(rc[0] + 1)
    items = sorted(board.items(), key=lambda x: (x[1][0] != "w", x[1][1] != "K", x[0]))
    return " ".join((t if col == "w" else t.lower()) + sq(rc) for rc, (col, t) in items)


def to_fen(board8):
    b = chess.Board(None)
    b.turn = chess.WHITE
    b.castling_rights = 0
    for (r, c), (col, t) in board8.items():
        sym = t if col == "w" else t.lower()
        b.set_piece_at(chess.square(c, r), chess.Piece.from_symbol(sym))
    return b.fen()


def offset_class(dr, df, n, big=8):
    rank_edge = dr == 0 or dr + n == big
    file_edge = df == 0 or df + n == big
    if rank_edge and file_edge:
        return "corner"
    return "edge" if (rank_edge or file_edge) else "interior"


# ------------------------------------------------------------------ workers
G = {}


def _init(oracle_path, budget, n):
    v1._init(oracle_path, budget)
    G["mini"] = Mini(n)
    G["mini8"] = Mini(8)


def _stageB(task):
    key, board8_items, do_x = task
    board8 = {rc: lab for rc, lab in board8_items}
    res = v1.classify(to_fen(board8))
    xs = None
    if do_x:
        mc = G["mini8"].classify(board8)
        xs = CODEMAP[mc]
        mine = res["status"] if res["status"] in ("DUEL", "INVALID", "UNKNOWN") else res["code"]
        agree = (mine == xs) or (res["status"] == "NOT_DUEL" and res["code"] == xs)
        xs = (xs, bool(agree))
    return key, res, xs


def _classify_small_item(items):
    board = {rc: lab for rc, lab in items}
    return items, G["mini"].classify(board)


def run_pool(workers, oracle, budget, n, fn, iterable, chunksize=16, label=""):
    out = []
    if workers > 1:
        with Pool(workers, initializer=_init, initargs=(oracle, budget, n)) as pool:
            for i, r in enumerate(pool.imap(fn, iterable, chunksize=chunksize), 1):
                out.append(r)
                if i % 2000 == 0:
                    print(f"  {label} {i}", flush=True)
    else:
        _init(oracle, budget, n)
        for i, x in enumerate(iterable, 1):
            out.append(fn(x))
            if i % 2000 == 0:
                print(f"  {label} {i}", flush=True)
    return out


def raw_positions(n, k):
    """all raw positions with exactly 2 kings (not adjacent) and k pieces; yields tuple of ((r,c),(col,t)) sorted."""
    sqs = [(r, c) for r in range(n) for c in range(n)]
    for wk in sqs:
        for bk in sqs:
            if bk == wk or max(abs(bk[0] - wk[0]), abs(bk[1] - wk[1])) < 2:
                continue
            free = [s for s in sqs if s != wk and s != bk]
            for combo in itertools.combinations(free, k):
                for labs in itertools.product(LABELS, repeat=k):
                    items = [(wk, ("w", "K")), (bk, ("b", "K"))] + list(zip(combo, labs))
                    yield tuple(sorted(items))


def sample_positions(n, k, samples, seed):
    rng = random.Random(seed)
    sqs = [(r, c) for r in range(n) for c in range(n)]
    for _ in range(samples):
        pick = rng.sample(sqs, 2 + k)
        wk, bk = pick[0], pick[1]
        if max(abs(bk[0] - wk[0]), abs(bk[1] - wk[1])) < 2:
            continue
        items = [(wk, ("w", "K")), (bk, ("b", "K"))] + [(s, rng.choice(LABELS)) for s in pick[2:]]
        yield tuple(sorted(items))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--small", type=int, required=True, help="small board size N (3..7)")
    ap.add_argument("--k", type=int, required=True, help="non-king pieces on the small board")
    ap.add_argument("--mode", choices=["exact", "sample"], default="exact")
    ap.add_argument("--samples", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--xevery", type=int, default=10, help="stage C: cross-check every X-th trial with the pure-Python solver")
    ap.add_argument("--oracle", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--budget", type=int, default=5_000_000)
    ap.add_argument("--workers", type=int, default=1)
    a = ap.parse_args()
    if os.path.exists(a.outdir):
        sys.exit(f"STOP: {a.outdir} already exists; choose a new name (evidence is never overwritten).")
    n, k = a.small, a.k
    t0 = time.time()

    # ---- stage A
    src = raw_positions(n, k) if a.mode == "exact" else sample_positions(n, k, a.samples, a.seed)
    print(f"stage A ({a.mode}): classifying small-board positions on a {n}x{n} board, k={k}", flush=True)
    resA = run_pool(a.workers, a.oracle, a.budget, n, _classify_small_item, src, chunksize=64, label="A")
    cnt = {}
    duels = []
    for items, code in resA:
        if code is None:
            continue
        cnt["legal"] = cnt.get("legal", 0) + 1
        cnt[code] = cnt.get(code, 0) + 1
        if code == "duel+":
            duels.append(items)
    print(f"stage A: legal={cnt.get('legal', 0)} duels={len(duels)}", flush=True)
    gate = []
    if a.mode == "exact" and (n, k) in EXPECTED:
        el, ed = EXPECTED[(n, k)]
        if cnt.get("legal", 0) != el or len(duels) != ed:
            gate.append(f"stage A: legal={cnt.get('legal', 0)} duels={len(duels)} but the C census has legal={el} duels={ed}")

    # ---- stage B/C
    offs = [(dr, df) for dr in range(0, 8 - n + 1) for df in range(0, 8 - n + 1)]
    tasks, meta = [], {}
    for di, items in enumerate(duels):
        for oi, (dr, df) in enumerate(offs):
            key = (di, oi)
            moved = tuple(((r + dr, c + df), lab) for (r, c), lab in items)
            tasks.append((key, moved, (len(tasks) % a.xevery == 0)))
            meta[key] = (dr, df, offset_class(dr, df, n))
    print(f"stage B: {len(duels)} duels x {len(offs)} offsets = {len(tasks)} embedded trials", flush=True)
    resB = run_pool(a.workers, a.oracle, a.budget, n, _stageB, tasks, chunksize=8, label="B")

    rows, pooled, grid, cats, xdis, xn = [], {}, {}, {}, [], 0
    for key, res, xs in resB:
        dr, df, cls = meta[key]
        st = res["status"]
        code = res.get("code")
        cat = st if st in ("DUEL", "INVALID", "UNKNOWN") else code
        cats[cat] = cats.get(cat, 0) + 1
        pr = pooled.setdefault(cls, {"trials": 0, "DUEL": 0, "NOT_DUEL": 0, "INVALID": 0, "UNKNOWN": 0})
        pr["trials"] += 1
        pr[st] += 1
        if st == "DUEL":
            grid[(dr, df)] = grid.get((dr, df), 0) + 1
        if xs is not None:
            xn += 1
            if not xs[1]:
                xdis.append((key, cat, xs[0]))
        rows.append((key[0], dr, df, cls, st, code, "" if xs is None else xs[0]))
    if xdis:
        gate.append(f"stage C: {len(xdis)} disagreements between project oracle and pure-Python solver "
                    f"in {xn} cross-checked trials, e.g. {xdis[:3]}")
    if a.mode == "exact" and (n, k) in EXPECTED_EMBED_8 and n <= 8:
        exp = EXPECTED_EMBED_8[(n, k)]
        got = {"trials": len(resB), **{c: cats.get(c, 0) for c in ("mate_in_1", "loud_mate_in_2", "no_quiet_mate_in_2",
                                                                      "no_checking_mate_in_3", "DUEL")}}
        if got != exp:
            gate.append(f"embedding counts differ from the C census: got {got} expected {exp}")
    gate_ok = not gate

    # ---- outputs
    os.makedirs(a.outdir)
    out = lambda nme: os.path.join(a.outdir, nme)
    json.dump({"script_version": VERSION, "small": n, "k": k, "mode": a.mode, "samples": a.samples if a.mode == "sample" else None,
               "seed": a.seed if a.mode == "sample" else None, "gate_ok": gate_ok, "gate_failures": gate,
               "stageA": cnt, "n_duels": len(duels), "embedded_trials": len(resB), "categories": cats,
               "pooled_by_offset_class": pooled, "offset_grid_duel_counts": {f"{k_[0]},{k_[1]}": v for k_, v in sorted(grid.items())},
               "stageC_checked": xn, "stageC_disagreements": len(xdis)},
              open(out("results.json"), "w", encoding="utf-8"), indent=1)
    with open(out("per_trial.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["duel_index", "dr", "df", "offset_class", "status", "code", "stageC_pure_python_category"])
        wr.writerows(rows)
    with open(out("pooled_by_offset_class.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["offset_class", "trials", "duel", "survival_rate", "not_duel", "invalid", "unknown"])
        for cls in ("corner", "edge", "interior"):
            p = pooled.get(cls)
            if p:
                wr.writerow([cls, p["trials"], p["DUEL"], f"{p['DUEL'] / p['trials']:.4f}", p["NOT_DUEL"], p["INVALID"], p["UNKNOWN"]])
    with open(out("offset_grid.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["dr \\ df"] + [str(d) for d in range(0, 8 - n + 1)])
        for dr in range(0, 8 - n + 1):
            wr.writerow([dr] + [grid.get((dr, df), 0) for df in range(0, 8 - n + 1)])
    with open(out("small_duels.txt"), "w", encoding="utf-8", newline="\n") as f:
        for items in duels:
            f.write(pos_to_str({rc: lab for rc, lab in items}) + "\n")
    with open(out("findings.md"), "w", encoding="utf-8") as f:
        f.write(f"# embed_census v{VERSION}: {n}x{n} k={k} ({a.mode}) -> 8x8\n\n")
        f.write(f"Small-board stage A: legal {cnt.get('legal', 0)}, duels {len(duels)}"
                f"{'' if a.mode == 'exact' else f' (sample of {a.samples} raw positions, seed {a.seed})'}.\n")
        f.write(f"Embedded trials: {len(resB)} ({len(duels)} duels x {len(offs)} offsets).  Stage C cross-checked {xn}, "
                f"disagreements {len(xdis)}.\n\n")
        if gate_ok:
            f.write("Gate passed.\n\n")
        else:
            f.write("## GATE FAILED -- results are NOT interpretable\n\n" + "\n".join(f"- {g}" for g in gate) + "\n\n")
        f.write("## Category counts over all embedded trials\n\n| category | trials |\n|---|---|\n")
        for c in ("DUEL", "mate_in_1", "loud_mate_in_2", "no_quiet_mate_in_2", "no_checking_mate_in_3", "no_legal_move", "INVALID", "UNKNOWN"):
            f.write(f"| {c} | {cats.get(c, 0)} |\n")
        f.write("\n## Survival by offset class (corner = 2 original walls kept, edge = 1, interior = 0)\n\n"
                "| class | trials | still duel | rate |\n|---|---|---|---|\n")
        for cls in ("corner", "edge", "interior"):
            p = pooled.get(cls)
            if p:
                f.write(f"| {cls} | {p['trials']} | {p['DUEL']} | {100 * p['DUEL'] / p['trials']:.1f}% |\n")
        f.write("\n## Offset grid: number of duels surviving at each offset (rows dr, columns df)\n\n")
        for dr in range(0, 8 - n + 1):
            f.write(" ".join(f"{grid.get((dr, df), 0):6d}" for df in range(0, 8 - n + 1)) + "\n")
        f.write("\nDescriptive only.  Trials of one duel are not independent.  Positions are pawnless.\n")
    prov = {"script": os.path.abspath(__file__), "script_sha256_raw": v1.sha(__file__), "script_sha256_lf": v1.sha(__file__, True),
            "v1_script_sha256_raw": v1.sha(v1.__file__), "oracle": os.path.abspath(a.oracle), "oracle_sha256_raw": v1.sha(a.oracle),
            "oracle_sha256_lf": v1.sha(a.oracle, True), "args": vars(a), "python": platform.python_version(),
            "python_chess": chess.__version__, "platform": platform.platform(), "seconds": round(time.time() - t0, 1),
            "gate_ok": gate_ok, "command": sys.argv}
    json.dump(prov, open(out("run_provenance.json"), "w", encoding="utf-8"), indent=1)
    with open(out("SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n") as f:
        for nme in sorted(os.listdir(a.outdir)):
            if nme != "SHA256SUMS.txt":
                f.write(f"{v1.sha(out(nme))}  {nme}\n")
    print(open(out("findings.md"), encoding="utf-8").read())
    print("outputs:", a.outdir)
    return 0 if gate_ok else 2


if __name__ == "__main__":
    sys.exit(main())