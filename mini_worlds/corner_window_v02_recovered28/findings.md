# corner_window_v02 (translation test) findings

Input: duels_recovered28.json  positions: 28  placements classified: 212

Gate passed: every full-board identity and every core identity placement is DUEL.

## Pooled counts by class (descriptive; placements of one core are not independent)

| class | DUEL | NOT_DUEL | UNKNOWN | INVALID | PAWN_STEP_CHANGED |
|---|---|---|---|---|---|
| corner | 34 | 34 | 0 | 20 | 40 |
| edge | 24 | 78 | 0 | 14 | 80 |
| interior | 4 | 38 | 0 | 0 | 42 |

## Per position

| id | core w | cores | pawns in core | verdict |
|---|---|---|---|---|
| rec-01 | 7 | 1 | True | TRANSLATION_INVARIANT |
| rec-02 | None | 0 | False | FULL_BOARD_ONLY |
| rec-03 | 6 | 1 | False | TRANSLATION_INVARIANT |
| rec-04 | None | 0 | False | FULL_BOARD_ONLY |
| rec-05 | None | 0 | False | FULL_BOARD_ONLY |
| rec-06 | None | 0 | False | FULL_BOARD_ONLY |
| rec-07 | None | 0 | False | FULL_BOARD_ONLY |
| rec-08 | None | 0 | False | FULL_BOARD_ONLY |
| rec-09 | None | 0 | False | FULL_BOARD_ONLY |
| rec-10 | None | 0 | False | FULL_BOARD_ONLY |
| rec-11 | None | 0 | False | FULL_BOARD_ONLY |
| rec-12 | None | 0 | False | FULL_BOARD_ONLY |
| rec-13 | 5 | 1 | False | TRANSLATION_SENSITIVE |
| rec-14 | 4 | 1 | False | TRANSLATION_SENSITIVE |
| rec-15 | None | 0 | False | FULL_BOARD_ONLY |
| rec-16 | 5 | 1 | True | TRANSLATION_SENSITIVE |
| rec-17 | 6 | 1 | True | TRANSLATION_SENSITIVE |
| rec-18 | 6 | 1 | True | TRANSLATION_SENSITIVE |
| rec-19 | 6 | 1 | True | TRANSLATION_SENSITIVE |
| rec-20 | 6 | 1 | True | TRANSLATION_SENSITIVE |
| rec-21 | 6 | 1 | True | TRANSLATION_SENSITIVE |
| rec-22 | 6 | 1 | True | TRANSLATION_SENSITIVE |
| rec-23 | 6 | 1 | True | TRANSLATION_SENSITIVE |
| rec-24 | 6 | 1 | True | TRANSLATION_SENSITIVE |
| rec-25 | 6 | 1 | True | TRANSLATION_SENSITIVE |
| rec-26 | 6 | 1 | True | TRANSLATION_SENSITIVE |
| rec-27 | 6 | 1 | True | TRANSLATION_SENSITIVE |
| rec-28 | None | 0 | False | FULL_BOARD_ONLY |

## Placements that are NOT_DUEL (recorded as findings about position geometry)

