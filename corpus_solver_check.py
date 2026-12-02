#!/usr/bin/env python3
"""corpus_solver_check.py -- independent re-judgement of corpus positions with a pawn-capable pure-Python solver.

QUESTION.  corner_window.classify (python-chess + the project oracle's Solver) and adjudicate_base44.py both rest on
oracle.Solver.len_after, so their agreement is not an independent check of that solver.  Here every position is also
judged by a solver written from scratch: its own FEN parser, its own move generator (pawns, double steps, en passant,
promotions to Q/R/B/N, no castling), its own check and mate logic.  It imports neither python-chess nor oracle.Solver
for judging.  The verdicts are compared with the project oracle, position by position AND root move by root move.

PRE-REGISTERED DEFINITIONS (fixed before this script was run on the project machine)
  Strict duel   (white to move)  1. no root move mates in 1;  2. no LOUD root (check or capture, en passant included)
                forces mate in at most 2;  3. >= 1 QUIET root forces mate in exactly 2;  4. >= 1 CHECKING root forces
                mate in exactly 3.  A promotion is loud only if it also captures or gives check.  Stalemate is not a
                win.  (Same predicate as corner_window.classify.)
  Root length   L = number of White moves, counting the root, in which White forces mate; 1, 2 or 3.
                Computed for every root as 1 or 2 or "more than 2"; the value 3 or "none" is computed only for
                CHECKING roots (that is all the predicate needs).  The oracle's L for a non-checking root is therefore
                compared as: 1, 2, or "more than 2".
  Agreement     per position: same status and same code.  Per root: same set of legal moves, same loud flag, same
                check flag, same normalised L.
  Move generator check   (reference = python-chess, which the oracle itself uses)
                the legal move set at the root, and perft to depth --perft (default 3), must equal python-chess's.
  GATE          every position: move generator agrees with python-chess; solver agrees with the oracle at position
                level and at every root; and (default --expect DUEL) both judge the position a strict duel.  Positions
                with castling rights are refused (the solver has no castling).  Any failure exits 2 and the results
                are NOT interpretable.
  Reporting     descriptive only.
  Limits        what this checks is that two implementations of the same predicate agree on these positions.  It does
                not review oracle.py itself.  Pawn rules covered by the perft check at depth 3 only; a bug that shows
                only deeper would not be caught by perft, but would show as a root-level disagreement if it mattered.

USAGE    python corpus_solver_check.py INPUT.json --oracle oracle.py --outdir NEW_DIR [--workers 4] [--perft 3]
         [--expect DUEL|any] [--budget 5000000]
INPUT    JSON list (or {"positions": [...]}) of {"id", "fen", ...}; .txt/.csv lines "id,fen" also accepted.
Imports corner_window.py (same folder).  Output (NEW directory, refused if it exists): per_position.csv, per_root.csv,
results.json, findings.md, run_provenance.json, SHA256SUMS.txt.
Evidence status: a sandbox run is a hypothesis; a run on the project machine with the project oracle is the finding.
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

import chess          # reference only: oracle side (via corner_window) and the move-generator check
import corner_window as cw

VERSION = "1.0"
ORTH = [(1, 0), (-1, 0), (0, 1), (0, -1)]
DIAG = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
KN = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]
FILES = "abcdefgh"


# ------------------------------------------------------------------ own FEN parser and move generator
def parse_fen(fen):
    parts = fen.split()
    if len(parts) < 4:
        raise ValueError("FEN has fewer than 4 fields")
    rows = parts[0].split("/")
    if len(rows) != 8:
        raise ValueError("FEN needs 8 ranks")
    board = {}
    for i, row in enumerate(rows):
        r, c = 7 - i, 0
        for ch in row:
            if ch.isdigit():
                c += int(ch)
            else:
                if c > 7 or ch.upper() not in "KQRBNP":
                    raise ValueError("bad FEN piece row")
                board[(r, c)] = ("w" if ch.isupper() else "b", ch.upper())
                c += 1
        if c != 8:
            raise ValueError("FEN rank does not have 8 files")
    ep = None
    if parts[3] != "-":
        ep = (int(parts[3][1]) - 1, FILES.index(parts[3][0]))
    return board, parts[1], parts[2], ep


def opp(s):
    return "b" if s == "w" else "w"


def square_attacked(board, sq, by):
    """is square sq attacked by side `by`?  (looks outward from sq)"""
    r, c = sq
    d = 1 if by == "w" else -1
    for dc in (-1, 1):
        if board.get((r - d, c + dc)) == (by, "P"):
            return True
    for dr, dc in KN:
        if board.get((r + dr, c + dc)) == (by, "N"):
            return True
    for dr, dc in ORTH + DIAG:
        if board.get((r + dr, c + dc)) == (by, "K"):
            return True
    for dirs, sl in ((ORTH, "R"), (DIAG, "B")):
        for dr, dc in dirs:
            rr, cc = r + dr, c + dc
            while 0 <= rr < 8 and 0 <= cc < 8:
                p = board.get((rr, cc))
                if p is not None:
                    if p[0] == by and p[1] in (sl, "Q"):
                        return True
                    break
                rr += dr
                cc += dc
    return False


def king_sq(board, side):
    for sq, (col, t) in board.items():
        if col == side and t == "K":
            return sq
    return None


def pseudo(board, side, ep):
    """yield (frm, to, promo, capsq).  capsq is set only for en passant; ordinary captures are 'to in board'."""
    other = opp(side)
    for (r, c), (col, t) in list(board.items()):
        if col != side:
            continue
        if t == "P":
            d = 1 if side == "w" else -1
            start = 1 if side == "w" else 6
            last = 7 if side == "w" else 0
            r1 = r + d
            if not 0 <= r1 <= 7:
                continue
            if (r1, c) not in board:
                if r1 == last:
                    for p in "QRBN":
                        yield ((r, c), (r1, c), p, None)
                else:
                    yield ((r, c), (r1, c), None, None)
                    if r == start and (r + 2 * d, c) not in board:
                        yield ((r, c), (r + 2 * d, c), None, None)
            for dc in (-1, 1):
                cc = c + dc
                if not 0 <= cc <= 7:
                    continue
                o = board.get((r1, cc))
                if o is not None:
                    if o[0] == other and o[1] != "K":
                        if r1 == last:
                            for p in "QRBN":
                                yield ((r, c), (r1, cc), p, None)
                        else:
                            yield ((r, c), (r1, cc), None, None)
                elif ep == (r1, cc) and board.get((r, cc)) == (other, "P"):
                    yield ((r, c), (r1, cc), None, (r, cc))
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
            while 0 <= rr < 8 and 0 <= cc < 8:
                o = board.get((rr, cc))
                if o is not None:
                    if o[0] == other and o[1] != "K":
                        yield ((r, c), (rr, cc), None, None)
                    break
                yield ((r, c), (rr, cc), None, None)
                if not slide:
                    break
                rr += dr
                cc += dc


def play(board, mv):
    frm, to, promo, capsq = mv
    nb = dict(board)
    piece = nb.pop(frm)
    if capsq is not None:
        nb.pop(capsq)
    if promo:
        piece = (piece[0], promo)
    nb[to] = piece
    return nb


def legal(board, side, ep):
    """list of (move, board_after, ep_after) for side to move"""
    other = opp(side)
    ksq = king_sq(board, side)
    res = []
    for mv in pseudo(board, side, ep):
        nb = play(board, mv)
        k = mv[1] if mv[0] == ksq else ksq
        if square_attacked(nb, k, other):
            continue
        piece = board[mv[0]]
        nep = None
        if piece[1] == "P" and abs(mv[1][0] - mv[0][0]) == 2:
            nep = ((mv[0][0] + mv[1][0]) // 2, mv[0][1])
        res.append((mv, nb, nep))
    return res


def uci(mv):
    (r, c), (r2, c2), promo, _ = mv
    return FILES[c] + str(r + 1) + FILES[c2] + str(r2 + 1) + (promo.lower() if promo else "")


# ------------------------------------------------------------------ own mate search
def black_loses(board, n, ep):
    """Black to move.  White has just played; n = White moves allowed in total, counting the one just played.
    True if White forces mate within n."""
    bk = king_sq(board, "b")
    in_check = square_attacked(board, bk, "w")
    if n == 1 and not in_check:
        return False
    replies = legal(board, "b", ep)
    if not replies:
        return in_check              # checkmate; stalemate is not a win
    if n == 1:
        return False
    for _, nb, nep in replies:
        if not white_mates(nb, n - 1, nep):
            return False
    return True


def white_mates(board, n, ep):
    """White to move; can White force mate within n moves?"""
    for _, nb, nep in legal(board, "w", ep):
        if black_loses(nb, n, nep):
            return True
    return False


def classify_mine(fen):
    board, side, castle, ep = parse_fen(fen)
    if castle != "-":
        return {"status": "UNSUPPORTED", "code": "castling_rights", "roots": {}}
    if side != "w":
        return {"status": "INVALID", "code": "black_to_move", "roots": {}}
    wk = [sq for sq, (c, t) in board.items() if c == "w" and t == "K"]
    bk = [sq for sq, (c, t) in board.items() if c == "b" and t == "K"]
    if len(wk) != 1 or len(bk) != 1:
        return {"status": "INVALID", "code": "king_count", "roots": {}}
    if any(t == "P" and r in (0, 7) for (r, c), (col, t) in board.items()):
        return {"status": "INVALID", "code": "pawn_on_back_rank", "roots": {}}
    if square_attacked(board, bk[0], "w"):
        return {"status": "INVALID", "code": "black_king_in_check", "roots": {}}
    if square_attacked(board, wk[0], "b"):
        return {"status": "INVALID", "code": "white_in_check", "roots": {}}
    roots = legal(board, "w", ep)
    if not roots:
        return {"status": "NOT_DUEL", "code": "no_legal_move", "roots": {}}
    info = {}
    bksq = bk[0]
    for mv, nb, nep in roots:
        chk = square_attacked(nb, bksq, "w")
        loud = chk or mv[3] is not None or mv[1] in board
        if black_loses(nb, 1, nep):
            L = "1"
        elif black_loses(nb, 2, nep):
            L = "2"
        elif chk:
            L = "3" if black_loses(nb, 3, nep) else "none"
        else:
            L = ">2"
        info[uci(mv)] = [L, loud, chk]
    rows = list(info.values())
    if any(L == "1" for L, _, _ in rows):
        code = "mate_in_1"
    elif any(loud and L == "2" for L, loud, _ in rows):
        code = "loud_mate_in_2"
    elif not any((not loud) and L == "2" for L, loud, _ in rows):
        code = "no_quiet_mate_in_2"
    elif not any(chk and L == "3" for L, _, chk in rows):
        code = "no_checking_mate_in_3"
    else:
        code = None
    return {"status": "DUEL" if code is None else "NOT_DUEL", "code": code, "roots": info}


def my_perft(board, side, ep, d):
    ms = legal(board, side, ep)
    if d == 1:
        return len(ms)
    o = opp(side)
    return sum(my_perft(nb, o, nep, d - 1) for _, nb, nep in ms)


def ref_perft(b, d):
    if d == 1:
        return b.legal_moves.count()
    n = 0
    for mv in list(b.legal_moves):
        b.push(mv)
        n += ref_perft(b, d - 1)
        b.pop()
    return n


# ------------------------------------------------------------------ comparison
def norm_oracle(L, chk):
    if L == 1:
        return "1"
    if L == 2:
        return "2"
    if chk:
        return "3" if L == 3 else "none"
    return ">2"


def check_one(task):
    pid, fen, perft_depth = task
    out = {"id": pid, "fen": fen, "problems": [], "root_rows": []}
    t0 = time.time()
    try:
        o = cw.classify(fen)
    except Exception as e:          # fail closed, but visible
        o = {"status": "ERROR", "code": type(e).__name__ + ": " + str(e)}
    out["secs_oracle"] = round(time.time() - t0, 2)
    t0 = time.time()
    try:
        m = classify_mine(fen)
    except Exception as e:          # fail closed, but visible
        m = {"status": "ERROR", "code": type(e).__name__ + ": " + str(e), "roots": {}}
    out["secs_mine"] = round(time.time() - t0, 2)
    out["oracle_status"], out["oracle_code"] = o["status"], o.get("code")
    out["mine_status"], out["mine_code"] = m["status"], m.get("code")
    if m["status"] in ("UNSUPPORTED", "ERROR"):
        out["problems"].append(f"solver_{m['status'].lower()}: {m['code']}")
    if o["status"] in ("ERROR", "UNKNOWN"):
        out["problems"].append(f"oracle_{o['status'].lower()}: {o.get('code')}")
    if (o["status"], o.get("code")) != (m["status"], m.get("code")):
        out["problems"].append(f"verdict_differs: oracle {o['status']}/{o.get('code')} vs mine {m['status']}/{m.get('code')}")
    # root-level comparison
    oroots = o.get("roots") or {}
    mroots = m.get("roots") or {}
    if set(oroots) != set(mroots):
        out["problems"].append(f"root_sets_differ: only oracle {sorted(set(oroots) - set(mroots))[:5]} "
                               f"only mine {sorted(set(mroots) - set(oroots))[:5]}")
    ndis = 0
    for u in sorted(set(oroots) | set(mroots)):
        ov = oroots.get(u)
        mv = mroots.get(u)
        oL = norm_oracle(ov[0], ov[2]) if ov else None
        agree = bool(ov and mv and oL == mv[0] and ov[1] == mv[1] and ov[2] == mv[2])
        if not agree:
            ndis += 1
        out["root_rows"].append({"id": pid, "uci": u, "oracle_L": oL, "mine_L": mv[0] if mv else None,
                                 "oracle_loud": ov[1] if ov else None, "mine_loud": mv[1] if mv else None,
                                 "oracle_check": ov[2] if ov else None, "mine_check": mv[2] if mv else None,
                                 "agree": int(agree)})
    out["roots"] = len(set(oroots) | set(mroots))
    out["root_disagreements"] = ndis
    if ndis:
        out["problems"].append(f"{ndis}_root_disagreements")
    # move generator versus python-chess
    out["perft_mine"] = out["perft_ref"] = None
    if perft_depth > 0 and m["status"] not in ("UNSUPPORTED", "ERROR"):
        board, side, castle, ep = parse_fen(fen)
        b = chess.Board(fen)
        ref_roots = {mv.uci() for mv in b.legal_moves}
        my_roots = {uci(x[0]) for x in legal(board, side, ep)}
        if ref_roots != my_roots:
            out["problems"].append("movegen_root_set_differs")
        out["perft_mine"] = my_perft(board, side, ep, perft_depth)
        out["perft_ref"] = ref_perft(b, perft_depth)
        if out["perft_mine"] != out["perft_ref"]:
            out["problems"].append(f"perft{perft_depth}_differs: mine {out['perft_mine']} ref {out['perft_ref']}")
    return out


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("input")
    ap.add_argument("--oracle", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--perft", type=int, default=3)
    ap.add_argument("--expect", choices=["DUEL", "any"], default="DUEL")
    ap.add_argument("--budget", type=int, default=5_000_000)
    a = ap.parse_args()
    if os.path.exists(a.outdir):
        sys.exit(f"STOP: {a.outdir} already exists; choose a new name (evidence is never overwritten).")
    pos = cw.read_input(a.input)
    if not pos:
        sys.exit("STOP: no positions in the input")
    tasks = [(p["id"], p["fen"], a.perft) for p in pos]
    t0 = time.time()
    print(f"checking {len(tasks)} positions with workers={a.workers}, perft depth {a.perft}", flush=True)
    if a.workers > 1:
        with Pool(a.workers, initializer=cw._init, initargs=(a.oracle, a.budget)) as pool:
            res = []
            for i, r in enumerate(pool.imap(check_one, tasks, chunksize=1), 1):
                res.append(r)
                print(f"  {i}/{len(tasks)} {r['id']}: {'ok' if not r['problems'] else 'PROBLEM'}", flush=True)
    else:
        cw._init(a.oracle, a.budget)
        res = []
        for i, t in enumerate(tasks, 1):
            r = check_one(t)
            res.append(r)
            print(f"  {i}/{len(tasks)} {r['id']}: {'ok' if not r['problems'] else 'PROBLEM'}", flush=True)
    elapsed = time.time() - t0

    problems = []
    for r in res:
        for p in r["problems"]:
            problems.append((r["id"], p))
        if a.expect == "DUEL" and not (r["oracle_status"] == "DUEL" and r["mine_status"] == "DUEL"):
            problems.append((r["id"], f"not_judged_duel_by_both: oracle {r['oracle_status']} mine {r['mine_status']}"))
    n_both = sum(1 for r in res if r["oracle_status"] == "DUEL" and r["mine_status"] == "DUEL")
    n_roots = sum(r["roots"] for r in res)
    n_rd = sum(r["root_disagreements"] for r in res)
    n_verdict_agree = sum(1 for r in res if (r["oracle_status"], r["oracle_code"]) == (r["mine_status"], r["mine_code"]))
    gate = not problems

    os.makedirs(a.outdir)
    out = lambda n: os.path.join(a.outdir, n)
    with open(out("per_position.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["id", "oracle_status", "oracle_code", "mine_status", "mine_code", "roots", "root_disagreements",
                     "perft_mine", "perft_ref", "secs_oracle", "secs_mine", "problems", "fen"])
        for r in res:
            wr.writerow([r["id"], r["oracle_status"], r["oracle_code"], r["mine_status"], r["mine_code"], r["roots"],
                         r["root_disagreements"], r["perft_mine"], r["perft_ref"], r["secs_oracle"], r["secs_mine"],
                         "; ".join(r["problems"]), r["fen"]])
    with open(out("per_root.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["id", "uci", "oracle_L", "mine_L", "oracle_loud", "mine_loud", "oracle_check", "mine_check", "agree"])
        for r in res:
            for x in r["root_rows"]:
                wr.writerow([x["id"], x["uci"], x["oracle_L"], x["mine_L"], x["oracle_loud"], x["mine_loud"],
                             x["oracle_check"], x["mine_check"], x["agree"]])
    summary = {"positions": len(res), "both_judge_duel": n_both, "verdict_agreements": n_verdict_agree,
               "roots_compared": n_roots, "root_disagreements": n_rd,
               "perft_depth": a.perft, "perft_equal": sum(1 for r in res if r["perft_mine"] is not None and r["perft_mine"] == r["perft_ref"]),
               "expect": a.expect, "gate_passed": gate, "problems": problems, "elapsed_seconds": round(elapsed, 1)}
    json.dump(summary, open(out("results.json"), "w", encoding="utf-8"), indent=1)
    md = [f"# corpus_solver_check v{VERSION}: independent solver versus the project oracle\n",
          f"Positions: {len(res)}.  Both judge strict duel: {n_both}.  Verdict (status and code) agreements: {n_verdict_agree}.",
          f"Root moves compared: {n_roots}; disagreements: {n_rd}.",
          f"Move generator versus python-chess: root move sets and perft depth {a.perft} equal on "
          f"{summary['perft_equal']} of {len(res)} positions.\n",
          "Gate passed." if gate else "GATE FAILED: results are NOT interpretable.\n"]
    for pid, p in problems:
        md.append(f"- {pid}: {p}")
    md.append("\nDescriptive only.  This shows that two implementations of the same predicate agree on these positions; "
              "it does not review oracle.py.  The independent solver has no castling and refuses positions with castling rights.")
    open(out("findings.md"), "w", encoding="utf-8", newline="\n").write("\n".join(md) + "\n")
    prov = {"script": os.path.abspath(__file__), "script_sha256_raw": sha(__file__), "version": VERSION,
            "oracle": os.path.abspath(a.oracle), "oracle_sha256_raw": sha(a.oracle),
            "corner_window_sha256_raw": sha(cw.__file__), "input": os.path.abspath(a.input),
            "input_sha256_raw": sha(a.input), "python": platform.python_version(), "python_chess": chess.__version__,
            "platform": platform.platform(), "command": sys.argv}
    json.dump(prov, open(out("run_provenance.json"), "w", encoding="utf-8"), indent=1)
    with open(out("SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n") as f:
        for n in sorted(os.listdir(a.outdir)):
            if n != "SHA256SUMS.txt":
                f.write(f"{sha(out(n))}  {n}\n")
    print(open(out("findings.md"), encoding="utf-8").read())
    print("outputs:", a.outdir)
    return 0 if gate else 2


if __name__ == "__main__":
    sys.exit(main())