# embed_boards v1.0: 4x4 k=2 (sample) onto boards 6, 7, 8, 9, 10, 12

Small-board stage A: legal 55470, duels 870 (sample of 200000 raw positions, seed 4).
Pure-Python solver versus project oracle on the 8x8 trials: 2175 cross-checked, disagreements 0.

Tier: boards other than 8x8 are judged by the pure-Python solver alone; it is validated against the project oracle on 8x8 in this run.

Gate passed.

## Survivors by board size and offset class (corner = 2 walls kept, edge = 1, interior = 0)

| board | class | offsets | trials | still duel | rate | per offset |
|---|---|---|---|---|---|---|
| 6x6 | corner | 4 | 3480 | 1090 | 31.3% | 272.5 |
| 6x6 | edge | 4 | 3480 | 370 | 10.6% | 92.5 |
| 6x6 | interior | 1 | 870 | 9 | 1.0% | 9.0 |
| 7x7 | corner | 4 | 3480 | 1059 | 30.4% | 264.8 |
| 7x7 | edge | 8 | 6960 | 643 | 9.2% | 80.4 |
| 7x7 | interior | 4 | 3480 | 29 | 0.8% | 7.2 |
| 8x8 | corner | 4 | 3480 | 1059 | 30.4% | 264.8 |
| 8x8 | edge | 12 | 10440 | 900 | 8.6% | 75.0 |
| 8x8 | interior | 9 | 7830 | 61 | 0.8% | 6.8 |
| 9x9 | corner | 4 | 3480 | 1058 | 30.4% | 264.5 |
| 9x9 | edge | 16 | 13920 | 1158 | 8.3% | 72.4 |
| 9x9 | interior | 16 | 13920 | 105 | 0.8% | 6.6 |
| 10x10 | corner | 4 | 3480 | 1058 | 30.4% | 264.5 |
| 10x10 | edge | 20 | 17400 | 1415 | 8.1% | 70.8 |
| 10x10 | interior | 25 | 21750 | 161 | 0.7% | 6.4 |
| 12x12 | corner | 4 | 3480 | 1058 | 30.4% | 264.5 |
| 12x12 | edge | 28 | 24360 | 1931 | 7.9% | 69.0 |
| 12x12 | interior | 49 | 42630 | 309 | 0.7% | 6.3 |

Descriptive only.  Trials of one duel are not independent.  Positions are pawnless.
