#!/usr/bin/env python3
"""stalemate_variant_scan.py v1.1
Pre-registered scan for stalemate-variant duels (S-duels) on pawnless small boards.

S-duel definition (fixed 2026-12-25, before any run): White to move, both kings not in
check, and
  (1) no White first move is mate in 1;
  (2) no checking or capturing first move forces mate in <= 2 White moves;
  (3) at least one quiet (non-check, non-capturing) first move forces mate in exactly 2;
  (4) NO checking first move forces mate in exactly 3;
  (5) at least one checking first move forces stalemate in exactly 3 White moves.
"Forces X in exactly k" = minimal k such that, against every legal Black defence, White
reaches X within k White moves; X = checkmate, or X = stalemate (Black to move, not in
check, no legal move). Stalemate is not a win.

Pools (exhaustive, no sampling): pawnless, K, k and k_extra pieces on distinct squares,
each extra piece one of Q R B N q r b n; the White king is enumerated on one square per
D4 orbit and counts are weighted by orbit size; neither king may be in check at the start.
"""

import argparse
import hashlib
import json
import os
import platform
import sys
import time
from datetime import datetime, timezone
from itertools import combinations, product
from multiprocessing import Pool

VERSION = "1.1"
FILES = "abcdefgh"
ORTH = [(1, 0), (-1, 0), (0, 1), (0, -1)]
DIAG = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
KN = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]
EXTRA = "QRBNqrbn"

# Census files: (board, extra) -> (folder, expected strict duels in small_duels.txt)
POOL_FOLDERS = {
    (4, 1): ("mini_worlds/embed_4x4_k1", 116),
    (5, 1): ("mini_worlds/embed_5x5_k1", 232),
    (4, 2): ("mini_worlds/embed_4x4_k2_exact", 6008),
}

# Ledger census totals: (board, extra) -> (legal positions or None, strict duels)
CENSUS = {
    (4, 1): (None, 116),
    (5, 1): (58656, 232),
    (4, 2): (386176, 6008),
}

_GEOM = {}

class Geom(object):
    def __init__(self, n):
        self.n = n
        self.rays = []
        self.knight = []
        self.kingm = []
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
                self.kingm.append([(r + a) * n + (c + b) for a, b in ORTH + DIAG
                                   if 0 <= r + a < n and 0 <= c + b < n])

def geom(n):
    g = _GEOM.get(n)
    if g is None:
        g = _GEOM[n] = Geom(n)
    return g

def attacked(b, sq, by_white, g):
    if by_white:
        K, Q, R, B, N = "K", "Q", "R", "B", "N"
    else:
        K, Q, R, B, N = "k", "q", "r", "b", "n"
    for t in g.knight[sq]:
        if b[t] == N:
            return True
    for t in g.kingm[sq]:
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
    """(from, to, captured) for the side to move; board restored on return."""
    own_king = "K" if white else "k"
    out = []
    for sq in range(len(b)):
        p = b[sq]
        if p == "." or p.isupper() != white:
            continue
        kind = p.upper()
        if kind == "K":
            cands = [[t] for t in g.kingm[sq]]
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

def black_lost(b, k, goal, g):
    """Black to move. True if the goal is reached now or White forces it within k White
    moves (the White move just played counts as the first). goal: 'm' mate, 's' stalemate."""
    moves = legal_moves(b, False, g)
    if not moves:
        in_chk = attacked(b, b.index("k"), True, g)
        return in_chk if goal == "m" else (not in_chk)
    if k <= 1:
        return False
    for f, t, c in moves:
        p = b[f]
        b[t] = p
        b[f] = "."
        ok = white_forces(b, k - 1, goal, g)
        b[f] = p
        b[t] = c
        if not ok:
            return False
    return True

def white_forces(b, k, goal, g):
    """White to move. True if White can force the goal within k White moves."""
    for f, t, c in legal_moves(b, True, g):
        p = b[f]
        b[t] = p
        b[f] = "."
        ok = black_lost(b, k, goal, g)
        b[f] = p
        b[t] = c
        if ok:
            return True
    return False

def root_table(b, g):
    rows = []
    for f, t, c in legal_moves(b, True, g):
        p = b[f]
        b[t] = p
        b[f] = "."
        chk = attacked(b, b.index("k"), True, g)
        cap = c != "."
        mlen = None
        # a non-checking mate is never needed at length 3 by the predicate
        for k in range(1, (3 if chk else 2) + 1):
            if black_lost(b, k, "m", g):
                mlen = k
                break
        slen = None
        if chk and mlen is None:
            for k in range(1, 4):
                if black_lost(b, k, "s", g):
                    slen = k
                    break
        b[f] = p
        b[t] = c
        rows.append((f, t, c, p, chk, cap, mlen, slen))
    return rows

