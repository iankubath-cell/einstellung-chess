#!/usr/bin/env python3
"""probe_corner_anomaly.py v1.0 -- which trials make the 8x8 corner count differ (1,051 versus 1,048)?

QUESTION.  In the sampled 4x4 k=2 board-size run (embed_boards.py, commit 2845850) the corner offsets keep 1,048
duels on 7x7, 9x9, 10x10 and 12x12 but 1,051 on 8x8.  Same duels, same pure-Python solver on every board size.
Which (duel, corner) trials are the 3 extra survivors on 8x8?  Does the project oracle agree with the pure-Python
solver on them?  Is the pattern across board sizes odd (a margin effect) or tied to 8x8 only?

WHAT IT DOES (corner trials only; everything is recomputed, nothing is read from the old run except for the gate)
  1. Regenerates the small-board duels exactly as embed_boards.py does (embed_census.sample_positions with the same
     samples and seed, classified by the pure-Python solver on the small board).
  2. Judges every duel at each of the 4 corner offsets on every board size in --bigs with the pure-Python solver
     (embed_census.Mini), same strict predicate and categories as embed_boards.py.
  3. GATE (needs --run): the duel count and the per-board corner survivor counts must equal the old run's
     by_board_and_class.csv (and results.json n_duels).  If not, this script does not reproduce that run and
     nothing below is interpretable (exit 2).
  4. ODD TRIALS = (duel, corner) pairs whose survive/not-survive status is not the same on every board in
     --bigs that is >= --ref-min (default 7).  For each odd trial: the position on every board size; the per-root mate lengths on every
     board size; the roots whose length changes between board sizes; for each such root, the black replies on the
     bigger board that refute it (relative to the small-board block, so they can be compared across sizes); and
     the PROJECT ORACLE's verdict on the 8x8 position (status, code, every root), compared root by root with the
     pure-Python solver's table.
  Per-root length L: 1, 2, or ">2" for non-checking roots; 1, 2, "3" or "none" for checking roots (the predicate only
  needs mate in 3 for checking roots).  Same normalisation as corpus_solver_check.py.

Reporting is descriptive.  A sandbox run is a hypothesis; a run on the project machine with the project oracle is the
finding.  This script does not decide whether an effect is "real"; it narrows down which positions to arbitrate
(for example with an engine) if the two solvers disagree.

USAGE   python probe_corner_anomaly.py --run mini_worlds\\embed_boards_4x4_k2_sample --oracle oracle.py --outdir NEW_DIR
            [--bigs 6,7,8,9,10,11,12,13,14] [--workers 6]
        (without --run give --small N --k K --mode sample --samples S --seed X; the gate is then skipped)
Imports embed_census.py and corner_window.py (same folder).  Output (NEW directory, refused if it exists):
results.json, per_board_corner.csv, odd_trials.csv, odd_roots.csv, findings.md, run_provenance.json, SHA256SUMS.txt.
"""
import argparse
import csv
import json
import os
import platform
import sys
import time
from collections import Counter, defaultdict
from multiprocessing import Pool

import chess
import embed_census as E

VERSION = "1.0"
v1 = E.v1
FILES = "abcdefghijklmnopqrstuvwxyz"
CORNERS = ("lo_lo", "lo_hi", "hi_lo", "hi_hi")      # rank end _ file end of the board the block touches


def offs(label, n, big):
    r, f = label.split("_")
    return (0 if r == "lo" else big - n), (0 if f == "lo" else big - n)


def move_items(items, dr, df):
    return tuple(((r + dr, c + df), lab) for (r, c), lab in items)


def relkey(mv, dr, df):
    return f"({mv[0][0] - dr},{mv[0][1] - df})>({mv[1][0] - dr},{mv[1][1] - df})"


def sq(rc):
    return FILES[rc[1]] + str(rc[0] + 1)


def _corner_trial(task):
    di, label, big, n, items = task
    dr, df = offs(label, n, big)
    board = {rc: lab for rc, lab in move_items(items, dr, df)}
    return di, label, big, E.CODEMAP[E.Mini(big).classify(board)]


# ------------------------------------------------------------------ per-root table (pure-Python solver)
def root_table(big, board):
    M = E.Mini(big)
    out = {}
    for mv, nb in M.legal(board, "w"):
        cap = board.get(mv[1]) is not None
        chk = M.attacks_king(nb, "w")
        if M.mates(nb, "b", 1):
            L = "1"
        elif M.mates(nb, "b", 2):
            L = "2"
        elif chk:
            L = "3" if M.mates(nb, "b", 3) else "none"
        else:
            L = ">2"
        out[sq(mv[0]) + sq(mv[1])] = (L, int(cap or chk), int(chk), mv)
    return out


