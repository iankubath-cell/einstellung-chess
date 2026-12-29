# Retrograde mate table for 4x4 KQ vs k, from scratch. Stdlib only.
# State: (wk, wq, bk, turn); turn 0 = White to move, 1 = Black to move.
# wq = -1 means the queen has been captured. Squares 0..15 = rank*4+file.
from collections import Counter

def fr(s): return s % 4, s // 4
def sq(f, r): return r * 4 + f
def adjacent(a, b):
    fa, ra = fr(a); fb, rb = fr(b)
    return max(abs(fa - fb), abs(ra - rb)) <= 1

def queen_attacks(q, target, occ):
    if q < 0: return False
    fq, rq = fr(q); ft, rt = fr(target); df, dr = ft - fq, rt - rq
    if df == 0 and dr == 0: return False
    if not (df == 0 or dr == 0 or abs(df) == abs(dr)): return False
    sf = (df > 0) - (df < 0); sr = (dr > 0) - (dr < 0)
    f, r = fq + sf, rq + sr
    while (f, r) != (ft, rt):
        if sq(f, r) in occ: return False
        f += sf; r += sr
    return True

def bk_in_check(s):
    wk, wq, bk, turn = s
    occ = {wk, bk} | ({wq} if wq >= 0 else set())
    return queen_attacks(wq, bk, occ)

def legal_states():
    states = []
    for wk in range(16):
        for wq in [-1] + list(range(16)):
            if wq == wk: continue
            for bk in range(16):
                if bk == wk or bk == wq or adjacent(wk, bk): continue
                for turn in (0, 1):
                    s = (wk, wq, bk, turn)
                    if turn == 0 and bk_in_check(s): continue  # illegal state
                    states.append(s)
    return states

def moves(s):
    """Legal moves as (next_state, gives_check, is_capture)."""
    wk, wq, bk, turn = s; out = []
    if turn == 0:
        f0, r0 = fr(wk)
        for df in (-1, 0, 1):
            for dr in (-1, 0, 1):
                if df == 0 and dr == 0: continue
                f, r = f0 + df, r0 + dr
                if not (0 <= f < 4 and 0 <= r < 4): continue
                dst = sq(f, r)
                if dst in (bk, wq) or adjacent(dst, bk): continue
                ns = (dst, wq, bk, 1)
                out.append((ns, bk_in_check(ns), False))
        if wq >= 0:
            f0, r0 = fr(wq)
            for df, dr in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
                f, r = f0 + df, r0 + dr
                while 0 <= f < 4 and 0 <= r < 4:
                    dst = sq(f, r)
                    if dst in (wk, bk): break
                    ns = (wk, dst, bk, 1)
                    out.append((ns, bk_in_check(ns), False))
                    f += df; r += dr
    else:
        f0, r0 = fr(bk)
        occ = {wk} | ({wq} if wq >= 0 else set())
        for df in (-1, 0, 1):
            for dr in (-1, 0, 1):
                if df == 0 and dr == 0: continue
                f, r = f0 + df, r0 + dr
                if not (0 <= f < 4 and 0 <= r < 4): continue
                dst = sq(f, r)
                if dst == wk or adjacent(dst, wk): continue   # into/near WK: illegal
                cap = (dst == wq)
                if not cap and queen_attacks(wq, dst, occ): continue  # into Q line: illegal
                out.append(((wk, -1 if cap else wq, dst, 0), False, cap))
    return out

def build_table(max_k=6):
    states = legal_states(); idx = set(states)
    succ = {s: [ns for ns, _, _ in moves(s) if ns in idx] for s in states}
    dist = {s: None for s in states}
    for s in states:
        if s[3] == 1 and bk_in_check(s) and not succ[s]: dist[s] = 0
    for k in range(1, max_k + 1):
        for s in states:                     # White nodes: existential
            if dist[s] is None and s[3] == 0 and \
               any(dist[t] is not None and dist[t] <= k - 1 for t in succ[s]):
                dist[s] = k
        for s in states:                     # Black nodes: universal
            if dist[s] is None and s[3] == 1 and succ[s] and \
               all(dist[t] is not None and dist[t] <= k for t in succ[s]):
                dist[s] = k
    return states, idx, dist

STATES, IDX, DIST = build_table()

def strict_duel(root):
    """root: (wk, wq, bk, 0). True iff all four duel clauses hold (table lookup)."""
    if root not in IDX or DIST[root] == 1: return False
    loud_le2 = quiet_exact2 = check_exact3 = False
    for ns, chk, cap in moves(root):
        if ns not in IDX: continue
        total = None if DIST[ns] is None else DIST[ns] + 1
        if (chk or cap) and total is not None and total <= 2: loud_le2 = True
        if not chk and not cap and total == 2: quiet_exact2 = True
        if chk and total == 3: check_exact3 = True
    return quiet_exact2 and check_exact3 and not loud_le2

if __name__ == "__main__":
    print("legal states:", len(STATES))
    print("distance counts:", sorted(Counter(d for d in DIST.values()).items(), key=lambda x: str(x[0])))
    duels = [s for s in STATES if s[3] == 0 and s[1] >= 0 and strict_duel(s)]
    print("KQvK strict duels on 4x4:", len(duels))
    # One specific lookup, e.g. WK b1, WQ a3, BK d2  (record m4k1-0001):
    # a3 = file0,rank2 -> 8 ; b1 -> 1 ; d2 -> file3,rank1 -> 7
    print("m4k1-0001 (Kb1 Qa3 kd2) is strict duel:", strict_duel((1, 8, 7, 0)))