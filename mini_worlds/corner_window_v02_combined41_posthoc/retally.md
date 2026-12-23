# POST-HOC re-tally of a corner_window_v02 run (exploratory; not part of the pre-registration)

Input: per_placement.csv  sha256 1e78ef915fe7f7ca1cf57aaa9748054c5a6da2c396026bdce8d543fd13dd9ec3  (matches SHA256SUMS.txt)

Rows: 632; (id, core) groups: 28; distinct cores: 26

## 1. Mirror consistency

Ordered pairs checked: 632; disagreements: 0; placements with no mirror partner: 0


## 2. Distinct cores (up to shift/mirror); groups with more than one position

rec-18, rec-25, rec-27

## 3A. Re-tally: original orientation, identity excluded, solver-tested, pooled placements

| class | DUEL | tested | rate |
|---|---|---|---|
| corner | 14 | 62 | 23% |
| edge | 21 | 91 | 23% |
| interior | 5 | 37 | 14% |

## 3B. Same, without core rec-03

| class | DUEL | tested | rate |
|---|---|---|---|
| corner | 11 | 59 | 19% |
| edge | 17 | 87 | 20% |
| interior | 4 | 36 | 11% |

## 3C. One vote per distinct core (DUEL if any tested non-trivial placement in that class survived)

| class | DUEL | tested | rate |
|---|---|---|---|
| corner | 8 | 21 | 38% |
| edge | 9 | 19 | 47% |
| interior | 4 | 9 | 44% |

## Power of the test

Not tested: {'INVALID': 34, 'PAWN_STEP_CHANGED': 162}; UNKNOWN: 0.
Cores with pawns: 13 of 25 positions.
Distinct cores with at least one tested non-trivial placement: 23

## 4. Non-trivial surviving placements

40 placements, from 14 positions.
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
- b13-01 [edge] dr 0 df 1 original keys still work: True
- b13-01 [corner] dr 0 df -1 original keys still work: True
- b13-01 [edge] dr 0 df 1 original keys still work: True
- b13-01 [corner] dr 0 df -2 original keys still work: True
- b13-01 [edge] dr 0 df -1 original keys still work: True
- b13-01 [edge] dr 0 df 1 original keys still work: True
- b13-01 [corner] dr 0 df 2 original keys still work: True
- b13-03 [edge] dr 0 df 1 original keys still work: False
- b13-05 [edge] dr 1 df 0 original keys still work: False
- b13-06 [corner] dr 0 df -1 original keys still work: True
- b13-06 [corner] dr 1 df -1 original keys still work: True
- b13-06 [corner] dr 1 df 0 original keys still work: True
- b13-08 [corner] dr 0 df 1 original keys still work: True
- b13-10 [edge] dr 1 df 0 original keys still work: True
- b13-10 [edge] dr 2 df 0 original keys still work: True
- b13-10 [corner] dr 3 df 0 original keys still work: True
- b13-11 [interior] dr 0 df 1 original keys still work: True
- b13-11 [edge] dr 0 df 2 original keys still work: True
- b13-11 [interior] dr 0 df 1 original keys still work: True
- b13-11 [edge] dr 0 df 2 original keys still work: True
- b13-12 [edge] dr 0 df 1 original keys still work: True
- b13-12 [edge] dr 1 df 0 original keys still work: False
- b13-12 [interior] dr 1 df 1 original keys still work: True
- b13-12 [edge] dr 1 df 2 original keys still work: True
- b13-13 [corner] dr -1 df 0 original keys still work: True

Placements of one core are not independent; no significance test is applied.
