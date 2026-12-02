#!/usr/bin/env python3
"""embed_boards.py -- mini-world duels dropped onto empty boards of SEVERAL sizes (runs on the project machine).

QUESTION.  embed_census.py places every strict duel found on a small N x N board onto an otherwise empty 8x8 board at
every offset.  Here the same duels are placed on empty B x B boards for several B (for example 6 to 12).  Does the
survival rate, by offset class, depend on B?  (corner = 2 of the small board's walls kept, edge = 1, interior = 0.)

TIER.  The project oracle (python-chess) can only judge 8x8.  Boards other than 8x8 are therefore judged by the
pure-Python solver in embed_census.py (class Mini), alone.  That solver is tied to the project oracle INSIDE this run:
8 must be among --bigs, and every --xevery-th embedded trial on the 8x8 board is also judged by the project oracle
(corner_window.classify); the two must agree on the category.  The same pure-Python solver also reproduces the exact
C-census counts in exact mode (gate below).  Results for B other than 8 are "pure-Python solver, validated on 8x8".

PRE-REGISTERED DEFINITIONS (fixed before this script was run on the project machine)
  Small-board position, strict duel, stage A, offset classes   exactly as in embed_census.py.
  Offsets      every (dr, df) with 0 <= dr, df <= B - N.  Class: corner if the offset touches a rank edge AND a file
               edge of the B x B board, edge if exactly one, interior if neither.
  Trial        the small-board position moved rigidly by (dr, df) onto the empty B x B board, judged by the same
               strict predicate (pure-Python solver; no castling, no pawns).
  GATE         (i) exact mode with (N, K) in embed_census.EXPECTED: legal and duel counts equal the C census;
               (ii) 8 in --bigs, exact mode with an EXPECTED_EMBED_8 entry: the 8x8 category counts equal the C census;
               (iii) every cross-checked 8x8 trial: pure-Python and project oracle agree.  A failed gate means the
               results are NOT interpretable (exit 2).
  Reporting    descriptive only: per board size and offset class the trials, the survivors, the rate, the number of
               distinct offsets, and survivors per offset; the survivors at every offset.  No thresholds, no fitted
               formula.  Any pattern across B is something to look at, not a result of this script.
  Limits       pawnless positions only; sampled mode gives a sample of the small-board duels; one rigid placement per
               offset, so trials of one duel are not independent; boards other than 8x8 rest on the pure-Python solver
               alone (see TIER).

USAGE    python embed_boards.py --small 4 --k 1 --bigs 5,6,7,8,9,10,12 --oracle oracle.py --outdir NEW_DIR [--workers 6]
         python embed_boards.py --small 4 --k 2 --mode sample --samples 20000 --seed 3 --bigs 6,8,10 --oracle oracle.py
                --outdir NEW_DIR [--workers 6] [--xevery 10]
Imports embed_census.py and corner_window.py (same folder).  Output (NEW directory, refused if it exists): results.json,
per_trial.csv, by_board_and_class.csv, offset_survivors.csv, findings.md, run_provenance.json, SHA256SUMS.txt.
Evidence status: a sandbox run is a hypothesis; a run on the project machine is the finding.
"""
import argparse
import csv
import json
import os
import platform
import sys
import time
from multiprocessing import Pool

import chess
import embed_census as E

VERSION = "1.0"
v1 = E.v1


def _trial(task):
    """task = (key, moved_items, big, do_x).  Returns (key, category, xcheck)."""
    key, items, big, do_x = task
    board = {rc: lab for rc, lab in items}
    code = E.Mini(big).classify(board)
    cat = E.CODEMAP[code]
    x = None
    if do_x:                                   # big == 8 only: project oracle on the same position
        res = v1.classify(E.to_fen(board))
        mine = res["status"] if res["status"] in ("DUEL", "INVALID", "UNKNOWN") else res["code"]
        agree = (mine == cat) or (res["status"] == "NOT_DUEL" and res["code"] == cat)
        x = (mine, bool(agree))
    return key, cat, x


