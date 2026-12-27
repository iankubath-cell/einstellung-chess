#!/usr/bin/env python3
"""sduel_embed.py v1.0 -- H1-8x8: small-board S-duels embedded at every offset on an empty 8x8 board.

Pre-registered 2026-12-27 in docs/PREREGISTRATION_H1_8x8.md (commit 36c1b53).
Pools: mini_worlds/h1_sdual_4x4_k1/s_duels.txt (168 lines) and
       mini_worlds/h1_sdual_5x5_k1/s_duels.txt (452 lines), full SHA-256 checked.
Each S-duel is moved rigidly by (dr, df) onto an empty 8x8 board (White to move, no pawns, no
castling) and judged by stalemate_variant_scan.judge(b, 8) v1.1 (unchanged S-duel definition).
Offset class: corner = offset touches a rank edge and a file edge, edge = one, interior = none.
Gate (E4): every --xevery-th trial's strict verdict equals the project oracle
(embed_census.v1.classify); the scan's mate and stalemate recursions equal a python-chess
recursion on random pawnless 8x8 positions.
Usage: python sduel_embed.py --sduel4 PATH --sduel5 PATH --sha4 HEX --sha5 HEX
             --oracle oracle.py --outdir NEW_DIR [--workers 6] [--xevery 10]"""
import argparse, csv, hashlib, json, os, random, sys, time
from datetime import datetime, timezone
from multiprocessing import Pool

import chess
import embed_census as E
import stalemate_variant_scan as S

VERSION = "1.0"


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_list(path, n_expected, n, want):
    with open(path, encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip()]
    if len(lines) != n_expected:
        sys.exit("STOP: %s has %d lines, expected %d" % (path, len(lines), n_expected))
    got = sha(path)
    if got != want.strip().lower():
        sys.exit("STOP: %s hash %s does not equal %s" % (path, got, want))
    for l in lines:
        try:
            S.parse_pieces(l, n)
        except ValueError as e:
            sys.exit("STOP: %s: %s" % (path, e))
    canons = [" ".join(sorted(l.split())) for l in lines]
    if len(set(canons)) != len(canons):
        sys.exit("STOP: duplicate positions in %s (%d lines, %d distinct)"
                 % (path, len(lines), len(set(canons))))
    return lines, got


def shift(arr, n, dr, df):
    out = ["."] * 64
    for i, ch in enumerate(arr):
        if ch == ".":
            continue
        r, c = divmod(i, n)
        out[(r + dr) * 8 + (c + df)] = ch
    return out


def oclass(dr, df, n):
    r_edge = dr == 0 or dr == 8 - n
    f_edge = df == 0 or df == 8 - n
    if r_edge and f_edge:
        return "corner"
    if r_edge or f_edge:
        return "edge"
    return "interior"


def board_fen(arr):
    """Flat 8x8 array (index r*8+c, r=0 is rank 1) to a White-to-move FEN."""
    rows = []
    for r in range(7, -1, -1):
        s = ""
        empty = 0
        for c in range(8):
            ch = arr[r * 8 + c]
            if ch == ".":
                empty += 1
            else:
                if empty:
                    s += str(empty)
                    empty = 0
                s += ch
        if empty:
            s += str(empty)
        rows.append(s)
    return "/".join(rows) + " w - - 0 1"


def _init(oracle, budget):
    E._init(oracle, budget, 8)


def _trial(t):
    pool, idx, line, n, dr, df, do_x = t
    arr = shift(S.parse_pieces(line, n), n, dr, df)
    strict, sduel = S.judge(arr, 8)
    xstat = None
    xagree = None
    if do_x:
        res = E.v1.classify(board_fen(arr))
        xstat = res.get("status", "")
        if xstat in ("DUEL", "NOT_DUEL"):
            xagree = (xstat == "DUEL") == bool(strict)
        else:
            xagree = False
    return (pool, idx, dr, df, oclass(dr, df, n), bool(strict), bool(sduel), xstat, xagree)


def pc_black_lost(bd, k, goal):
    moves = list(bd.legal_moves)
    if not moves:
        return bd.is_checkmate() if goal == "m" else bd.is_stalemate()
    if k <= 1:
        return False
    for m in moves:
        bd.push(m)
        ok = pc_white_forces(bd, k - 1, goal)
        bd.pop()
        if not ok:
            return False
    return True


