# embed_census v1.0: 4x4 k=1 (exact) -> 8x8

Small-board stage A: legal 11184, duels 116.
Embedded trials: 2900 (116 duels x 25 offsets).  Stage C cross-checked 290, disagreements 0.

Gate passed.

## Category counts over all embedded trials

| category | trials |
|---|---|
| DUEL | 140 |
| mate_in_1 | 40 |
| loud_mate_in_2 | 8 |
| no_quiet_mate_in_2 | 2520 |
| no_checking_mate_in_3 | 192 |
| no_legal_move | 0 |
| INVALID | 0 |
| UNKNOWN | 0 |

## Survival by offset class (corner = 2 original walls kept, edge = 1, interior = 0)

| class | trials | still duel | rate |
|---|---|---|---|
| corner | 464 | 100 | 21.6% |
| edge | 1392 | 40 | 2.9% |
| interior | 1044 | 0 | 0.0% |

## Offset grid: number of duels surviving at each offset (rows dr, columns df)

    25      3      4      3     25
     3      0      0      0      3
     4      0      0      0      4
     3      0      0      0      3
    25      3      4      3     25

Descriptive only.  Trials of one duel are not independent.  Positions are pawnless.
