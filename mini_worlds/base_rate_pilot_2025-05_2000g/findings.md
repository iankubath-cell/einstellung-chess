# base_rate_pilot v1.0: strict duels in real-game positions

Source: https://database.lichess.org/standard/lichess_db_standard_rated_2025-05.pgn.zst.  Games kept: 2000.  Positions: 139973 (mover in check, excluded: 9296; eligible: 130677).

Strict duels found: **48** (36.7 per 100,000 eligible positions; Wilson 95% 27.7 to 48.7, positions treated as independent, which they are not).

Per game: 0.0240 duel positions per game (bootstrap over games 95%: 0.0155 to 0.0330); games with at least one: 35 of 2000.

Unknown (solver budget exhausted, not assigned): 0.

## Funnel (all occurrences)

| outcome | positions |
|---|---|
| mover_in_check | 9296 |
| mate_in_1 | 712 |
| no_quiet_mate_in_2 | 129740 |
| no_checking_mate_in_3 | 89 |
| loud_mate_in_2 | 88 |
| DUEL | 48 |
| UNKNOWN | 0 |

## By time control (descriptive)

| class | eligible | duels | per 100k |
|---|---|---|---|
| blitz | 60481 | 16 | 26.45 |
| bullet | 54795 | 21 | 38.32 |
| classical | 755 | 1 | 132.45 |
| correspondence | 65 | 0 | 0.0 |
| rapid | 14177 | 10 | 70.54 |
| ultrabullet | 404 | 0 | 0.0 |

## By piece count (descriptive)

| pieces | eligible | duels | per 100k |
|---|---|---|---|
| 11-16 | 17408 | 10 | 57.44 |
| 17-24 | 35870 | 1 | 2.79 |
| 25-32 | 67644 | 0 | 0.0 |
| 7-10 | 6725 | 24 | 356.88 |
| <=6 | 3030 | 13 | 429.04 |

## By ply (descriptive)

| ply | eligible | duels | per 100k |
|---|---|---|---|
| 1-20 | 39086 | 0 | 0.0 |
| 21-40 | 35574 | 0 | 0.0 |
| 41-60 | 26438 | 2 | 7.56 |
| 61+ | 29579 | 46 | 155.52 |

## Validation
Distinct positions fully re-judged with corner_window.classify: 623; compared: 623; disagreements: 0; full verdict UNKNOWN: 0.

## What this is not
One sample of the next games in one file from one site; Lichess players, not a normal population; positions within a game are correlated and early positions repeat; a duel on the board is not a duel found or played; the strict-duel predicate is the project's, not a chess rule. Descriptive only. A sandbox run is a hypothesis; only a run on the project machine counts as a finding.