def pc_white_forces(bd, k, goal):
    for m in list(bd.legal_moves):
        bd.push(m)
        ok = pc_black_lost(bd, k, goal)
        bd.pop()
        if ok:
            return True
    return False


def recursion_selfcheck(rng, trials=120):
    """S.black_lost (goals 'm' and 's') against python-chess on random pawnless 8x8 positions."""
    g = S.geom(8)
    stat = {goal: {"checked": 0, "mismatch": 0} for goal in ("m", "s")}
    for _ in range(trials):
        arr = ["."] * 64
        nw = rng.randrange(2, 4)
        nb = rng.randrange(0, 3)
        sqs = rng.sample(range(64), 2 + nw + nb)
        arr[sqs[0]] = "K"
        arr[sqs[1]] = "k"
        for sq in sqs[2:2 + nw]:
            arr[sq] = rng.choice("QRBN")
        for sq in sqs[2 + nw:]:
            arr[sq] = rng.choice("qrbn")
        bd = chess.Board(board_fen(arr).replace(" w ", " b "))
        if not bd.is_valid():
            continue
        for goal in ("m", "s"):
            for k in (1, 2, 3):
                a = S.black_lost(list(arr), k, goal, g)
                b = pc_black_lost(bd.copy(), k, goal)
                stat[goal]["checked"] += 1
                if a != b:
                    stat[goal]["mismatch"] += 1
    return stat


