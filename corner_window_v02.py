#!/usr/bin/env python3
"""corner_window_v02.py -- translation test for certified duel positions (successor to corner_window.py v0.1).

WHY v0.2.  In v0.1 the window class (corner / edge / interior) was fixed by where the two kings stand, so
"corner windows survive more" could not be separated from "this king placement survives".  Interior windows were
never testable.  v0.2 removes the confound by moving the SAME piece set to different board locations.

QUESTION.  Take the smallest piece set (the "core") that still makes a certified position a duel.  Slide that
rigid core to every placement on the 8x8 board (and its left-right mirror).  Does it stay a duel, and does the
answer depend on whether the core's bounding box touches a board corner, one board edge, or nothing?

PRE-REGISTERED DEFINITIONS (fixed before any certified position beyond the 3 stand-ins was run; no tuning after data)
  Position   white to move; 8x8; no castling, no en passant.  Pawns ARE allowed (the certified set contains pawns).
  Duel       as in v0.1 (strict): 1. no root mates in 1;  2. no LOUD root forces mate within 2;
             3. >= 1 QUIET root forces mate in exactly 2;  4. >= 1 CHECKING root forces mate in exactly 3.
             LOUD = gives check OR captures.  PROMOTIONS: a promotion is loud iff it captures or gives check
             (promotion capture = loud; checking promotion = loud; a non-capturing, non-checking promotion is QUIET).
             Each promotion piece is a separate root.  "Forces mate in n" = oracle.Solver.len_after(board, root, 3) == n.
  Core       per position: scan w = 2..7 ascending over every w x w window containing both kings; the first w at which
             at least one window leaves a DUEL after deleting everything outside it gives the core size.  Every window
             at that w that is a DUEL contributes a core (its surviving piece set); identical piece sets are merged.
             If no w < 8 works the position is FULL_BOARD_ONLY and is not translated (its core is the whole board,
             which has one placement).
  Placements for each core: the left-right mirror (or not) followed by every rigid shift (dr, df) that keeps all pieces
             on the board.  Placements giving an identical FEN are counted once.
  Class      by the pieces' BOUNDING BOX: touches a rank edge (rank 1 or 8) and a file edge (a or h) = corner;
             touches exactly one of those two kinds = edge; touches none = interior.  (A box spanning all 8 ranks
             touches the rank edges, etc.)  Class is therefore independent of where the kings stand.
  Not tested (counted separately, never as failures):
             INVALID            pawn on rank 1 or 8, black king attacked with white to move, white king in check, or
                                any other illegal position;
             PAWN_STEP_CHANGED  a pawn's double-step eligibility (white pawn on rank 2 / black pawn on rank 7) differs
                                from the original -- a rule artifact of vertical shifting, not geometry;
             UNKNOWN            solver budget exhausted (never counted as DUEL or NOT_DUEL).
  GATE       (a) the full-board identity of every input position, and (b) the identity placement of every core, must
             come out DUEL.  Otherwise the run is GATE FAILED, results are not interpretable, exit code 2.
  Keys       if quiet_key / check_key are given, they are carried along by the same transform; a placement is
             "keys_preserved" if the transformed keys are still legal and still mate in exactly 2 (quiet) / 3 (check).
             A key whose piece was deleted from the core is "key_piece_deleted".
  Reporting  descriptive only: per-position and pooled counts by class (and by bounding-box size); no significance
             threshold.  Every placement that is NOT_DUEL is listed with its reject code.  Any certified position with
             a NOT_DUEL placement is recorded in findings.md as a finding about that position's geometry (not a defect
             in its certification).
  Limits     n is the number of positions; placements of one core are not independent trials.  Rigid translation also
             changes distance to the promotion rank for pawns -- this is part of what is tested, and is reported by
             listing pawn-bearing cores explicitly.

INPUT   .json / .csv as corner_window.py.   OUTPUT  a NEW directory: results.json, per_placement.csv, per_position.csv,
        pooled_by_class.csv, findings.md, run_provenance.json, SHA256SUMS.txt.
Imports classify/load_oracle/etc. from corner_window.py (v0.1, same directory); its hash is recorded.
Evidence status: a sandbox run is a hypothesis; only a run on the project machine counts as a project finding.
"""
import argparse
import csv
import hashlib
import json
import os
import platform
import sys
import time
from multiprocessing import Pool

