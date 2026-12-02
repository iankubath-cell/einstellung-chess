# embed_census v1.0: 4x4 k=2 (exact) -> 8x8

Small-board stage A: legal 386176, duels 6008.
Embedded trials: 150200 (6008 duels x 25 offsets).  Stage C cross-checked 15020, disagreements 0.

Gate passed.

## Category counts over all embedded trials

| category | trials |
|---|---|
| DUEL | 14616 |
| mate_in_1 | 704 |
| loud_mate_in_2 | 1048 |
| no_quiet_mate_in_2 | 120200 |
| no_checking_mate_in_3 | 13632 |
| no_legal_move | 0 |
| INVALID | 0 |
| UNKNOWN | 0 |

## Survival by offset class (corner = 2 original walls kept, edge = 1, interior = 0)

| class | trials | still duel | rate |
|---|---|---|---|
| corner | 24032 | 7432 | 30.9% |
| edge | 72096 | 6720 | 9.3% |
| interior | 54072 | 464 | 0.9% |

## Offset grid: number of duels surviving at each offset (rows dr, columns df)

  1858    586    508    586   1858
   586     54     50     54    586
   508     50     48     50    508
   586     54     50     54    586
  1858    586    508    586   1858

Descriptive only.  Trials of one duel are not independent.  Positions are pawnless.
