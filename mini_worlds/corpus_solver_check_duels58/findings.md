# corpus_solver_check v1.0: independent solver versus the project oracle

Positions: 58.  Both judge strict duel: 57.  Verdict (status and code) agreements: 57.
Root moves compared: 2378; disagreements: 51.
Move generator versus python-chess: root move sets and perft depth 3 equal on 57 of 58 positions.

GATE FAILED: results are NOT interpretable.

- D16|https://lichess.org/XS5PWImn|ply65: solver_unsupported: castling_rights
- D16|https://lichess.org/XS5PWImn|ply65: verdict_differs: oracle DUEL/None vs mine UNSUPPORTED/castling_rights
- D16|https://lichess.org/XS5PWImn|ply65: root_sets_differ: only oracle ['a1a2', 'a1b1', 'a1c1', 'a1d1', 'a3a4'] only mine []
- D16|https://lichess.org/XS5PWImn|ply65: 51_root_disagreements
- D16|https://lichess.org/XS5PWImn|ply65: not_judged_duel_by_both: oracle DUEL mine UNSUPPORTED

Descriptive only.  This shows that two implementations of the same predicate agree on these positions; it does not review oracle.py.  The independent solver has no castling and refuses positions with castling rights.
