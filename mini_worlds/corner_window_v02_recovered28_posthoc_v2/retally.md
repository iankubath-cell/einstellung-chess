# POST-HOC re-tally of a corner_window_v02 run (exploratory; not part of the pre-registration)

Input: per_placement.csv  sha256 62c6425b56a1866fdeb22a279b547123588662668875e8a940ed55252929ea86  (matches SHA256SUMS.txt)

Rows: 408; (id, core) groups: 16; distinct cores: 14

## 1. Mirror consistency

Ordered pairs checked: 408; disagreements: 0; placements with no mirror partner: 0


## 2. Distinct cores (up to shift/mirror); groups with more than one position

rec-18, rec-25, rec-27

## 3A. Re-tally: original orientation, identity excluded, solver-tested, pooled placements

| class | DUEL | tested | rate |
|---|---|---|---|
| corner | 5 | 22 | 23% |
| edge | 8 | 47 | 17% |
| interior | 2 | 21 | 10% |

## 3B. Same, without core rec-03

| class | DUEL | tested | rate |
|---|---|---|---|
| corner | 2 | 19 | 11% |
| edge | 4 | 43 | 9% |
| interior | 1 | 20 | 5% |

## 3C. One vote per distinct core (DUEL if any tested non-trivial placement in that class survived)

| class | DUEL | tested | rate |
|---|---|---|---|
| corner | 3 | 12 | 25% |
| edge | 3 | 13 | 23% |
| interior | 2 | 5 | 40% |

## 3D. Pawnless cores only (3 distinct cores)

Pooled placements (original orientation, identity excluded, tested):

| class | DUEL | tested | rate |
|---|---|---|---|
| corner | 4 | 11 | 36% |
| edge | 7 | 26 | 27% |
| interior | 2 | 18 | 11% |

One vote per distinct core:

| class | DUEL | tested | rate |
|---|---|---|---|
| corner | 2 | 3 | 67% |
| edge | 2 | 3 | 67% |
| interior | 2 | 3 | 67% |

Cores tested in BOTH corner and interior: 3; survive in corner only: 1; interior only: 1; both: 1; neither: 0

## 3E. Pawn-bearing cores only (11 distinct cores)

Pooled placements (original orientation, identity excluded, tested):

| class | DUEL | tested | rate |
|---|---|---|---|
| corner | 1 | 11 | 9% |
| edge | 1 | 21 | 5% |
| interior | 0 | 3 | 0% |

One vote per distinct core:

| class | DUEL | tested | rate |
|---|---|---|---|
| corner | 1 | 9 | 11% |
| edge | 1 | 10 | 10% |
| interior | 0 | 2 | 0% |

Cores tested in BOTH corner and interior: 0; survive in corner only: 0; interior only: 0; both: 0; neither: 0

## Power of the test

Not tested: {'INVALID': 34, 'PAWN_STEP_CHANGED': 162}; UNKNOWN: 0.
Cores with pawns: 13 of 16 positions.
Distinct cores with at least one tested non-trivial placement: 14

## 4. Non-trivial surviving placements

15 placements, from 5 positions.
- rec-01 [corner] dr 0 df -1 original keys still work: True
- rec-03 [corner] dr 0 df -2 original keys still work: True
- rec-03 [edge] dr 0 df -1 original keys still work: True
- rec-03 [edge] dr 1 df -2 original keys still work: True
- rec-03 [interior] dr 1 df -1 original keys still work: True
- rec-03 [edge] dr 1 df 0 original keys still work: True
- rec-03 [corner] dr 2 df -2 original keys still work: True
- rec-03 [edge] dr 2 df -1 original keys still work: True
- rec-03 [corner] dr 2 df 0 original keys still work: True
- rec-13 [corner] dr -4 df 0 original keys still work: False
- rec-13 [edge] dr -3 df 0 original keys still work: False
- rec-13 [edge] dr -2 df 0 original keys still work: False
- rec-13 [edge] dr -1 df 0 original keys still work: False
- rec-14 [interior] dr 1 df 1 original keys still work: True
- rec-20 [edge] dr 0 df 1 original keys still work: True

Placements of one core are not independent; no significance test is applied.
