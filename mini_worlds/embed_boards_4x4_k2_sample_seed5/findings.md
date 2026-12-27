# embed_boards v1.0: 4x4 k=2 (sample) onto boards 6, 7, 8, 9, 10, 12

Small-board stage A: legal 55398, duels 873 (sample of 200000 raw positions, seed 5).
Pure-Python solver versus project oracle on the 8x8 trials: 2183 cross-checked, disagreements 0.

Tier: boards other than 8x8 are judged by the pure-Python solver alone; it is validated against the project oracle on 8x8 in this run.

Gate passed.

## Survivors by board size and offset class (corner = 2 walls kept, edge = 1, interior = 0)

| board | class | offsets | trials | still duel | rate | per offset |
|---|---|---|---|---|---|---|
| 6x6 | corner | 4 | 3492 | 1129 | 32.3% | 282.2 |
| 6x6 | edge | 4 | 3492 | 439 | 12.6% | 109.8 |
| 6x6 | interior | 1 | 873 | 14 | 1.6% | 14.0 |
| 7x7 | corner | 4 | 3492 | 1091 | 31.2% | 272.8 |
| 7x7 | edge | 8 | 6984 | 762 | 10.9% | 95.2 |
| 7x7 | interior | 4 | 3492 | 51 | 1.5% | 12.8 |
| 8x8 | corner | 4 | 3492 | 1092 | 31.3% | 273.0 |
| 8x8 | edge | 12 | 10476 | 1056 | 10.1% | 88.0 |
| 8x8 | interior | 9 | 7857 | 112 | 1.4% | 12.4 |
| 9x9 | corner | 4 | 3492 | 1090 | 31.2% | 272.5 |
| 9x9 | edge | 16 | 13968 | 1353 | 9.7% | 84.6 |
| 9x9 | interior | 16 | 13968 | 197 | 1.4% | 12.3 |
| 10x10 | corner | 4 | 3492 | 1090 | 31.2% | 272.5 |
| 10x10 | edge | 20 | 17460 | 1648 | 9.4% | 82.4 |
| 10x10 | interior | 25 | 21825 | 306 | 1.4% | 12.2 |
| 12x12 | corner | 4 | 3492 | 1090 | 31.2% | 272.5 |
| 12x12 | edge | 28 | 24444 | 2242 | 9.2% | 80.1 |
| 12x12 | interior | 49 | 42777 | 596 | 1.4% | 12.2 |

Descriptive only.  Trials of one duel are not independent.  Positions are pawnless.
