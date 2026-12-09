# duel_engine_probe.py v1.1 -- engine arbitration for a duel candidate.
# usage: python duel_engine_probe.py "<FEN>" <check_key_uci> <quiet_key_uci> [<quiet_key_uci> ...]
# Judge: Stockfish, fixed depth 24 with a 60s cap, fresh engine state per search.
# Exit codes: 0 = DUEL PASS, 1 = FAIL, 2 = setup abort.
#
# v1.1 audit (Lumo, 2026-12-09), over v1.0:
#   1. BUG: negative mates (White getting mated) were counted as small positive
#      mate distances and could spuriously fail clause 2. Now only White-forced
#      mates count; Black-mating lines are displayed but ignored by the clauses.
#   2. BUG: zero quiet keys made clause 3 pass vacuously. Now required.
#   3. CHANGE: the DUEL VERDICT evaluates the strict predicate from the full
#      engine root table; the claimed keys are verified separately, so a wrong
#      key claim cannot condemn a true duel (and gets flagged for correction).
#   4. STOCKFISH_PATH existence check, missing-score guard, per-root progress,
#      deterministic root order. The D19 verdict under v1.0 stands: its root
#      table contained no negative mates.

import os, sys, chess, chess.engine

DEPTH, TCAP = 24, 60.0


def main():
    if len(sys.argv) < 4:
        sys.exit('usage: python duel_engine_probe.py "<FEN>" <check_key_uci> <quiet_key_uci> [...]')
    fen, claimed_check, claimed_quiet = sys.argv[1], sys.argv[2], sys.argv[3:]

    sf = os.environ.get("STOCKFISH_PATH")
    if not sf:
        sys.exit("STOP: set STOCKFISH_PATH first")
    if not os.path.isfile(sf):
        sys.exit("STOP: STOCKFISH_PATH points to no file: " + sf)

    b = chess.Board(fen)
    assert b.is_valid() and b.turn == chess.WHITE, "bad FEN"
    roots = sorted(list(b.legal_moves), key=lambda m: m.uci())

    # clause 1: immediate mates (pure python-chess, no engine needed)
    mate1 = []
    for m in roots:
        b.push(m)
        if b.is_checkmate():
            mate1.append(m.uci())
        b.pop()

    # per-root engine verdicts. counts[u] = total White moves to mate when
    # WHITE forces mate (root included); Black-mating lines and no-mate lines
    # go to notes[u] for display only.
    counts, notes = {}, {}
    print("engine:", end=" ")
    with chess.engine.SimpleEngine.popen_uci(sf) as eng:
        print(eng.id.get("name", "?"))
        for i, m in enumerate(roots, 1):
            b.push(m)
            info = eng.analyse(b, chess.engine.Limit(depth=DEPTH, time=TCAP), game=object())
            b.pop()
            counts[m.uci()] = None
            score = info.get("score")
            if score is not None:
                w = score.white()
                mate = w.mate()
                if mate is not None and mate > 0:
                    counts[m.uci()] = mate + 1
                elif mate is not None and mate < 0:
                    notes[m.uci()] = "black mates in " + str(-mate)
                elif w.score() is not None:
                    notes[m.uci()] = "cp " + str(w.score())
            line = "mate in " + str(counts[m.uci()]) if counts[m.uci()] else notes.get(m.uci(), "no score")
            print("  {}/{} {}: {}".format(i, len(roots), m.uci(), line), flush=True)

    quiet_roots = [m.uci() for m in roots if not b.gives_check(m) and not b.is_capture(m)]
    checking_roots = [m.uci() for m in roots if b.gives_check(m)]
    loud_roots = [u for u in counts if u not in quiet_roots]

    c1 = not mate1
    c2 = all(not (counts[u] is not None and counts[u] <= 2) for u in loud_roots)
    c3 = any(counts[u] == 2 for u in quiet_roots)
    c4 = any(counts[u] == 3 for u in checking_roots)
    claim_ok = (claimed_check in checking_roots and counts.get(claimed_check) == 3
                and all(q in quiet_roots and counts.get(q) == 2 for q in claimed_quiet))

    print()
    print("clause 1  no root mates in 1:", "PASS" if c1 else "FAIL " + str(mate1))
    bad_loud = [u for u in loud_roots if counts[u] is not None and counts[u] <= 2]
    print("clause 2  no loud root mates in <=2:", "PASS" if c2 else "FAIL " + str(bad_loud))
    quiet2 = [u for u in quiet_roots if counts[u] == 2]
    print("clause 3  some quiet root mates in exactly 2:", "PASS" if c3 else "FAIL", quiet2)
    check3 = [u for u in checking_roots if counts[u] == 3]
    print("clause 4  some checking root mates in exactly 3:", "PASS" if c4 else "FAIL", check3)
    print("claimed keys verified:", "PASS" if claim_ok else "FAIL",
          "(check {} -> {}; quiet {})".format(claimed_check, counts.get(claimed_check),
                                              {q: counts.get(q) for q in claimed_quiet}))
    print("castling roots legal:", [m.uci() for m in roots if b.is_castling(m)])
    print("roots forcing mate:", {u: n for u, n in sorted(counts.items()) if n is not None})
    verdict = c1 and c2 and c3 and c4
    print("DUEL VERDICT:", "PASS" if verdict else "FAIL")
    if verdict and not claim_ok:
        print("NOTE: the predicate passes but the claimed keys do not match the engine's")
        print("table - the CSV key record needs correction (precedent: the l3 v1.0 lesson).")
    sys.exit(0 if verdict else 1)


if __name__ == "__main__":
    main()