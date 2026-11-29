# embed_census v1.0: 5x5 k=1 (exact) -> 8x8

Small-board stage A: legal 58656, duels 232.
Embedded trials: 3712 (232 duels x 16 offsets).  Stage C cross-checked 372, disagreements 0.

Gate passed.

## Category counts over all embedded trials

| category | trials |
|---|---|
| DUEL | 280 |
| mate_in_1 | 0 |
| loud_mate_in_2 | 40 |
| no_quiet_mate_in_2 | 3016 |
| no_checking_mate_in_3 | 376 |
| no_legal_move | 0 |
| INVALID | 0 |
| UNKNOWN | 0 |

## Survival by offset class (corner = 2 original walls kept, edge = 1, interior = 0)

| class | trials | still duel | rate |
|---|---|---|---|
| corner | 928 | 224 | 24.1% |
| edge | 1856 | 56 | 3.0% |
| interior | 928 | 0 | 0.0% |

## Offset grid: number of duels surviving at each offset (rows dr, columns df)

    56      7      7     56
     7      0      0      7
     7      0      0      7
    56      7      7     56

Descriptive only.  Trials of one duel are not independent.  Positions are pawnless.
