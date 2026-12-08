# corpus_solver_check v1.0: independent solver versus the project oracle

Positions: 60.  Both judge strict duel: 59.  Verdict (status and code) agreements: 59.
Root moves compared: 2314; disagreements: 41.
Move generator versus python-chess: root move sets and perft depth 3 equal on 59 of 60 positions.

GATE FAILED: results are NOT interpretable.

- D19|https://lichess.org/bBLHgJtV|ply32: solver_unsupported: castling_rights
- D19|https://lichess.org/bBLHgJtV|ply32: verdict_differs: oracle DUEL/None vs mine UNSUPPORTED/castling_rights
- D19|https://lichess.org/bBLHgJtV|ply32: root_sets_differ: only oracle ['a2a3', 'a2a4', 'b1a3', 'b1c3', 'b1d2'] only mine []
- D19|https://lichess.org/bBLHgJtV|ply32: 41_root_disagreements
- D19|https://lichess.org/bBLHgJtV|ply32: not_judged_duel_by_both: oracle DUEL mine UNSUPPORTED

Descriptive only.  This shows that two implementations of the same predicate agree on these positions; it does not review oracle.py.  The independent solver has no castling and refuses positions with castling rights.