import chess

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import corner_window as v1  # noqa: E402

VERSION = "0.2"


def sha(path, lf=False):
    return v1.sha(path, lf)


# ------------------------------------------------------------------ geometry
def bbox_class(r0, f0, bh, bw):
    rank_edge = (r0 == 0) or (r0 + bh == 8)
    file_edge = (f0 == 0) or (f0 + bw == 8)
    if rank_edge and file_edge:
        return "corner"
    return "edge" if (rank_edge or file_edge) else "interior"


def step_state(pieces):
    """frozenset of squares holding a pawn that is on its double-step start rank."""
    s = set()
    for sq, p in pieces.items():
        if p.piece_type == chess.PAWN:
            r = chess.square_rank(sq)
            if (p.color == chess.WHITE and r == 1) or (p.color == chess.BLACK and r == 6):
                s.add(sq)
    return s


def make_board(pieces):
    nb = chess.Board(None)
    nb.turn = chess.WHITE
    nb.castling_rights = 0
    for sq, p in pieces.items():
        nb.set_piece_at(sq, p)
    return nb


def placements(core):
    """Yield (mirror, dr, df, sqmap, pieces) for every rigid placement of `core` (dict sq->Piece), mirror first."""
    out = []
    seen = set()
    for mirror in (False, True):
        base = {}
        for sq, p in core.items():
            f = chess.square_file(sq)
            base[chess.square(7 - f if mirror else f, chess.square_rank(sq))] = (sq, p)
        rs = [chess.square_rank(s) for s in base]
        fs = [chess.square_file(s) for s in base]
        rmin, rmax, fmin, fmax = min(rs), max(rs), min(fs), max(fs)
        bh, bw = rmax - rmin + 1, fmax - fmin + 1
        for r0 in range(0, 9 - bh):
            for f0 in range(0, 9 - bw):
                dr, df = r0 - rmin, f0 - fmin
                sqmap, pieces = {}, {}
                for msq, (osq, p) in base.items():
                    nsq = chess.square(chess.square_file(msq) + df, chess.square_rank(msq) + dr)
                    sqmap[osq] = nsq
                    pieces[nsq] = p
                fen = make_board(pieces).fen()
                if fen in seen:
                    continue
                seen.add(fen)
                out.append({"mirror": mirror, "dr": dr, "df": df, "r0": r0, "f0": f0, "bh": bh, "bw": bw,
                            "class": bbox_class(r0, f0, bh, bw), "sqmap": sqmap, "pieces": pieces, "fen": fen,
                            "mirror_map": (lambda m: (lambda sq: chess.square(7 - chess.square_file(sq), chess.square_rank(sq)) if m else sq))(mirror)})
    return out


def transform_key(board, uci, pl, core):
    """Map an original-board move (uci) through placement pl; return uci string or a status string."""
    if uci is None:
        return None
    if uci == "unparseable":
        return "unparseable"
    mv = chess.Move.from_uci(uci)
    if mv.from_square not in core:
        return "key_piece_deleted"
    nf = pl["sqmap"][mv.from_square]
    to = pl["mirror_map"](mv.to_square)
    r, f = chess.square_rank(to) + pl["dr"], chess.square_file(to) + pl["df"]
    if not (0 <= r < 8 and 0 <= f < 8):
        return "key_off_board"
    return chess.Move(nf, chess.square(f, r), promotion=mv.promotion).uci()


# ------------------------------------------------------------------ workers (module level for Pool)
def _work(task):
    key, fen = task
    return key, v1.classify(fen)


def _init(oracle_path, budget):
    v1._init(oracle_path, budget)