- rec-13 [corner] no_quiet_mate_in_2  8/8/8/8/8/4k3/1KR5/Q7 w - - 0 1
- rec-13 [edge] no_quiet_mate_in_2  8/8/8/8/8/5k2/2KR4/1Q6 w - - 0 1
- rec-13 [edge] no_quiet_mate_in_2  8/8/8/8/8/6k1/3KR3/2Q5 w - - 0 1
- rec-13 [edge] no_quiet_mate_in_2  8/8/8/8/4k3/1KR5/Q7/8 w - - 0 1
- rec-13 [interior] no_quiet_mate_in_2  8/8/8/8/5k2/2KR4/1Q6/8 w - - 0 1
- rec-13 [interior] no_quiet_mate_in_2  8/8/8/8/6k1/3KR3/2Q5/8 w - - 0 1
- rec-13 [edge] no_quiet_mate_in_2  8/8/8/4k3/1KR5/Q7/8/8 w - - 0 1
- rec-13 [interior] no_quiet_mate_in_2  8/8/8/5k2/2KR4/1Q6/8/8 w - - 0 1
- rec-13 [interior] no_quiet_mate_in_2  8/8/8/6k1/3KR3/2Q5/8/8 w - - 0 1
- rec-13 [edge] no_quiet_mate_in_2  8/8/4k3/1KR5/Q7/8/8/8 w - - 0 1
- rec-13 [interior] no_quiet_mate_in_2  8/8/5k2/2KR4/1Q6/8/8/8 w - - 0 1
- rec-13 [interior] no_quiet_mate_in_2  8/8/6k1/3KR3/2Q5/8/8/8 w - - 0 1
- rec-13 [edge] no_quiet_mate_in_2  8/4k3/1KR5/Q7/8/8/8/8 w - - 0 1
- rec-13 [interior] no_quiet_mate_in_2  8/5k2/2KR4/1Q6/8/8/8/8 w - - 0 1
- rec-13 [interior] no_quiet_mate_in_2  8/6k1/3KR3/2Q5/8/8/8/8 w - - 0 1
- rec-13 [corner] mate_in_1  4k3/1KR5/Q7/8/8/8/8/8 w - - 0 1
- rec-13 [edge] mate_in_1  5k2/2KR4/1Q6/8/8/8/8/8 w - - 0 1
- rec-13 [edge] mate_in_1  6k1/3KR3/2Q5/8/8/8/8/8 w - - 0 1
- rec-13 [corner] mate_in_1  7k/4KR2/3Q4/8/8/8/8/8 w - - 0 1
- rec-13 [edge] no_quiet_mate_in_2  8/8/8/8/8/1k6/3RK3/5Q2 w - - 0 1
- rec-13 [edge] no_quiet_mate_in_2  8/8/8/8/8/2k5/4RK2/6Q1 w - - 0 1
- rec-13 [corner] no_quiet_mate_in_2  8/8/8/8/8/3k4/5RK1/7Q w - - 0 1
- rec-13 [interior] no_quiet_mate_in_2  8/8/8/8/1k6/3RK3/5Q2/8 w - - 0 1
- rec-13 [interior] no_quiet_mate_in_2  8/8/8/8/2k5/4RK2/6Q1/8 w - - 0 1
- rec-13 [edge] no_quiet_mate_in_2  8/8/8/8/3k4/5RK1/7Q/8 w - - 0 1
- rec-13 [interior] no_quiet_mate_in_2  8/8/8/1k6/3RK3/5Q2/8/8 w - - 0 1
- rec-13 [interior] no_quiet_mate_in_2  8/8/8/2k5/4RK2/6Q1/8/8 w - - 0 1
- rec-13 [edge] no_quiet_mate_in_2  8/8/8/3k4/5RK1/7Q/8/8 w - - 0 1
- rec-13 [interior] no_quiet_mate_in_2  8/8/1k6/3RK3/5Q2/8/8/8 w - - 0 1
- rec-13 [interior] no_quiet_mate_in_2  8/8/2k5/4RK2/6Q1/8/8/8 w - - 0 1
- rec-13 [edge] no_quiet_mate_in_2  8/8/3k4/5RK1/7Q/8/8/8 w - - 0 1
- rec-13 [interior] no_quiet_mate_in_2  8/1k6/3RK3/5Q2/8/8/8/8 w - - 0 1
- rec-13 [interior] no_quiet_mate_in_2  8/2k5/4RK2/6Q1/8/8/8/8 w - - 0 1
- rec-13 [edge] no_quiet_mate_in_2  8/3k4/5RK1/7Q/8/8/8/8 w - - 0 1
- rec-13 [corner] mate_in_1  k7/2RK4/4Q3/8/8/8/8/8 w - - 0 1
- rec-13 [edge] mate_in_1  1k6/3RK3/5Q2/8/8/8/8/8 w - - 0 1
- rec-13 [edge] mate_in_1  2k5/4RK2/6Q1/8/8/8/8/8 w - - 0 1
- rec-13 [corner] mate_in_1  3k4/5RK1/7Q/8/8/8/8/8 w - - 0 1
- rec-14 [corner] no_checking_mate_in_3  8/8/8/8/R7/bK6/1b1k4/1Q6 w - - 0 1
- rec-14 [edge] no_checking_mate_in_3  8/8/8/8/1R6/1bK5/2b1k3/2Q5 w - - 0 1
- rec-14 [edge] loud_mate_in_2  8/8/8/8/3R4/3bK3/4b1k1/4Q3 w - - 0 1
- rec-14 [corner] mate_in_1  8/8/8/8/4R3/4bK2/5b1k/5Q2 w - - 0 1
- rec-14 [edge] no_checking_mate_in_3  8/8/8/R7/bK6/1b1k4/1Q6/8 w - - 0 1
- rec-14 [interior] no_checking_mate_in_3  8/8/8/1R6/1bK5/2b1k3/2Q5/8 w - - 0 1
- rec-14 [interior] no_checking_mate_in_3  8/8/8/2R5/2bK4/3b1k2/3Q4/8 w - - 0 1
- rec-14 [edge] mate_in_1  8/8/8/4R3/4bK2/5b1k/5Q2/8 w - - 0 1
- rec-14 [edge] no_checking_mate_in_3  8/8/R7/bK6/1b1k4/1Q6/8/8 w - - 0 1
- rec-14 [interior] no_checking_mate_in_3  8/8/1R6/1bK5/2b1k3/2Q5/8/8 w - - 0 1
- rec-14 [interior] no_checking_mate_in_3  8/8/2R5/2bK4/3b1k2/3Q4/8/8 w - - 0 1
- rec-14 [interior] no_checking_mate_in_3  8/8/3R4/3bK3/4b1k1/4Q3/8/8 w - - 0 1
- rec-14 [edge] mate_in_1  8/8/4R3/4bK2/5b1k/5Q2/8/8 w - - 0 1
- rec-14 [edge] no_checking_mate_in_3  8/R7/bK6/1b1k4/1Q6/8/8/8 w - - 0 1
- rec-14 [interior] no_checking_mate_in_3  8/1R6/1bK5/2b1k3/2Q5/8/8/8 w - - 0 1
- rec-14 [interior] no_checking_mate_in_3  8/2R5/2bK4/3b1k2/3Q4/8/8/8 w - - 0 1
- rec-14 [interior] no_checking_mate_in_3  8/3R4/3bK3/4b1k1/4Q3/8/8/8 w - - 0 1
- rec-14 [edge] mate_in_1  8/4R3/4bK2/5b1k/5Q2/8/8/8 w - - 0 1
- rec-14 [corner] no_checking_mate_in_3  R7/bK6/1b1k4/1Q6/8/8/8/8 w - - 0 1
- rec-14 [edge] no_checking_mate_in_3  1R6/1bK5/2b1k3/2Q5/8/8/8/8 w - - 0 1
- rec-14 [edge] no_checking_mate_in_3  2R5/2bK4/3b1k2/3Q4/8/8/8/8 w - - 0 1
- rec-14 [edge] no_checking_mate_in_3  3R4/3bK3/4b1k1/4Q3/8/8/8/8 w - - 0 1
- rec-14 [corner] mate_in_1  4R3/4bK2/5b1k/5Q2/8/8/8/8 w - - 0 1
- rec-14 [corner] mate_in_1  8/8/8/8/3R4/2Kb4/k1b5/2Q5 w - - 0 1
- rec-14 [edge] loud_mate_in_2  8/8/8/8/4R3/3Kb3/1k1b4/3Q4 w - - 0 1
- rec-14 [edge] no_checking_mate_in_3  8/8/8/8/6R1/5Kb1/3k1b2/5Q2 w - - 0 1
- rec-14 [corner] no_checking_mate_in_3  8/8/8/8/7R/6Kb/4k1b1/6Q1 w - - 0 1
- rec-14 [edge] mate_in_1  8/8/8/3R4/2Kb4/k1b5/2Q5/8 w - - 0 1
- rec-14 [interior] no_checking_mate_in_3  8/8/8/5R2/4Kb2/2k1b3/4Q3/8 w - - 0 1
- rec-14 [interior] no_checking_mate_in_3  8/8/8/6R1/5Kb1/3k1b2/5Q2/8 w - - 0 1
- rec-14 [edge] no_checking_mate_in_3  8/8/8/7R/6Kb/4k1b1/6Q1/8 w - - 0 1
- rec-14 [edge] mate_in_1  8/8/3R4/2Kb4/k1b5/2Q5/8/8 w - - 0 1
- rec-14 [interior] no_checking_mate_in_3  8/8/4R3/3Kb3/1k1b4/3Q4/8/8 w - - 0 1
- rec-14 [interior] no_checking_mate_in_3  8/8/5R2/4Kb2/2k1b3/4Q3/8/8 w - - 0 1
- rec-14 [interior] no_checking_mate_in_3  8/8/6R1/5Kb1/3k1b2/5Q2/8/8 w - - 0 1
- rec-14 [edge] no_checking_mate_in_3  8/8/7R/6Kb/4k1b1/6Q1/8/8 w - - 0 1
- rec-14 [edge] mate_in_1  8/3R4/2Kb4/k1b5/2Q5/8/8/8 w - - 0 1
- rec-14 [interior] no_checking_mate_in_3  8/4R3/3Kb3/1k1b4/3Q4/8/8/8 w - - 0 1
- rec-14 [interior] no_checking_mate_in_3  8/5R2/4Kb2/2k1b3/4Q3/8/8/8 w - - 0 1
- rec-14 [interior] no_checking_mate_in_3  8/6R1/5Kb1/3k1b2/5Q2/8/8/8 w - - 0 1
- rec-14 [edge] no_checking_mate_in_3  8/7R/6Kb/4k1b1/6Q1/8/8/8 w - - 0 1
- rec-14 [corner] mate_in_1  3R4/2Kb4/k1b5/2Q5/8/8/8/8 w - - 0 1
- rec-14 [edge] no_checking_mate_in_3  4R3/3Kb3/1k1b4/3Q4/8/8/8/8 w - - 0 1
- rec-14 [edge] no_checking_mate_in_3  5R2/4Kb2/2k1b3/4Q3/8/8/8/8 w - - 0 1
- rec-14 [edge] no_checking_mate_in_3  6R1/5Kb1/3k1b2/5Q2/8/8/8/8 w - - 0 1
- rec-14 [corner] no_checking_mate_in_3  7R/6Kb/4k1b1/6Q1/8/8/8/8 w - - 0 1
- rec-16 [interior] no_quiet_mate_in_2  8/8/2K2p2/4PQ2/1k6/4Pp2/5N2/8 w - - 0 1
- rec-16 [interior] no_quiet_mate_in_2  8/8/3K2p1/5PQ1/2k5/5Pp1/6N1/8 w - - 0 1
- rec-16 [edge] no_quiet_mate_in_2  8/8/4K2p/6PQ/3k4/6Pp/7N/8 w - - 0 1
- rec-16 [edge] no_quiet_mate_in_2  8/8/p2K4/QP6/4k3/pP6/N7/8 w - - 0 1
- rec-16 [interior] no_quiet_mate_in_2  8/8/1p2K3/1QP5/5k2/1pP5/1N6/8 w - - 0 1
- rec-16 [interior] no_quiet_mate_in_2  8/8/2p2K2/2QP4/6k1/2pP4/2N5/8 w - - 0 1
- rec-17 [interior] no_quiet_mate_in_2  8/1K6/4R3/1k4p1/4PpP1/3NP1p1/3Pp1P1/8 w - - 0 1
- rec-17 [edge] no_quiet_mate_in_2  8/2K5/5R2/2k4p/5PpP/4NP1p/4Pp1P/8 w - - 0 1
- rec-17 [edge] no_quiet_mate_in_2  8/5K2/2R5/p4k2/PpP5/p1PN4/P1pP4/8 w - - 0 1
- rec-17 [interior] no_quiet_mate_in_2  8/6K1/3R4/1p4k1/1PpP4/1p1PN3/1P1pP3/8 w - - 0 1
- rec-18 [edge] no_quiet_mate_in_2  1k6/1pn2R2/4QR2/8/8/3K4/8/8 w - - 0 1
- rec-18 [edge] no_quiet_mate_in_2  2k5/2pn2R1/5QR1/8/8/4K3/8/8 w - - 0 1
- rec-18 [corner] no_quiet_mate_in_2  3k4/3pn2R/6QR/8/8/5K2/8/8 w - - 0 1
- rec-18 [corner] no_quiet_mate_in_2  4k3/R2np3/RQ6/8/8/2K5/8/8 w - - 0 1
- rec-18 [edge] no_quiet_mate_in_2  5k2/1R2np2/1RQ5/8/8/3K4/8/8 w - - 0 1
- rec-18 [edge] no_quiet_mate_in_2  6k1/2R2np1/2RQ4/8/8/4K3/8/8 w - - 0 1
- rec-19 [edge] no_quiet_mate_in_2  1k6/1pn2R2/4Q3/8/8/3K4/8/8 w - - 0 1
- rec-19 [edge] no_quiet_mate_in_2  2k5/2pn2R1/5Q2/8/8/4K3/8/8 w - - 0 1
- rec-19 [corner] no_quiet_mate_in_2  3k4/3pn2R/6Q1/8/8/5K2/8/8 w - - 0 1
- rec-19 [corner] no_quiet_mate_in_2  4k3/R2np3/1Q6/8/8/2K5/8/8 w - - 0 1
- rec-19 [edge] no_quiet_mate_in_2  5k2/1R2np2/2Q5/8/8/3K4/8/8 w - - 0 1
- rec-19 [edge] no_quiet_mate_in_2  6k1/2R2np1/3Q4/8/8/4K3/8/8 w - - 0 1
- rec-20 [edge] no_quiet_mate_in_2  2k5/2pn2R1/5QR1/4B3/8/4K3/8/8 w - - 0 1
- rec-20 [corner] no_quiet_mate_in_2  3k4/3pn2R/6QR/5B2/8/5K2/8/8 w - - 0 1
- rec-20 [corner] no_quiet_mate_in_2  4k3/R2np3/RQ6/2B5/8/2K5/8/8 w - - 0 1
- rec-20 [edge] no_quiet_mate_in_2  5k2/1R2np2/1RQ5/3B4/8/3K4/8/8 w - - 0 1
- rec-21 [edge] no_quiet_mate_in_2  1k6/1pn2R2/4QR2/8/5N2/3K4/8/8 w - - 0 1
- rec-21 [edge] no_quiet_mate_in_2  2k5/2pn2R1/5QR1/8/6N1/4K3/8/8 w - - 0 1
- rec-21 [corner] no_quiet_mate_in_2  3k4/3pn2R/6QR/8/7N/5K2/8/8 w - - 0 1
- rec-21 [corner] no_quiet_mate_in_2  4k3/R2np3/RQ6/8/N7/2K5/8/8 w - - 0 1
- rec-21 [edge] no_quiet_mate_in_2  5k2/1R2np2/1RQ5/8/1N6/3K4/8/8 w - - 0 1
- rec-21 [edge] no_quiet_mate_in_2  6k1/2R2np1/2RQ4/8/2N5/4K3/8/8 w - - 0 1
- rec-22 [edge] no_quiet_mate_in_2  1k6/1pn2R2/4QR2/8/6P1/3K4/8/8 w - - 0 1
- rec-22 [corner] no_quiet_mate_in_2  2k5/2pn2R1/5QR1/8/7P/4K3/8/8 w - - 0 1
- rec-22 [corner] no_quiet_mate_in_2  5k2/1R2np2/1RQ5/8/P7/3K4/8/8 w - - 0 1
- rec-22 [edge] no_quiet_mate_in_2  6k1/2R2np1/2RQ4/8/1P6/4K3/8/8 w - - 0 1
- rec-23 [edge] no_quiet_mate_in_2  1k6/1pn2R2/4QR2/8/8/2PK4/8/8 w - - 0 1
- rec-23 [edge] no_quiet_mate_in_2  2k5/2pn2R1/5QR1/8/8/3PK3/8/8 w - - 0 1
- rec-23 [corner] no_quiet_mate_in_2  3k4/3pn2R/6QR/8/8/4PK2/8/8 w - - 0 1
- rec-23 [corner] no_quiet_mate_in_2  4k3/R2np3/RQ6/8/8/2KP4/8/8 w - - 0 1
- rec-23 [edge] no_quiet_mate_in_2  5k2/1R2np2/1RQ5/8/8/3KP3/8/8 w - - 0 1
- rec-23 [edge] no_quiet_mate_in_2  6k1/2R2np1/2RQ4/8/8/4KP2/8/8 w - - 0 1
- rec-24 [edge] no_quiet_mate_in_2  1k6/1pn2R2/4QR2/8/8/3K1P2/8/8 w - - 0 1
- rec-24 [edge] no_quiet_mate_in_2  2k5/2pn2R1/5QR1/8/8/4K1P1/8/8 w - - 0 1
- rec-24 [corner] no_quiet_mate_in_2  3k4/3pn2R/6QR/8/8/5K1P/8/8 w - - 0 1
- rec-24 [corner] no_quiet_mate_in_2  4k3/R2np3/RQ6/8/8/P1K5/8/8 w - - 0 1
- rec-24 [edge] no_quiet_mate_in_2  5k2/1R2np2/1RQ5/8/8/1P1K4/8/8 w - - 0 1
- rec-24 [edge] no_quiet_mate_in_2  6k1/2R2np1/2RQ4/8/8/2P1K3/8/8 w - - 0 1
- rec-25 [edge] no_quiet_mate_in_2  1k6/1pn2R2/4QR2/8/8/3K4/8/8 w - - 0 1
- rec-25 [edge] no_quiet_mate_in_2  2k5/2pn2R1/5QR1/8/8/4K3/8/8 w - - 0 1
- rec-25 [corner] no_quiet_mate_in_2  3k4/3pn2R/6QR/8/8/5K2/8/8 w - - 0 1
- rec-25 [corner] no_quiet_mate_in_2  4k3/R2np3/RQ6/8/8/2K5/8/8 w - - 0 1
- rec-25 [edge] no_quiet_mate_in_2  5k2/1R2np2/1RQ5/8/8/3K4/8/8 w - - 0 1
- rec-25 [edge] no_quiet_mate_in_2  6k1/2R2np1/2RQ4/8/8/4K3/8/8 w - - 0 1
- rec-26 [edge] no_quiet_mate_in_2  1k6/1pn2R2/4QR2/8/1P6/3K4/8/8 w - - 0 1
- rec-26 [edge] no_quiet_mate_in_2  2k5/2pn2R1/5QR1/8/2P5/4K3/8/8 w - - 0 1
- rec-26 [corner] no_quiet_mate_in_2  3k4/3pn2R/6QR/8/3P4/5K2/8/8 w - - 0 1
- rec-26 [corner] no_quiet_mate_in_2  4k3/R2np3/RQ6/8/4P3/2K5/8/8 w - - 0 1
- rec-26 [edge] no_quiet_mate_in_2  5k2/1R2np2/1RQ5/8/5P2/3K4/8/8 w - - 0 1
- rec-26 [edge] no_quiet_mate_in_2  6k1/2R2np1/2RQ4/8/6P1/4K3/8/8 w - - 0 1
- rec-27 [edge] no_quiet_mate_in_2  1k6/1pn2R2/4QR2/8/8/3K4/8/8 w - - 0 1
- rec-27 [edge] no_quiet_mate_in_2  2k5/2pn2R1/5QR1/8/8/4K3/8/8 w - - 0 1
- rec-27 [corner] no_quiet_mate_in_2  3k4/3pn2R/6QR/8/8/5K2/8/8 w - - 0 1
- rec-27 [corner] no_quiet_mate_in_2  4k3/R2np3/RQ6/8/8/2K5/8/8 w - - 0 1
- rec-27 [edge] no_quiet_mate_in_2  5k2/1R2np2/1RQ5/8/8/3K4/8/8 w - - 0 1
- rec-27 [edge] no_quiet_mate_in_2  6k1/2R2np1/2RQ4/8/8/4K3/8/8 w - - 0 1

Positions with FULL_BOARD_ONLY have no smaller core and no translation test.