def refuting_replies(big, board, mv, L_needed, dr, df):
    """black replies (in the board frame and relative to the block origin) after which White can NOT mate within
    L_needed - 1 further moves, i.e. replies that refute a root that is a mate in L_needed on a smaller board"""
    M = E.Mini(big)
    nb = M.play(board, mv)
    res = []
    for bmv, nbb in M.legal(nb, "b"):
        if not M.mates(nbb, "w", L_needed - 1):
            piece = nb[bmv[0]]
            res.append({"piece": piece[1], "from": sq(bmv[0]), "to": sq(bmv[1]),
                        "rel_from": (bmv[0][0] - dr, bmv[0][1] - df), "rel_to": (bmv[1][0] - dr, bmv[1][1] - df)})
    return res


def norm_oracle(L, chk):
    if L == 1:
        return "1"
    if L == 2:
        return "2"
    if chk:
        return "3" if L == 3 else "none"
    return ">2"


def sha(p):
    return v1.sha(p)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--run", help="embed_boards output folder to reproduce (gate)")
    ap.add_argument("--small", type=int)
    ap.add_argument("--k", type=int)
    ap.add_argument("--mode", choices=["exact", "sample"])
    ap.add_argument("--samples", type=int)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--bigs", default="6,7,8,9,10,11,12,13,14")
    ap.add_argument("--ref-min", type=int, default=7, help="oddness is judged over boards >= this size (default 7)")
    ap.add_argument("--oracle", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--budget", type=int, default=5_000_000)
    ap.add_argument("--workers", type=int, default=1)
    a = ap.parse_args()
    if os.path.exists(a.outdir):
        sys.exit(f"STOP: {a.outdir} already exists; choose a new name (evidence is never overwritten).")
    old = None
    if a.run:
        prov = json.load(open(os.path.join(a.run, "run_provenance.json"), encoding="utf-8"))["args"]
        old = json.load(open(os.path.join(a.run, "results.json"), encoding="utf-8"))
        for key in ("small", "k", "mode", "samples", "seed"):
            if getattr(a, key) is None:
                setattr(a, key, prov.get(key))
    if None in (a.small, a.k, a.mode) or (a.mode == "sample" and (a.samples is None or a.seed is None)):
        sys.exit("STOP: give --run, or --small --k --mode (and --samples --seed for sample mode).")
    n, k = a.small, a.k
    bigs = sorted({int(x) for x in a.bigs.split(",")})
    if 8 not in bigs or any(b <= n for b in bigs):
        sys.exit("STOP: --bigs must include 8 and every size must exceed the small board.")
    t0 = time.time()
    E._init(a.oracle, a.budget, n)

    # ---- 1. duels, as embed_boards.py does
    src = E.raw_positions(n, k) if a.mode == "exact" else E.sample_positions(n, k, a.samples, a.seed)
    duels = []
    if a.workers > 1:
        with Pool(a.workers, initializer=E._init, initargs=(a.oracle, a.budget, n)) as pool:
            for items, code in pool.imap(E._classify_small_item, src, chunksize=64):     # ordered, as in embed_boards.py
                if code == "duel+":
                    duels.append(items)
    else:
        for items in src:
            _, code = E._classify_small_item(items)
            if code == "duel+":
                duels.append(items)
    print(f"stage A: {len(duels)} small-board duels", flush=True)
    problems = []
    if old is not None and old.get("n_duels") != len(duels):
        problems.append(f"duel count {len(duels)} but the old run has n_duels={old.get('n_duels')}")

    # ---- 2. corner trials on every board size
    tasks = [(di, lab, b, n, items) for b in bigs for di, items in enumerate(duels) for lab in CORNERS]
    print(f"stage B: {len(tasks)} corner trials", flush=True)
    if a.workers > 1:
        with Pool(a.workers) as pool:
            res = pool.map(_corner_trial, tasks, chunksize=64)
    else:
        res = [_corner_trial(t) for t in tasks]
    cat = {(di, lab, b): c for di, lab, b, c in res}
    per_board = {b: sum(1 for di in range(len(duels)) for lab in CORNERS if cat[(di, lab, b)] == "DUEL") for b in bigs}
    print("corner survivors by board:", per_board, flush=True)

    # ---- 3. gate against the old run
    if old is not None:
        for b in bigs:
            ob = old["per_board"].get(str(b))
            if ob is not None:
                want = ob["classes"]["corner"]["duel"]
                if per_board[b] != want:
                    problems.append(f"board {b}: corner survivors {per_board[b]} but the old run has {want}")
    gate_ok = not problems

    # ---- 4. odd trials
    ref = [b for b in bigs if b >= a.ref_min]
    pattern_counts = Counter()
    odd = []
    for di in range(len(duels)):
        for lab in CORNERS:
            vec = tuple(int(cat[(di, lab, b)] == "DUEL") for b in ref)
            if len(set(vec)) > 1:
                odd.append((di, lab, vec))
            pattern_counts[vec] += 1
    odd_rows, root_rows, diff_notes = [], [], []
    for di, lab, vec in odd:
        items = duels[di]
        tabs, boards = {}, {}
        for b in bigs:
            dr, df = offs(lab, n, b)
            board = {rc: l for rc, l in move_items(items, dr, df)}
            boards[b] = (board, dr, df)
            tabs[b] = root_table(b, board)
            for r, (L, loud, chk, mvv) in sorted(tabs[b].items()):
                root_rows.append([di, lab, b, r, relkey(mvv, dr, df), loud, chk, L])
        fresh = {b: E.CODEMAP[E.Mini(b).classify(boards[b][0])] for b in bigs}
        for b in bigs:                                    # reproducibility within this run
            if fresh[b] != cat[(di, lab, b)]:
                problems.append(f"trial ({di},{lab}) board {b}: category {fresh[b]} on recomputation, {cat[(di, lab, b)]} before")
        b8 = boards[8][0]
        fen8 = E.to_fen(b8)
        o = v1.classify(fen8)
        oroots = o.get("roots") or {}
        mroots = tabs[8]
        dis = []
        for u in sorted(set(oroots) | set(mroots)):
            ov, mv_ = oroots.get(u), mroots.get(u)
            oL = norm_oracle(ov[0], ov[2]) if ov else None
            if not (ov and mv_ and oL == mv_[0] and ov[1] == mv_[1] and ov[2] == mv_[2]):
                dis.append(u)
        small = " ".join(f"{t if c == 'w' else t.lower()}{sq(rc)}" for rc, (c, t) in sorted(items, key=lambda x: (x[1][0] != 'w', x[1][1] != 'K', x[0])))
        odd_rows.append({"duel_index": di, "corner": lab, "pattern_boards_" + "_".join(map(str, ref)): "".join(map(str, vec)),
                         "categories_by_board": json.dumps({str(b): fresh[b] for b in bigs}),
                         "oracle_8x8_status": o["status"], "oracle_8x8_code": o.get("code"),
                         "oracle_vs_mini_root_disagreements_8x8": len(dis), "fen_8x8": fen8, "small_board_pieces": small})
        # roots whose length changes between board sizes (roots are matched by their squares RELATIVE to the block,
        # because the block moves when the board size changes), and what refutes them
        rel = {}
        for b in bigs:
            dr, df = boards[b][1], boards[b][2]
            rel[b] = {relkey(v[3], dr, df): v for v in tabs[b].values()}
        allroots = sorted(set().union(*[set(t) for t in rel.values()]))
        for r in allroots:
            lens = {b: (rel[b][r][0] if r in rel[b] else "absent") for b in ref}
            if len(set(lens.values())) > 1 and any(v in ("1", "2", "3") for v in lens.values()):    # only roots that mate somewhere
                note = {"duel_index": di, "corner": lab, "root_relative_to_block": r,
                        "length_by_board": {str(b): lens[b] for b in ref}, "refutations": {}}
                good = [b for b in ref if lens[b] in ("1", "2", "3")]
                bad = [b for b in ref if lens[b] not in ("1", "2", "3", "absent")]
                absent = [b for b in ref if lens[b] == "absent"]
                if absent:
                    note["not_a_legal_move_on_boards"] = absent
                for bb in bad:
                    if not good:
                        break
                    L_needed = int(lens[good[0]])
                    board, dr, df = boards[bb]
                    mvv = rel[bb][r][3]
                    note["refutations"][str(bb)] = {"root_is_mate_in_on_board": [good[0], L_needed],
                                                    "black_replies_that_refute": refuting_replies(bb, board, mvv, L_needed, dr, df)[:8]}
                diff_notes.append(note)

    # ---- outputs
    os.makedirs(a.outdir)
    out = lambda nme: os.path.join(a.outdir, nme)
    with open(out("per_board_corner.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["board", "corner_trials", "corner_survivors"])
        for b in bigs:
            wr.writerow([b, len(duels) * 4, per_board[b]])
    cols = list(odd_rows[0].keys()) if odd_rows else ["duel_index"]
    with open(out("odd_trials.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=cols)
        wr.writeheader()
        wr.writerows(odd_rows)
    with open(out("odd_roots.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["duel_index", "corner", "board", "root", "root_relative_to_block", "loud", "check", "L"])
        wr.writerows(root_rows)
    res_json = {"version": VERSION, "n_duels": len(duels), "small": n, "k": k, "mode": a.mode, "samples": a.samples,
                "seed": a.seed, "bigs": bigs, "gate_ok": gate_ok, "problems": problems,
                "corner_survivors_by_board": {str(b): per_board[b] for b in bigs},
                "boards_compared_for_oddness": ref,
                "survival_patterns_over_those_boards": {"".join(map(str, p)): c for p, c in sorted(pattern_counts.items())},
                "odd_trials": len(odd), "roots_changing_length_between_boards": diff_notes}
    json.dump(res_json, open(out("results.json"), "w", encoding="utf-8"), indent=1)
    md = [f"# probe_corner_anomaly v{VERSION}: {n}x{n} k={k} ({a.mode}, seed {a.seed}), corner offsets only\n",
          f"Small-board duels regenerated: {len(duels)}.  Corner trials per board: {len(duels) * 4}.\n",
          "Corner survivors by board: " + ", ".join(f"{b}x{b}: {per_board[b]}" for b in bigs) + ".\n"]
    if old is not None:
        md.append("Gate against the old run: " + ("PASS." if gate_ok else "FAILED -- results NOT interpretable: " + "; ".join(problems)) + "\n")
    else:
        md.append("No --run given: the gate against an old run was skipped.\n")
    md.append(f"Boards compared for oddness: {', '.join(map(str, ref))}.  Survival patterns (one digit per board, 1 = still a duel): "
              + ", ".join(f"{''.join(map(str, p))}: {c}" for p, c in sorted(pattern_counts.items()) if len(set(p)) > 1) + "\n")
    md.append(f"Odd trials (status not the same on every board compared): **{len(odd)}**.\n")
    for r in odd_rows[:20]:
        md.append(f"- duel {r['duel_index']} corner {r['corner']}: categories {r['categories_by_board']}; project oracle on 8x8: "
                  f"{r['oracle_8x8_status']}/{r['oracle_8x8_code']}, root disagreements with the pure-Python solver: "
                  f"{r['oracle_vs_mini_root_disagreements_8x8']}.  8x8 FEN: `{r['fen_8x8']}`")
    if diff_notes:
        md.append("\n## Roots that mate (in 1, 2 or 3) on some board compared and differ between boards (first 30; squares relative to the block: (rank,file) with the block at 0..%d)\n" % (n - 1))
        for d in diff_notes[:30]:
            extra = f", not a legal move on boards {d['not_a_legal_move_on_boards']}" if d.get("not_a_legal_move_on_boards") else ""
            md.append(f"- duel {d['duel_index']} {d['corner']} root {d['root_relative_to_block']}: length by board {d['length_by_board']}{extra}")
            for bb, rr in d["refutations"].items():
                md.append(f"    - on {bb}x{bb} (mate in {rr['root_is_mate_in_on_board'][1]} on {rr['root_is_mate_in_on_board'][0]}x{rr['root_is_mate_in_on_board'][0]}) refuted by: " +
                          "; ".join(f"{x['piece']} {x['rel_from']}->{x['rel_to']}" for x in rr["black_replies_that_refute"][:5]))
    md.append("\nDescriptive only.  A sandbox run is a hypothesis; only a run on the project machine with the project oracle is a finding.\n")
    open(out("findings.md"), "w", encoding="utf-8", newline="\n").write("\n".join(md))
    pv = {"script_sha256_raw": sha(os.path.abspath(__file__)), "embed_census_sha256_raw": sha(E.__file__),
          "corner_window_sha256_raw": sha(v1.__file__), "oracle": os.path.abspath(a.oracle), "oracle_sha256_raw": sha(a.oracle),
          "args": vars(a), "python": platform.python_version(), "python_chess": chess.__version__,
          "platform": platform.platform(), "seconds": round(time.time() - t0, 1), "gate_ok": gate_ok, "command": sys.argv}
    json.dump(pv, open(out("run_provenance.json"), "w", encoding="utf-8"), indent=1)
    with open(out("SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n") as f:
        for nme in sorted(os.listdir(a.outdir)):
            if nme != "SHA256SUMS.txt":
                f.write(f"{sha(out(nme))}  {nme}\n")
    print(open(out("findings.md"), encoding="utf-8").read())
    print("outputs:", a.outdir)
    return 0 if gate_ok else 2


if __name__ == "__main__":
    sys.exit(main())