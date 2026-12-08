# d19_engine_probe.py v0.1 -- engine arbitration for D19, the castling-rights duel candidate
# Four clauses: (1) no root mates in 1; (2) NO loud (check/capture) root forces mate in <=2;
# (3) d5d6 (quiet) forces mate in exactly 2; (4) f6h8 / Qh8+ (checking) forces mate in exactly 3.
# Engine verdicts: PASS / FAIL / per-root mate counts printed. Judge is Stockfish at depth 24.
import os, sys, chess, chess.engine

FEN = "rnb2k2/2qp1p2/p3pQpp/2pP4/1pP1P3/1P4P1/PB3P1P/RN2KB1R w KQ - 2 17"
QUIET, CHECK = "d5d6", "f6h8"
DEPTH, TCAP = 24, 60.0
sf = os.environ.get("STOCKFISH_PATH")
if not sf:
    sys.exit("STOP: set STOCKFISH_PATH first (set STOCKFISH_PATH=C:\\path\\to\\stockfish.exe)")

b = chess.Board(FEN)
assert b.is_valid() and b.turn == chess.WHITE, "bad FEN"
print("engine:", end=" ")
with chess.engine.SimpleEngine.popen_uci(sf) as eng:
    print(eng.id.get("name", "?"))
    mate1 = []
    for m in list(b.legal_moves):
        b.push(m)
        if b.is_checkmate():
            mate1.append(m.uci())
        b.pop()
    counts = {}
    for m in list(b.legal_moves):
        b.push(m)
        info = eng.analyse(b, chess.engine.Limit(depth=DEPTH, time=TCAP), game=object())
        w = info["score"].white()
        counts[m.uci()] = None if w.mate() is None else w.mate() + 1  # total White moves to mate
        b.pop()

loud = [u for u in counts if b.gives_check(chess.Move.from_uci(u)) or b.is_capture(chess.Move.from_uci(u))]
c1 = not mate1
c2 = all(not (counts[u] is not None and counts[u] <= 2) for u in loud)
c3 = counts.get(QUIET) == 2 and not b.gives_check(chess.Move.from_uci(QUIET)) and not b.is_capture(chess.Move.from_uci(QUIET))
c4 = counts.get(CHECK) == 3 and b.gives_check(chess.Move.from_uci(CHECK))
print("clause 1  no root mates in 1:", "PASS" if c1 else "FAIL " + str(mate1))
print("clause 2  no loud root mates in <=2:", "PASS" if c2 else "FAIL " + str([u for u in loud if counts[u] is not None and counts[u] <= 2]))
print("clause 3  d5d6 quiet mate in exactly 2:", "PASS" if c3 else "FAIL (count=" + str(counts.get(QUIET)) + ")")
print("clause 4  Qh8+ check mate in exactly 3:", "PASS" if c4 else "FAIL (count=" + str(counts.get(CHECK)) + ")")
print("DUEL VERDICT:", "PASS" if (c1 and c2 and c3 and c4) else "FAIL")
print("loud roots:", loud)
print("roots with a found forced mate:", {u: n for u, n in sorted(counts.items()) if n is not None})