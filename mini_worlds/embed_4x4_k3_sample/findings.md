# embed_census v1.0: 4x4 k=3 (sample) -> 8x8

Small-board stage A: legal 37998, duels 366 (sample of 200000 raw positions, seed 2).
Embedded trials: 9150 (366 duels x 25 offsets).  Stage C cross-checked 915, disagreements 0.

Gate passed.

## Category counts over all embedded trials

| category | trials |
|---|---|
| DUEL | 1150 |
| mate_in_1 | 104 |
| loud_mate_in_2 | 209 |
| no_quiet_mate_in_2 | 6931 |
| no_checking_mate_in_3 | 756 |
| no_legal_move | 0 |
| INVALID | 0 |
| UNKNOWN | 0 |

## Survival by offset class (corner = 2 original walls kept, edge = 1, interior = 0)

| class | trials | still duel | rate |
|---|---|---|---|
| corner | 1464 | 481 | 32.9% |
| edge | 4392 | 536 | 12.2% |
| interior | 3294 | 133 | 4.0% |

## Offset grid: number of duels surviving at each offset (rows dr, columns df)

   126     40     38     41    132
    49     15     13     16     52
    42     14     13     15     51
    46     17     14     16     54
   108     40     39     44    115

Descriptive only.  Trials of one duel are not independent.  Positions are pawnless.
