# base_rate_pilot v1.0: strict duels in real-game positions

Source: https://database.lichess.org/standard/lichess_db_standard_rated_2025-06.pgn.zst.  Games kept: 2000.  Positions: 140655 (mover in check, excluded: 9066; eligible: 131589).

Strict duels found: **60** (45.6 per 100,000 eligible positions; Wilson 95% 35.4 to 58.7, positions treated as independent, which they are not).

Per game: 0.0300 duel positions per game (bootstrap over games 95%: 0.0215 to 0.0395); games with at least one: 46 of 2000.

Unknown (solver budget exhausted, not assigned): 0.

## Funnel (all occurrences)

| outcome | positions |
|---|---|
| mover_in_check | 9066 |
| mate_in_1 | 648 |
| no_quiet_mate_in_2 | 130741 |
| no_checking_mate_in_3 | 83 |
| loud_mate_in_2 | 57 |
| DUEL | 60 |
| UNKNOWN | 0 |

## By time control (descriptive)

| class | eligible | duels | per 100k |
|---|---|---|---|
| blitz | 60953 | 23 | 37.73 |
| bullet | 54608 | 30 | 54.94 |
| classical | 800 | 1 | 125.0 |
| correspondence | 230 | 0 | 0.0 |
| rapid | 14292 | 3 | 20.99 |
| ultrabullet | 706 | 3 | 424.93 |

## By piece count (descriptive)

| pieces | eligible | duels | per 100k |
|---|---|---|---|
| 11-16 | 17221 | 5 | 29.03 |
| 17-24 | 37211 | 2 | 5.37 |
| 25-32 | 68097 | 1 | 1.47 |
| 7-10 | 6188 | 19 | 307.05 |
| <=6 | 2872 | 33 | 1149.03 |

## By ply (descriptive)

| ply | eligible | duels | per 100k |
|---|---|---|---|
| 1-20 | 39243 | 0 | 0.0 |
| 21-40 | 35943 | 1 | 2.78 |
| 41-60 | 27293 | 2 | 7.33 |
| 61+ | 29110 | 57 | 195.81 |

## Validation
Distinct positions fully re-judged with corner_window.classify: 598; compared: 598; disagreements: 0; full verdict UNKNOWN: 0.

## What this is not
One sample of the next games in one file from one site; Lichess players, not a normal population; positions within a game are correlated and early positions repeat; a duel on the board is not a duel found or played; the strict-duel predicate is the project's, not a chess rule. Descriptive only. A sandbox run is a hypothesis; only a run on the project machine counts as a finding.
