# corner_window_v02 (translation test) findings

Input: duels_ondisk5.json  positions: 3  placements classified: 18

Gate passed: every full-board identity and every core identity placement is DUEL.

## Pooled counts by class (descriptive; placements of one core are not independent)

| class | DUEL | NOT_DUEL | UNKNOWN | INVALID | PAWN_STEP_CHANGED |
|---|---|---|---|---|---|
| corner | 4 | 0 | 0 | 12 | 8 |
| edge | 4 | 4 | 0 | 6 | 10 |
| interior | 0 | 6 | 0 | 0 | 4 |

## Per position

| id | core w | cores | pawns in core | verdict |
|---|---|---|---|---|
| lp-0 | 7 | 1 | True | TRANSLATION_INVARIANT |
| lp-1 | 5 | 1 | True | TRANSLATION_SENSITIVE |
| lp-2 | 6 | 1 | True | TRANSLATION_SENSITIVE |

## Placements that are NOT_DUEL (recorded as findings about position geometry)

- lp-1 [interior] no_quiet_mate_in_2  8/8/2K2p2/4PQ2/1k6/4Pp2/5N2/8 w - - 0 1
- lp-1 [interior] no_quiet_mate_in_2  8/8/3K2p1/5PQ1/2k5/5Pp1/6N1/8 w - - 0 1
- lp-1 [edge] no_quiet_mate_in_2  8/8/4K2p/6PQ/3k4/6Pp/7N/8 w - - 0 1
- lp-1 [edge] no_quiet_mate_in_2  8/8/p2K4/QP6/4k3/pP6/N7/8 w - - 0 1
- lp-1 [interior] no_quiet_mate_in_2  8/8/1p2K3/1QP5/5k2/1pP5/1N6/8 w - - 0 1
- lp-1 [interior] no_quiet_mate_in_2  8/8/2p2K2/2QP4/6k1/2pP4/2N5/8 w - - 0 1
- lp-2 [interior] no_quiet_mate_in_2  8/1K6/4R3/1k4p1/4PpP1/3NP1p1/3Pp1P1/8 w - - 0 1
- lp-2 [edge] no_quiet_mate_in_2  8/2K5/5R2/2k4p/5PpP/4NP1p/4Pp1P/8 w - - 0 1
- lp-2 [edge] no_quiet_mate_in_2  8/5K2/2R5/p4k2/PpP5/p1PN4/P1pP4/8 w - - 0 1
- lp-2 [interior] no_quiet_mate_in_2  8/6K1/3R4/1p4k1/1PpP4/1p1PN3/1P1pP3/8 w - - 0 1

Positions with FULL_BOARD_ONLY have no smaller core and no translation test.
