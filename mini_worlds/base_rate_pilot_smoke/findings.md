# base_rate_pilot v1.0: strict duels in real-game positions

Source: https://database.lichess.org/standard/lichess_db_standard_rated_2025-01.pgn.zst.  Games kept: 20.  Positions: 1530 (mover in check, excluded: 116; eligible: 1414).

Strict duels found: **0** (0.0 per 100,000 eligible positions; Wilson 95% 0.0 to 270.9, positions treated as independent, which they are not).
Zero hits: rule-of-three upper bound 212.2 per 100,000.

Per game: 0.0000 duel positions per game (bootstrap over games 95%: 0.0000 to 0.0000); games with at least one: 0 of 20.

Unknown (solver budget exhausted, not assigned): 0.

## Funnel (all occurrences)

| outcome | positions |
|---|---|
| mover_in_check | 116 |
| mate_in_1 | 8 |
| no_quiet_mate_in_2 | 1404 |
| no_checking_mate_in_3 | 0 |
| loud_mate_in_2 | 2 |
| DUEL | 0 |
| UNKNOWN | 0 |

## By time control (descriptive)

| class | eligible | duels | per 100k |
|---|---|---|---|
| blitz | 1114 | 0 | 0.0 |
| bullet | 300 | 0 | 0.0 |

## By piece count (descriptive)

| pieces | eligible | duels | per 100k |
|---|---|---|---|
| 11-16 | 124 | 0 | 0.0 |
| 17-24 | 380 | 0 | 0.0 |
| 25-32 | 719 | 0 | 0.0 |
| 7-10 | 100 | 0 | 0.0 |
| <=6 | 91 | 0 | 0.0 |

## By ply (descriptive)

| ply | eligible | duels | per 100k |
|---|---|---|---|
| 1-20 | 392 | 0 | 0.0 |
| 21-40 | 360 | 0 | 0.0 |
| 41-60 | 269 | 0 | 0.0 |
| 61+ | 393 | 0 | 0.0 |

## Validation
Distinct positions fully re-judged with corner_window.classify: 9; compared: 9; disagreements: 0; full verdict UNKNOWN: 0.

## What this is not
One sample of the next games in one file from one site; Lichess players, not a normal population; positions within a game are correlated and early positions repeat; a duel on the board is not a duel found or played; the strict-duel predicate is the project's, not a chess rule. Descriptive only. A sandbox run is a hypothesis; only a run on the project machine counts as a finding.
