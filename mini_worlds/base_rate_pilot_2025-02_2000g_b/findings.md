# base_rate_pilot v1.0: strict duels in real-game positions

Source: https://database.lichess.org/standard/lichess_db_standard_rated_2025-02.pgn.zst.  Games kept: 2000.  Positions: 142923 (mover in check, excluded: 9478; eligible: 133445).

Strict duels found: **58** (43.5 per 100,000 eligible positions; Wilson 95% 33.6 to 56.2, positions treated as independent, which they are not).

Per game: 0.0290 duel positions per game (bootstrap over games 95%: 0.0200 to 0.0400); games with at least one: 40 of 2000.

Unknown (solver budget exhausted, not assigned): 0.

## Funnel (all occurrences)

| outcome | positions |
|---|---|
| mover_in_check | 9478 |
| mate_in_1 | 796 |
| no_quiet_mate_in_2 | 132404 |
| no_checking_mate_in_3 | 104 |
| loud_mate_in_2 | 83 |
| DUEL | 58 |
| UNKNOWN | 0 |

## By time control (descriptive)

| class | eligible | duels | per 100k |
|---|---|---|---|
| blitz | 62018 | 19 | 30.64 |
| bullet | 54550 | 36 | 65.99 |
| classical | 447 | 0 | 0.0 |
| correspondence | 27 | 0 | 0.0 |
| rapid | 15571 | 1 | 6.42 |
| ultrabullet | 832 | 2 | 240.38 |

## By piece count (descriptive)

| pieces | eligible | duels | per 100k |
|---|---|---|---|
| 11-16 | 17949 | 9 | 50.14 |
| 17-24 | 37597 | 2 | 5.32 |
| 25-32 | 67683 | 0 | 0.0 |
| 7-10 | 7245 | 31 | 427.88 |
| <=6 | 2971 | 16 | 538.54 |

## By ply (descriptive)

| ply | eligible | duels | per 100k |
|---|---|---|---|
| 1-20 | 39161 | 0 | 0.0 |
| 21-40 | 35592 | 0 | 0.0 |
| 41-60 | 27395 | 0 | 0.0 |
| 61+ | 31297 | 58 | 185.32 |

## Validation
Distinct positions fully re-judged with corner_window.classify: 679; compared: 679; disagreements: 0; full verdict UNKNOWN: 0.

## What this is not
One sample of the next games in one file from one site; Lichess players, not a normal population; positions within a game are correlated and early positions repeat; a duel on the board is not a duel found or played; the strict-duel predicate is the project's, not a chess rule. Descriptive only. A sandbox run is a hypothesis; only a run on the project machine counts as a finding.