def run_pool(workers, oracle, budget, n, fn, iterable, chunksize, label):
    out = []
    if workers > 1:
        with Pool(workers, initializer=E._init, initargs=(oracle, budget, n)) as pool:
            for i, r in enumerate(pool.imap(fn, iterable, chunksize=chunksize), 1):
                out.append(r)
                if i % 2000 == 0:
                    print(f"  {label} {i}", flush=True)
    else:
        E._init(oracle, budget, n)
        for i, x in enumerate(iterable, 1):
            out.append(fn(x))
            if i % 2000 == 0:
                print(f"  {label} {i}", flush=True)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--small", type=int, required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--mode", choices=["exact", "sample"], default="exact")
    ap.add_argument("--samples", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--bigs", required=True, help="comma list of board sizes, all larger than --small, must include 8")
    ap.add_argument("--xevery", type=int, default=10, help="cross-check every X-th 8x8 trial with the project oracle")
    ap.add_argument("--oracle", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--budget", type=int, default=5_000_000)
    ap.add_argument("--workers", type=int, default=1)
    a = ap.parse_args()
    if os.path.exists(a.outdir):
        sys.exit(f"STOP: {a.outdir} already exists; choose a new name (evidence is never overwritten).")
    n, k = a.small, a.k
    bigs = sorted({int(x) for x in a.bigs.split(",")})
    if any(b <= n for b in bigs):
        sys.exit(f"STOP: every board size must be larger than the small board ({n}).")
    if 8 not in bigs:
        sys.exit("STOP: 8 must be among --bigs, so that the run ties the pure-Python solver to the project oracle.")
    t0 = time.time()

    # ---- stage A: small-board duels (pure-Python solver, as in embed_census)
    src = E.raw_positions(n, k) if a.mode == "exact" else E.sample_positions(n, k, a.samples, a.seed)
    print(f"stage A ({a.mode}): classifying small-board positions on a {n}x{n} board, k={k}", flush=True)
    resA = run_pool(a.workers, a.oracle, a.budget, n, E._classify_small_item, src, 64, "A")
    cnt, duels = {}, []
    for items, code in resA:
        if code is None:
            continue
        cnt["legal"] = cnt.get("legal", 0) + 1
        cnt[code] = cnt.get(code, 0) + 1
        if code == "duel+":
            duels.append(items)
    print(f"stage A: legal={cnt.get('legal', 0)} duels={len(duels)}", flush=True)
    gate = []
    if a.mode == "exact" and (n, k) in E.EXPECTED:
        el, ed = E.EXPECTED[(n, k)]
        if cnt.get("legal", 0) != el or len(duels) != ed:
            gate.append(f"stage A: legal={cnt.get('legal', 0)} duels={len(duels)} but the C census has legal={el} duels={ed}")

    # ---- stage B: every duel at every offset on every board size
    per_board = {}
    xn = 0
    xdis = []
    cats8 = {}
    rows = []
    for big in bigs:
        offs = [(dr, df) for dr in range(big - n + 1) for df in range(big - n + 1)]
        tasks, meta = [], {}
        for di, items in enumerate(duels):
            for oi, (dr, df) in enumerate(offs):
                key = (di, oi)
                moved = tuple(((r + dr, c + df), lab) for (r, c), lab in items)
                tasks.append((key, moved, big, big == 8 and (len(tasks) % a.xevery == 0)))
                meta[key] = (dr, df, E.offset_class(dr, df, n, big))
        print(f"stage B, board {big}x{big}: {len(duels)} duels x {len(offs)} offsets = {len(tasks)} trials", flush=True)
        res = run_pool(a.workers, a.oracle, a.budget, n, _trial, tasks, 8, f"B{big}")
        classes = {}
        grid = {}
        cats = {}
        for key, cat, x in res:
            dr, df, cls = meta[key]
            cats[cat] = cats.get(cat, 0) + 1
            pr = classes.setdefault(cls, {"trials": 0, "duel": 0})
            pr["trials"] += 1
            if cat == "DUEL":
                pr["duel"] += 1
                grid[(dr, df)] = grid.get((dr, df), 0) + 1
            if x is not None:
                xn += 1
                if not x[1]:
                    xdis.append((key, cat, x[0]))
            rows.append((big, key[0], dr, df, cls, cat))
        noffs = {}
        for dr, df in offs:
            c = E.offset_class(dr, df, n, big)
            noffs[c] = noffs.get(c, 0) + 1
        per_board[big] = {"offsets": len(offs), "offsets_by_class": noffs, "classes": classes, "grid": grid, "categories": cats}
        if big == 8:
            cats8 = {"trials": len(res), **cats}
    if xdis:
        gate.append(f"stage C: {len(xdis)} disagreements between project oracle and pure-Python solver in {xn} "
                    f"cross-checked 8x8 trials, e.g. {xdis[:3]}")
    if a.mode == "exact" and (n, k) in E.EXPECTED_EMBED_8 and n <= 8:
        exp = E.EXPECTED_EMBED_8[(n, k)]
        got = {"trials": cats8.get("trials", 0), **{c: cats8.get(c, 0) for c in ("mate_in_1", "loud_mate_in_2", "no_quiet_mate_in_2",
                                                                                    "no_checking_mate_in_3", "DUEL")}}
        if got != exp:
            gate.append(f"8x8 category counts differ from the C census: got {got} expected {exp}")
    gate_ok = not gate

    # ---- outputs
    os.makedirs(a.outdir)
    out = lambda nme: os.path.join(a.outdir, nme)
    json.dump({"script_version": VERSION, "small": n, "k": k, "mode": a.mode,
               "samples": a.samples if a.mode == "sample" else None, "seed": a.seed if a.mode == "sample" else None,
               "bigs": bigs, "gate_ok": gate_ok, "gate_failures": gate, "stageA": cnt, "n_duels": len(duels),
               "stageC_checked_on_8x8": xn, "stageC_disagreements": len(xdis),
               "per_board": {str(b): {"offsets": v["offsets"], "offsets_by_class": v["offsets_by_class"],
                                      "classes": v["classes"], "categories": v["categories"]}
                             for b, v in per_board.items()}},
              open(out("results.json"), "w", encoding="utf-8"), indent=1)
    with open(out("per_trial.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["board", "duel_index", "dr", "df", "offset_class", "category"])
        wr.writerows(rows)
    with open(out("by_board_and_class.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["board", "offset_class", "offsets", "trials", "duel", "survival_rate", "survivors_per_offset"])
        for b in bigs:
            for cls in ("corner", "edge", "interior"):
                p = per_board[b]["classes"].get(cls)
                if p:
                    no = per_board[b]["offsets_by_class"][cls]
                    wr.writerow([b, cls, no, p["trials"], p["duel"], f"{p['duel'] / p['trials']:.4f}", f"{p['duel'] / no:.2f}"])
    with open(out("offset_survivors.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["board", "dr", "df", "offset_class", "survivors"])
        for b in bigs:
            for dr in range(b - n + 1):
                for df in range(b - n + 1):
                    wr.writerow([b, dr, df, E.offset_class(dr, df, n, b), per_board[b]["grid"].get((dr, df), 0)])
    with open(out("findings.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# embed_boards v{VERSION}: {n}x{n} k={k} ({a.mode}) onto boards {', '.join(str(b) for b in bigs)}\n\n")
        f.write(f"Small-board stage A: legal {cnt.get('legal', 0)}, duels {len(duels)}"
                f"{'' if a.mode == 'exact' else f' (sample of {a.samples} raw positions, seed {a.seed})'}.\n")
        f.write(f"Pure-Python solver versus project oracle on the 8x8 trials: {xn} cross-checked, "
                f"disagreements {len(xdis)}.\n\n")
        f.write("Tier: boards other than 8x8 are judged by the pure-Python solver alone; it is validated against the "
                "project oracle on 8x8 in this run.\n\n")
        if gate_ok:
            f.write("Gate passed.\n\n")
        else:
            f.write("## GATE FAILED -- results are NOT interpretable\n\n" + "\n".join(f"- {g}" for g in gate) + "\n\n")
        f.write("## Survivors by board size and offset class (corner = 2 walls kept, edge = 1, interior = 0)\n\n"
                "| board | class | offsets | trials | still duel | rate | per offset |\n|---|---|---|---|---|---|---|\n")
        for b in bigs:
            for cls in ("corner", "edge", "interior"):
                p = per_board[b]["classes"].get(cls)
                if p:
                    no = per_board[b]["offsets_by_class"][cls]
                    f.write(f"| {b}x{b} | {cls} | {no} | {p['trials']} | {p['duel']} | "
                            f"{100 * p['duel'] / p['trials']:.1f}% | {p['duel'] / no:.1f} |\n")
        f.write("\nDescriptive only.  Trials of one duel are not independent.  Positions are pawnless.\n")
    prov = {"script": os.path.abspath(__file__), "script_sha256_raw": v1.sha(__file__),
            "embed_census_sha256_raw": v1.sha(E.__file__), "corner_window_sha256_raw": v1.sha(v1.__file__),
            "oracle": os.path.abspath(a.oracle), "oracle_sha256_raw": v1.sha(a.oracle), "args": vars(a),
            "python": platform.python_version(), "python_chess": chess.__version__, "platform": platform.platform(),
            "seconds": round(time.time() - t0, 1), "gate_ok": gate_ok, "command": sys.argv}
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