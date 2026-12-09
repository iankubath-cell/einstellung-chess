# base_rate_pilot v1.0: strict duels in real-game positions

Source: https://database.lichess.org/standard/lichess_db_standard_rated_2025-03.pgn.zst.  Games kept: 2000.  Positions: 142871 (mover in check, excluded: 9393; eligible: 133478).

Strict duels found: **62** (46.4 per 100,000 eligible positions; Wilson 95% 36.2 to 59.5, positions treated as independent, which they are not).

Per game: 0.0310 duel positions per game (bootstrap over games 95%: 0.0220 to 0.0415); games with at least one: 47 of 2000.

Unknown (solver budget exhausted, not assigned): 0.

## Funnel (all occurrences)

| outcome | positions |
|---|---|
| mover_in_check | 9393 |
| mate_in_1 | 688 |
| no_quiet_mate_in_2 | 132584 |
| no_checking_mate_in_3 | 82 |
| loud_mate_in_2 | 62 |
| DUEL | 62 |
| UNKNOWN | 0 |

## By time control (descriptive)

| class | eligible | duels | per 100k |
|---|---|---|---|
| blitz | 60724 | 24 | 39.52 |
| bullet | 57046 | 30 | 52.59 |
| classical | 668 | 0 | 0.0 |
| correspondence | 77 | 0 | 0.0 |
| rapid | 13654 | 7 | 51.27 |
| ultrabullet | 1309 | 1 | 76.39 |

## By piece count (descriptive)

| pieces | eligible | duels | per 100k |
|---|---|---|---|
| 11-16 | 18230 | 13 | 71.31 |
| 17-24 | 37574 | 2 | 5.32 |
| 25-32 | 67352 | 0 | 0.0 |
| 7-10 | 6947 | 21 | 302.29 |
| <=6 | 3375 | 26 | 770.37 |

## By ply (descriptive)

| ply | eligible | duels | per 100k |
|---|---|---|---|
| 1-20 | 39128 | 0 | 0.0 |
| 21-40 | 35894 | 1 | 2.79 |
| 41-60 | 27636 | 3 | 10.86 |
| 61+ | 30820 | 58 | 188.19 |

## Validation
Distinct positions fully re-judged with corner_window.classify: 682; compared: 682; disagreements: 0; full verdict UNKNOWN: 0.

## What this is not
One sample of the next games in one file from one site; Lichess players, not a normal population; positions within a game are correlated and early positions repeat; a duel on the board is not a duel found or played; the strict-duel predicate is the project's, not a chess rule. Descriptive only. A sandbox run is a hypothesis; only a run on the project machine counts as a finding.
