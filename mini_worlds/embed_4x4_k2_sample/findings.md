# embed_census v1.0: 4x4 k=2 (sample) -> 8x8

Small-board stage A: legal 27691, duels 431 (sample of 100000 raw positions, seed 1).
Embedded trials: 10775 (431 duels x 25 offsets).  Stage C cross-checked 1078, disagreements 0.

Gate passed.

## Category counts over all embedded trials

| category | trials |
|---|---|
| DUEL | 1046 |
| mate_in_1 | 54 |
| loud_mate_in_2 | 73 |
| no_quiet_mate_in_2 | 8483 |
| no_checking_mate_in_3 | 1119 |
| no_legal_move | 0 |
| INVALID | 0 |
| UNKNOWN | 0 |

## Survival by offset class (corner = 2 original walls kept, edge = 1, interior = 0)

| class | trials | still duel | rate |
|---|---|---|---|
| corner | 1724 | 534 | 31.0% |
| edge | 5172 | 491 | 9.5% |
| interior | 3879 | 21 | 0.5% |

## Offset grid: number of duels surviving at each offset (rows dr, columns df)

   149     45     33     36    112
    46      2      2      2     31
    42      2      2      2     28
    48      3      3      3     37
   133     52     44     49    140

Descriptive only.  Trials of one duel are not independent.  Positions are pawnless.