def run_tasks(tasks, a):
    done = {}
    if a.workers > 1:
        with Pool(a.workers, initializer=_init, initargs=(a.oracle, a.budget)) as pool:
            for n, (k, res) in enumerate(pool.imap_unordered(_work, tasks, chunksize=4), 1):
                done[k] = res
                if n % 200 == 0:
                    print(f"  {n}/{len(tasks)}", flush=True)
    else:
        _init(a.oracle, a.budget)
        for n, t in enumerate(tasks, 1):
            k, res = _work(t)
            done[k] = res
            if n % 200 == 0:
                print(f"  {n}/{len(tasks)}", flush=True)
    return done


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("input")
    ap.add_argument("--oracle", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--budget", type=int, default=5_000_000)
    ap.add_argument("--workers", type=int, default=1)
    a = ap.parse_args()
    if os.path.exists(a.outdir):
        sys.exit(f"STOP: {a.outdir} already exists; choose a new name (evidence is never overwritten).")
    positions = v1.read_input(a.input)
    t0 = time.time()

    # ---- phase 1: full-board gate + window scan to find cores
    scan_tasks, scan_meta = [], {}
    for i, p in enumerate(positions):
        b = chess.Board(p["fen"])
        p["_board"] = b
        scan_tasks.append(((i, 8, 0, 0), b.fen()))
        for w in range(2, 8):
            for r0 in range(0, 9 - w):
                for f0 in range(0, 9 - w):
                    if v1.kings_inside(b, r0, f0, w):
                        scan_tasks.append(((i, w, r0, f0), v1.cut(b, r0, f0, w).fen()))
    print(f"phase 1: {len(positions)} positions, {len(scan_tasks)} scan windows", flush=True)
    scan = run_tasks(scan_tasks, a)

    gate_bad, cores = [], {}
    for i, p in enumerate(positions):
        if scan[(i, 8, 0, 0)]["status"] != "DUEL":
            gate_bad.append({"stage": "full_board", "id": p["id"], "fen": p["fen"],
                             "status": scan[(i, 8, 0, 0)]["status"], "code": scan[(i, 8, 0, 0)].get("code")})
        cores[i] = {"w": None, "list": []}
        for w in range(2, 8):
            found = []
            for r0 in range(0, 9 - w):
                for f0 in range(0, 9 - w):
                    r = scan.get((i, w, r0, f0))
                    if r and r["status"] == "DUEL":
                        cb = v1.cut(p["_board"], r0, f0, w)
                        key = frozenset((sq, pc.symbol()) for sq, pc in cb.piece_map().items())
                        if all(key != k for k, _ in found):
                            found.append((key, {sq: pc for sq, pc in cb.piece_map().items()}))
            if found:
                cores[i] = {"w": w, "list": [c for _, c in found]}
                break

    # ---- phase 2: placements of every core
    pl_tasks, pl_meta = [], {}
    for i, p in enumerate(positions):
        b = p["_board"]
        for ci, core in enumerate(cores[i]["list"]):
            orig_step = step_state(core)
            for pi, pl in enumerate(placements(core)):
                k = (i, ci, pi)
                pl["orig_step_n"] = len(orig_step)
                pl_meta[k] = pl
                pl["new_step"] = {pl["sqmap"][s] for s in orig_step}
                pb = pl["pieces"]
                if any(pc.piece_type == chess.PAWN and chess.square_rank(sq) in (0, 7) for sq, pc in pb.items()):
                    pl["pre"] = {"status": "INVALID", "code": "pawn_on_back_rank"}
                elif step_state(pb) != pl["new_step"]:
                    pl["pre"] = {"status": "PAWN_STEP_CHANGED", "code": None}
                else:
                    pl["pre"] = None
                    pl_tasks.append((k, pl["fen"]))
    print(f"phase 2: {len(pl_tasks)} placements to classify", flush=True)
    pdone = run_tasks(pl_tasks, a)

    # ---- phase 3: assemble
    rows, per_pos, pooled = [], [], {}
    q_cache = {}
    for i, p in enumerate(positions):
        b = p["_board"]
        q, c = v1.key_to_uci(b, p["quiet_key"]), v1.key_to_uci(b, p["check_key"])
        pp = {"id": p["id"], "fen": p["fen"], "pieces": len(b.piece_map()), "core_w": cores[i]["w"],
              "n_cores": len(cores[i]["list"]), "has_pawns_in_core": False, "counts": {}, "not_duel": [],
              "identity_ok": True}
        if cores[i]["w"] is None:
            pp["verdict"] = "FULL_BOARD_ONLY"
            per_pos.append(pp)
            continue
        for ci, core in enumerate(cores[i]["list"]):
            if any(pc.piece_type == chess.PAWN for pc in core.values()):
                pp["has_pawns_in_core"] = True
            for pi in range(10 ** 6):
                k = (i, ci, pi)
                if k not in pl_meta:
                    break
                pl = pl_meta[k]
                r = pl["pre"] if pl["pre"] is not None else pdone[k]
                identity = (not pl["mirror"]) and pl["dr"] == 0 and pl["df"] == 0
                if identity and r["status"] != "DUEL":
                    pp["identity_ok"] = False
                    gate_bad.append({"stage": "core_identity", "id": p["id"], "fen": pl["fen"], "status": r["status"],
                                     "code": r.get("code")})
                keys_ok = None
                if r["status"] == "DUEL" and (q or c):
                    tq, tc = transform_key(b, q, pl, core), transform_key(b, c, pl, core)
                    ok = True
                    for t, need, want in ((tq, 2, "quiet"), (tc, 3, "check")):
                        if t is None:
                            continue
                        rr = r["roots"].get(t)
                        if t in ("key_piece_deleted", "key_off_board", "unparseable") or rr is None or rr[0] != need or \
                                (want == "quiet" and rr[1]) or (want == "check" and not rr[2]):
                            ok = False
                    keys_ok = ok
                st = r["status"]
                rows.append({"id": p["id"], "core_idx": ci, "core_w": cores[i]["w"], "mirror": int(pl["mirror"]),
                             "dr": pl["dr"], "df": pl["df"], "bbox_h": pl["bh"], "bbox_w": pl["bw"], "class": pl["class"],
                             "identity": int(identity), "status": st, "code": r.get("code"), "keys_preserved": keys_ok,
                             "fen": pl["fen"]})
                pp["counts"][(pl["class"], st)] = pp["counts"].get((pl["class"], st), 0) + 1
                if st == "NOT_DUEL":
                    pp["not_duel"].append((pl["class"], r.get("code"), pl["fen"]))
                pr = pooled.setdefault((pl["class"], pl["bh"], pl["bw"]), {})
                pr[st] = pr.get(st, 0) + 1
        pp["verdict"] = "TRANSLATION_INVARIANT" if not pp["not_duel"] else "TRANSLATION_SENSITIVE"
        per_pos.append(pp)
    gate_ok = not gate_bad

    # ---- outputs
    os.makedirs(a.outdir)
    out = lambda n: os.path.join(a.outdir, n)
    json.dump({"script_version": VERSION, "gate_ok": gate_ok, "gate_failures": gate_bad,
               "positions": [dict(pp, counts={f"{k[0]}|{k[1]}": v for k, v in pp["counts"].items()}) for pp in per_pos]},
              open(out("results.json"), "w", encoding="utf-8"), indent=1)
    with open(out("per_placement.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["id"])
        wr.writeheader()
        wr.writerows(rows)
    classes = ["corner", "edge", "interior"]
    sts = ["DUEL", "NOT_DUEL", "UNKNOWN", "INVALID", "PAWN_STEP_CHANGED"]
    with open(out("per_position.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["id", "pieces", "core_w", "n_cores", "core_has_pawns", "verdict"] +
                    [f"{c}_{s}" for c in classes for s in sts] + ["fen"])
        for pp in per_pos:
            wr.writerow([pp["id"], pp["pieces"], pp["core_w"], pp["n_cores"], pp["has_pawns_in_core"], pp["verdict"]] +
                        [pp["counts"].get((c, s), 0) for c in classes for s in sts] + [pp["fen"]])
    tot = {}
    for (cl, bh, bw), d in pooled.items():
        for s, n in d.items():
            tot[(cl, s)] = tot.get((cl, s), 0) + n
    with open(out("pooled_by_class.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["class", "bbox_h", "bbox_w"] + sts + ["survival_rate_of_tested"])
        for (cl, bh, bw), d in sorted(pooled.items()):
            t = d.get("DUEL", 0) + d.get("NOT_DUEL", 0)
            wr.writerow([cl, bh, bw] + [d.get(s, 0) for s in sts] + [f"{d.get('DUEL', 0) / t:.4f}" if t else ""])
        for cl in classes:
            t = tot.get((cl, "DUEL"), 0) + tot.get((cl, "NOT_DUEL"), 0)
            wr.writerow([cl, "ALL", "ALL"] + [tot.get((cl, s), 0) for s in sts] + [f"{tot.get((cl, 'DUEL'), 0) / t:.4f}" if t else ""])
    with open(out("findings.md"), "w", encoding="utf-8") as f:
        f.write(f"# corner_window_v02 (translation test) findings\n\nInput: {os.path.basename(a.input)}  "
                f"positions: {len(per_pos)}  placements classified: {len(pl_tasks)}\n\n")
        if not gate_ok:
            f.write("## GATE FAILED -- results are NOT interpretable\n\n")
            for g in gate_bad:
                f.write(f"- [{g['stage']}] {g['id']}: {g['status']} {g['code']}  {g['fen']}\n")
            f.write("\n")
        else:
            f.write("Gate passed: every full-board identity and every core identity placement is DUEL.\n\n")
        f.write("## Pooled counts by class (descriptive; placements of one core are not independent)\n\n"
                "| class | DUEL | NOT_DUEL | UNKNOWN | INVALID | PAWN_STEP_CHANGED |\n|---|---|---|---|---|---|\n")
        for cl in classes:
            f.write(f"| {cl} | " + " | ".join(str(tot.get((cl, s), 0)) for s in sts) + " |\n")
        f.write("\n## Per position\n\n| id | core w | cores | pawns in core | verdict |\n|---|---|---|---|---|\n")
        for pp in per_pos:
            f.write(f"| {pp['id']} | {pp['core_w']} | {pp['n_cores']} | {pp['has_pawns_in_core']} | {pp['verdict']} |\n")
        f.write("\n## Placements that are NOT_DUEL (recorded as findings about position geometry)\n\n")
        any_nd = False
        for pp in per_pos:
            for cl, code, fen in pp["not_duel"]:
                any_nd = True
                f.write(f"- {pp['id']} [{cl}] {code}  {fen}\n")
        if not any_nd:
            f.write("None.\n")
        f.write("\nPositions with FULL_BOARD_ONLY have no smaller core and no translation test.\n")
    prov = {"script": os.path.abspath(__file__), "script_sha256_raw": sha(__file__), "script_sha256_lf": sha(__file__, True),
            "v1_script_sha256_raw": sha(v1.__file__), "v1_script_sha256_lf": sha(v1.__file__, True),
            "oracle": os.path.abspath(a.oracle), "oracle_sha256_raw": sha(a.oracle), "oracle_sha256_lf": sha(a.oracle, True),
            "input": os.path.abspath(a.input), "input_sha256_raw": sha(a.input), "input_sha256_lf": sha(a.input, True),
            "budget": a.budget, "workers": a.workers, "python": platform.python_version(), "python_chess": chess.__version__,
            "platform": platform.platform(), "seconds": round(time.time() - t0, 1), "gate_ok": gate_ok, "command": sys.argv}
    json.dump(prov, open(out("run_provenance.json"), "w", encoding="utf-8"), indent=1)
    with open(out("SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n") as f:
        for n in sorted(os.listdir(a.outdir)):
            if n != "SHA256SUMS.txt":
                f.write(f"{sha(out(n))}  {n}\n")
    print(open(out("findings.md"), encoding="utf-8").read())
    print("outputs:", a.outdir)
    return 0 if gate_ok else 2


if __name__ == "__main__":
    sys.exit(main())