def self_test():
    arr = S.parse_pieces("Ka1 Qc4 kd1", 4)
    assert arr.count(".") == 13
    s = shift(arr, 4, 0, 0)
    assert s[0] == "K" and s[26] == "Q" and s[3] == "k"
    assert board_fen(s) == "8/8/8/8/2Q5/8/8/K2k4 w - - 0 1"
    assert oclass(0, 0, 4) == "corner" and oclass(0, 1, 4) == "edge" and oclass(1, 1, 4) == "interior"
    assert oclass(4, 4, 4) == "corner" and oclass(4, 2, 4) == "edge"
    assert oclass(0, 3, 5) == "corner" and oclass(1, 3, 5) == "edge" and oclass(3, 3, 5) == "corner"
    assert oclass(1, 1, 5) == "interior"
    print("self-test PASS (shift, offset class, FEN builder)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sduel4", required=True)
    ap.add_argument("--sduel5", required=True)
    ap.add_argument("--sha4", required=True)
    ap.add_argument("--sha5", required=True)
    ap.add_argument("--oracle", required=True)
    ap.add_argument("--budget", type=int, default=5_000_000)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--xevery", type=int, default=10)
    ap.add_argument("--seed", type=int, default=20261227)
    a = ap.parse_args()
    if os.path.exists(a.outdir):
        sys.exit("STOP: output folder exists: " + a.outdir)
    self_test()
    lines4, h4 = load_list(a.sduel4, 168, 4, a.sha4)
    lines5, h5 = load_list(a.sduel5, 452, 5, a.sha5)
    start = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    t0 = time.time()
    tasks = []
    for pool, lines, n in (("A_4x4_k1", lines4, 4), ("B_5x5_k1", lines5, 5)):
        for idx, line in enumerate(lines):
            for dr in range(0, 9 - n):
                for df in range(0, 9 - n):
                    tasks.append((pool, idx, line, n, dr, df, (len(tasks) % a.xevery == 0)))
    print("trials:", len(tasks), flush=True)
    out = []
    if a.workers > 1:
        with Pool(a.workers, initializer=_init, initargs=(a.oracle, a.budget)) as p:
            for i, r in enumerate(p.imap(_trial, tasks, chunksize=16), 1):
                out.append(r)
                if i % 1000 == 0:
                    print(" ", i, flush=True)
    else:
        _init(a.oracle, a.budget)
        for i, t in enumerate(tasks, 1):
            out.append(_trial(t))
            if i % 1000 == 0:
                print(" ", i, flush=True)
    rec = recursion_selfcheck(random.Random(a.seed))

    per = {}
    xc = xd = 0
    for pool, idx, dr, df, cls, strict, sduel, xstat, xagree in out:
        pr = per.setdefault(pool, {"trials": 0, "survivors": 0, "by_class": {}})
        pr["trials"] += 1
        bc = pr["by_class"].setdefault(cls, {"trials": 0, "survivors": 0})
        bc["trials"] += 1
        if sduel:
            pr["survivors"] += 1
            bc["survivors"] += 1
        if xstat is not None:
            xc += 1
            if not xagree:
                xd += 1

    total = sum(p["survivors"] for p in per.values())
    interior = sum(p["by_class"].get("interior", {}).get("survivors", 0) for p in per.values())
    noncorner = sum(p["survivors"] - p["by_class"].get("corner", {}).get("survivors", 0) for p in per.values())
    gate_ok = (xc > 0 and xd == 0
               and rec["m"]["checked"] > 0 and rec["m"]["mismatch"] == 0
               and rec["s"]["checked"] > 0 and rec["s"]["mismatch"] == 0)
    res = {"script": "sduel_embed.py", "version": VERSION,
           "script_sha256": sha(os.path.abspath(__file__)),
           "oracle_sha256": sha(a.oracle),
           "inputs": {"sduel4": {"sha256": h4, "lines": 168},
                      "sduel5": {"sha256": h5, "lines": 452}},
           "trials": len(tasks), "pools": per,
           "totals": {"survivors": total, "interior_survivors": interior,
                      "noncorner_survivors": noncorner},
           "predictions": {"E1_holds": total >= 1, "E2_holds": interior == 0,
                           "E3_holds": noncorner == 0, "E4_holds": gate_ok},
           "gate": {"xchecked": xc, "xdisagreements": xd,
                    "mate_checked": rec["m"]["checked"], "mate_mismatches": rec["m"]["mismatch"],
                    "stalemate_checked": rec["s"]["checked"], "stalemate_mismatches": rec["s"]["mismatch"],
                    "recursion_seed": a.seed},
           "seconds": round(time.time() - t0, 1)}

    os.makedirs(a.outdir)
    lines_by_pool = {"A_4x4_k1": lines4, "B_5x5_k1": lines5}
    sizes = {"A_4x4_k1": 4, "B_5x5_k1": 5}
    with open(os.path.join(a.outdir, "per_trial.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["pool", "duel_index", "dr", "df", "offset_class", "strict", "sduel",
                    "x_oracle_status", "x_agree"])
        for pool, idx, dr, df, cls, strict, sduel, xstat, xagree in out:
            w.writerow([pool, idx, dr, df, cls, int(strict), int(sduel),
                        xstat if xstat is not None else "",
                        "" if xagree is None else int(xagree)])
    with open(os.path.join(a.outdir, "survivors.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["pool", "duel_index", "dr", "df", "offset_class", "small_pos", "fen_8x8"])
        for pool, idx, dr, df, cls, strict, sduel, xstat, xagree in out:
            if sduel:
                arr = shift(S.parse_pieces(lines_by_pool[pool][idx], sizes[pool]),
                            sizes[pool], dr, df)
                w.writerow([pool, idx, dr, df, cls, lines_by_pool[pool][idx], board_fen(arr)])
    with open(os.path.join(a.outdir, "findings.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("# sduel_embed v1.0 (H1-8x8)\n\n")
        f.write("Pre-registered in docs/PREREGISTRATION_H1_8x8.md (commit 36c1b53).\n\n")
        for pool in sorted(per):
            p = per[pool]
            f.write("- %s: %d survivors of %d trials\n" % (pool, p["survivors"], p["trials"]))
            for cls in ("corner", "edge", "interior"):
                b = p["by_class"].get(cls)
                if b:
                    f.write("  - %s: %d of %d\n" % (cls, b["survivors"], b["trials"]))
        f.write("\nE1 (>=1 survivor): %s\nE2 (no interior): %s\nE3 (corner only): %s\nE4 (gate): %s\n"
                % (total >= 1, interior == 0, noncorner == 0, gate_ok))
    with open(os.path.join(a.outdir, "results.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1, sort_keys=True); f.write("\n")
    end = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(os.path.join(a.outdir, "run_provenance.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"script": "sduel_embed.py", "version": VERSION, "start_utc": start, "end_utc": end,
                   "workers": a.workers, "xevery": a.xevery, "seed": a.seed}, f, indent=1, sort_keys=True)
        f.write("\n")
    with open(os.path.join(a.outdir, "SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n") as f:
        for nm in sorted(os.listdir(a.outdir)):
            if nm != "SHA256SUMS.txt":
                f.write("%s  %s\n" % (sha(os.path.join(a.outdir, nm)), nm))
    print(json.dumps(res, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()