def judge(b, n):
    """(strict_duel, sduel) for a legal position with White to move."""
    g = geom(n)
    rows = root_table(b, g)
    mate1 = loud2 = quiet2 = check3 = stale3 = False
    for f, t, c, p, chk, cap, mlen, slen in rows:
        if mlen == 1:
            mate1 = True
        elif mlen == 2:
            if chk or cap:
                loud2 = True
            else:
                quiet2 = True
        elif mlen == 3 and chk:
            check3 = True
        if chk and mlen is None and slen == 3:
            stale3 = True
    strict = (not mate1) and (not loud2) and quiet2 and check3
    sduel = (not mate1) and (not loud2) and quiet2 and (not check3) and stale3
    return strict, sduel

def parse_pieces(line, n):
    b = ["."] * (n * n)
    for tok in line.split():
        ch = tok[0]
        sq = tok[1:]
        c = FILES.index(sq[0])
        r = int(sq[1:]) - 1
        if not (0 <= r < n and 0 <= c < n) or b[r * n + c] != ".":
            raise ValueError("bad token %r" % tok)
        b[r * n + c] = ch
    return b

def board_to_pieces(b, n):
    w, bl = [], []
    for i, ch in enumerate(b):
        if ch == ".":
            continue
        (w if ch.isupper() else bl).append(ch + FILES[i % n] + str(i // n + 1))
    return " ".join(w + bl)

def self_test():
    g8 = geom(8)
    # stalemate in one: White Kc6 Qb6, Black Ka8 (Qb6 played from b5)
    b = ["."] * 64
    b[42] = "K"        # c6
    b[56] = "k"        # a8
    b[41] = "Q"        # b6
    if not black_lost(b, 1, "s", g8):
        sys.exit("SELF-TEST FAIL: Qb6 not recognised as stalemate")
    if black_lost(b, 1, "m", g8):
        sys.exit("SELF-TEST FAIL: stalemate counted as mate")
    # mate in one: White Kf6 Qg7, Black Kh8 (Qg7 played from g6)
    b = ["."] * 64
    b[45] = "K"        # f6
    b[63] = "k"        # h8
    b[54] = "Q"        # g7
    if not black_lost(b, 1, "m", g8):
        sys.exit("SELF-TEST FAIL: Qg7 not recognised as mate")
    if black_lost(b, 1, "s", g8):
        sys.exit("SELF-TEST FAIL: mate counted as stalemate")
    # a move that leaves Black a legal reply must satisfy neither goal
    b = ["."] * 64
    b[45] = "K"
    b[63] = "k"
    b[38] = "Q"        # g6: Black Kh8 still has g8
    if black_lost(b, 1, "m", g8) or black_lost(b, 1, "s", g8):
        sys.exit("SELF-TEST FAIL: non-terminal position scored as a goal")
    print("self-test PASS (mate, stalemate and non-terminal, 8x8 geometry)")

def work(job):
    weight, s, n = job
    g = geom(n)
    b = list(s)
    if attacked(b, b.index("K"), False, g) or attacked(b, b.index("k"), True, g):
        return (weight, 0, 0, 0, None)
    strict, sduel = judge(b, n)
    return (weight, 1, 1 if strict else 0, 1 if sduel else 0, s if sduel else None)

def gate(repo_root, workers):
    for (n, k), (folder, expected) in sorted(POOL_FOLDERS.items()):
        p = os.path.join(repo_root, *folder.split("/"), "small_duels.txt")
        if not os.path.isfile(p):
            print("gate SKIP (file not found):", p)
            continue
        with open(p, encoding="utf-8") as f:
            lines = [l.strip() for l in f if l.strip()]
        if len(lines) != expected:
            sys.exit("GATE FAIL %s: %d lines, expected %d" % (p, len(lines), expected))
        jobs = [(1, "".join(parse_pieces(l, n)), n) for l in lines]
        bad = 0
        with Pool(workers) as pool:
            for w, legal, strict, sduel, s in pool.imap(work, jobs, chunksize=16):
                if not legal or not strict or sduel:
                    bad += 1
        print("gate %s: %d lines, %d not strict under this judge" % (folder, len(lines), bad))
        if bad:
            sys.exit("GATE FAIL %s: %d lines not strict" % (folder, bad))

def orbits(n):
    maps = []
    for refl in (False, True):
        for rot in range(4):
            def f(r, c, refl=refl, rot=rot, n=n):
                if refl:
                    c = n - 1 - c
                for _ in range(rot):
                    r, c = n - 1 - c, r
                return r, c
            maps.append(f)
    seen = {}
    reps = []
    for r in range(n):
        for c in range(n):
            if (r, c) in seen:
                continue
            orb = sorted({f(r, c) for f in maps})
            for x in orb:
                seen[x] = (r, c)
            reps.append(((r, c), orb))
    return reps

def make_jobs(n, k):
    jobs = []
    total = 0
    for rep, orb in orbits(n):
        w = len(orb)
        ki = rep[0] * n + rep[1]
        others = [s for s in range(n * n) if s != ki]
        for j in others:
            rest = [s for s in others if s != j]
            for cs in combinations(rest, k):
                for types in product(EXTRA, repeat=k):
                    b = ["."] * (n * n)
                    b[ki] = "K"
                    b[j] = "k"
                    for s, t in zip(cs, types):
                        b[s] = t
                    jobs.append((w, "".join(b), n))
                    total += w
    return jobs, total

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pools", default="4x2,4x1,5x1",
                    help="comma list of NxK pools, e.g. 4x2,4x1,5x1")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--repo-root", default=".")
    ap.add_argument("--limit", type=int, default=0,
                    help="judge only the first N candidate jobs (smoke test only; results partial)")
    args = ap.parse_args()

    if os.path.exists(args.outdir):
        sys.exit("STOP: output folder exists: " + args.outdir)

    started = datetime.now(timezone.utc)
    t0 = time.time()

    self_test()
    gate(args.repo_root, args.workers)

    pools = []
    for tok in args.pools.split(","):
        n_s, k_s = tok.split("x")
        pools.append((int(n_s), int(k_s)))

    summaries = []
    for n, k in pools:
        print("pool %dx%d: building the candidate list" % (n, k), flush=True)
        jobs, total = make_jobs(n, k)
        if args.limit:
            jobs = jobs[:args.limit]
        legal = strict = sduel = 0
        examples = []
        done = 0
        with Pool(args.workers) as pool:
            for weight, is_legal, is_strict, is_sduel, s in pool.imap_unordered(work, jobs, chunksize=32):
                done += 1
                if is_legal:
                    legal += weight
                    strict += weight * is_strict
                    sduel += weight * is_sduel
                    if is_sduel:
                        examples.append((weight, board_to_pieces(list(s), n)))
                if done % 5000 == 0:
                    print("  %d/%d jobs, legal %d, strict %d, sduel %d, %.0fs"
                          % (done, len(jobs), legal, strict, sduel, time.time() - t0), flush=True)

        if not args.limit and (n, k) in CENSUS:
            exp_legal, exp_strict = CENSUS[(n, k)]
            if (exp_legal is not None and legal != exp_legal) or strict != exp_strict:
                sys.exit("GATE FAIL %dx%d: legal %d strict %d, ledger says %s %s"
                         % (n, k, legal, strict, exp_legal, exp_strict))
            print("census match %dx%d: legal %d, strict %d" % (n, k, legal, strict), flush=True)

        summaries.append({"board": n, "extra": k, "candidates_weighted": total,
                          "legal": legal, "strict": strict, "sduel": sduel,
                          "sduel_examples": examples[:200]})
        print("POOL %dx%d: legal %d, strict %d, S-duels %d (%.2fs)"
              % (n, k, legal, strict, sduel, time.time() - t0), flush=True)

    os.makedirs(args.outdir)
    results = {"script": "stalemate_variant_scan.py", "version": VERSION,
               "pools": summaries, "limit": args.limit}
    with open(os.path.join(args.outdir, "results.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(results, f, indent=1)

    lines = ["# stalemate_variant_scan v%s" % VERSION, "",
             "S-duel: strict predicate with clause 4 replaced: no checking first move forces",
             "mate in exactly 3, and at least one checking first move forces stalemate in",
             "exactly 3 White moves.", ""]
    for s in summaries:
        lines.append("%dx%d: candidate placements (weighted) %d; legal %d; strict duels %d; S-duels %d"
                     % (s["board"], s["extra"], s["candidates_weighted"], s["legal"],
                        s["strict"], s["sduel"]))
    lines.append("")
    for s in summaries:
        if s["sduel_examples"]:
            lines.append("Examples (%dx%d):" % (s["board"], s["extra"]))
            for w, p in s["sduel_examples"][:30]:
                lines.append("- %s (weight %d)" % (p, w))
            lines.append("")
    if args.limit:
        lines.append("PARTIAL RUN (--limit %d): not a complete pool." % args.limit)
    with open(os.path.join(args.outdir, "findings.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")

    prov = {"script_sha256": sha256_file(os.path.abspath(__file__)), "argv": sys.argv,
            "python": sys.version, "platform": platform.platform(), "workers": args.workers,
            "started_utc": started.isoformat(), "finished_utc": datetime.now(timezone.utc).isoformat(),
            "seconds": round(time.time() - t0, 1)}
    with open(os.path.join(args.outdir, "run_provenance.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(prov, f, indent=1)

    sums = []
    for name in sorted(os.listdir(args.outdir)):
        sums.append("%s  %s" % (sha256_file(os.path.join(args.outdir, name)), name))
    with open(os.path.join(args.outdir, "SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(sums) + "\n")

    print()
    print("\n".join(lines))
    print("outputs in", args.outdir)

if __name__ == "__main__":
    main()