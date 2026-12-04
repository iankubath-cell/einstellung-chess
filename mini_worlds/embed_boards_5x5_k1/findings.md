# embed_boards v1.0: 5x5 k=1 (exact) onto boards 6, 7, 8, 9, 10, 12

Small-board stage A: legal 58656, duels 232.
Pure-Python solver versus project oracle on the 8x8 trials: 372 cross-checked, disagreements 0.

Tier: boards other than 8x8 are judged by the pure-Python solver alone; it is validated against the project oracle on 8x8 in this run.

Gate passed.

## Survivors by board size and offset class (corner = 2 walls kept, edge = 1, interior = 0)

| board | class | offsets | trials | still duel | rate | per offset |
|---|---|---|---|---|---|---|
| 6x6 | corner | 4 | 928 | 232 | 25.0% | 58.0 |
| 7x7 | corner | 4 | 928 | 224 | 24.1% | 56.0 |
| 7x7 | edge | 4 | 928 | 24 | 2.6% | 6.0 |
| 7x7 | interior | 1 | 232 | 0 | 0.0% | 0.0 |
| 8x8 | corner | 4 | 928 | 224 | 24.1% | 56.0 |
| 8x8 | edge | 8 | 1856 | 56 | 3.0% | 7.0 |
| 8x8 | interior | 4 | 928 | 0 | 0.0% | 0.0 |
| 9x9 | corner | 4 | 928 | 224 | 24.1% | 56.0 |
| 9x9 | edge | 12 | 2784 | 88 | 3.2% | 7.3 |
| 9x9 | interior | 9 | 2088 | 0 | 0.0% | 0.0 |
| 10x10 | corner | 4 | 928 | 224 | 24.1% | 56.0 |
| 10x10 | edge | 16 | 3712 | 120 | 3.2% | 7.5 |
| 10x10 | interior | 16 | 3712 | 0 | 0.0% | 0.0 |
| 12x12 | corner | 4 | 928 | 224 | 24.1% | 56.0 |
| 12x12 | edge | 24 | 5568 | 184 | 3.3% | 7.7 |
| 12x12 | interior | 36 | 8352 | 0 | 0.0% | 0.0 |

Descriptive only.  Trials of one duel are not independent.  Positions are pawnless.
