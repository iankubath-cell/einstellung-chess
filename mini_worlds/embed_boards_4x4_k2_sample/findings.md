# embed_boards v1.0: 4x4 k=2 (sample) onto boards 6, 7, 8, 9, 10, 12

Small-board stage A: legal 54949, duels 847 (sample of 200000 raw positions, seed 3).
Pure-Python solver versus project oracle on the 8x8 trials: 2118 cross-checked, disagreements 0.

Tier: boards other than 8x8 are judged by the pure-Python solver alone; it is validated against the project oracle on 8x8 in this run.

Gate passed.

## Survivors by board size and offset class (corner = 2 walls kept, edge = 1, interior = 0)

| board | class | offsets | trials | still duel | rate | per offset |
|---|---|---|---|---|---|---|
| 6x6 | corner | 4 | 3388 | 1082 | 31.9% | 270.5 |
| 6x6 | edge | 4 | 3388 | 403 | 11.9% | 100.8 |
| 6x6 | interior | 1 | 847 | 10 | 1.2% | 10.0 |
| 7x7 | corner | 4 | 3388 | 1048 | 30.9% | 262.0 |
| 7x7 | edge | 8 | 6776 | 704 | 10.4% | 88.0 |
| 7x7 | interior | 4 | 3388 | 38 | 1.1% | 9.5 |
| 8x8 | corner | 4 | 3388 | 1051 | 31.0% | 262.8 |
| 8x8 | edge | 12 | 10164 | 976 | 9.6% | 81.3 |
| 8x8 | interior | 9 | 7623 | 84 | 1.1% | 9.3 |
| 9x9 | corner | 4 | 3388 | 1048 | 30.9% | 262.0 |
| 9x9 | edge | 16 | 13552 | 1251 | 9.2% | 78.2 |
| 9x9 | interior | 16 | 13552 | 148 | 1.1% | 9.2 |
| 10x10 | corner | 4 | 3388 | 1048 | 30.9% | 262.0 |
| 10x10 | edge | 20 | 16940 | 1523 | 9.0% | 76.2 |
| 10x10 | interior | 25 | 21175 | 230 | 1.1% | 9.2 |
| 12x12 | corner | 4 | 3388 | 1048 | 30.9% | 262.0 |
| 12x12 | edge | 28 | 23716 | 2073 | 8.7% | 74.0 |
| 12x12 | interior | 49 | 41503 | 448 | 1.1% | 9.1 |

Descriptive only.  Trials of one duel are not independent.  Positions are pawnless.
