import os, chess, chess.engine
b = chess.Board("rnb2k2/2qp1p2/p3pQpp/2pP4/1pP1P3/1P4P1/PB3P1P/RN2KB1R w KQ - 2 17")
with chess.engine.SimpleEngine.popen_uci(os.environ["STOCKFISH_PATH"]) as eng:
    for name, uci in [("QUIET KEY 1.d6", "d5d6"), ("CHECK KEY 1.Qh8+", "f6h8")]:
        b.push(chess.Move.from_uci(uci))
        pv = eng.analyse(b, chess.engine.Limit(depth=24, time=60), game=object()).get("pv")
        print(name, "->", b.variation_san(pv))
        b.pop()
