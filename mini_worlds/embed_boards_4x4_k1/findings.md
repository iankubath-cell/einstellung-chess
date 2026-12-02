# embed_boards v1.0: 4x4 k=1 (exact) onto boards 5, 6, 7, 8, 9, 10, 12

Small-board stage A: legal 11184, duels 116.
Pure-Python solver versus project oracle on the 8x8 trials: 290 cross-checked, disagreements 0.

Tier: boards other than 8x8 are judged by the pure-Python solver alone; it is validated against the project oracle on 8x8 in this run.

Gate passed.

## Survivors by board size and offset class (corner = 2 walls kept, edge = 1, interior = 0)

| board | class | offsets | trials | still duel | rate | per offset |
|---|---|---|---|---|---|---|
| 5x5 | corner | 4 | 464 | 100 | 21.6% | 25.0 |
| 6x6 | corner | 4 | 464 | 108 | 23.3% | 27.0 |
| 6x6 | edge | 4 | 464 | 8 | 1.7% | 2.0 |
| 6x6 | interior | 1 | 116 | 0 | 0.0% | 0.0 |
| 7x7 | corner | 4 | 464 | 100 | 21.6% | 25.0 |
| 7x7 | edge | 8 | 928 | 24 | 2.6% | 3.0 |
| 7x7 | interior | 4 | 464 | 0 | 0.0% | 0.0 |
| 8x8 | corner | 4 | 464 | 100 | 21.6% | 25.0 |
| 8x8 | edge | 12 | 1392 | 40 | 2.9% | 3.3 |
| 8x8 | interior | 9 | 1044 | 0 | 0.0% | 0.0 |
| 9x9 | corner | 4 | 464 | 100 | 21.6% | 25.0 |
| 9x9 | edge | 16 | 1856 | 56 | 3.0% | 3.5 |
| 9x9 | interior | 16 | 1856 | 0 | 0.0% | 0.0 |
| 10x10 | corner | 4 | 464 | 100 | 21.6% | 25.0 |
| 10x10 | edge | 20 | 2320 | 72 | 3.1% | 3.6 |
| 10x10 | interior | 25 | 2900 | 0 | 0.0% | 0.0 |
| 12x12 | corner | 4 | 464 | 100 | 21.6% | 25.0 |
| 12x12 | edge | 28 | 3248 | 104 | 3.2% | 3.7 |
| 12x12 | interior | 49 | 5684 | 0 | 0.0% | 0.0 |

Descriptive only.  Trials of one duel are not independent.  Positions are pawnless.
