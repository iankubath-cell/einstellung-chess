# base_rate_pilot v1.0: strict duels in real-game positions

Source: https://database.lichess.org/standard/lichess_db_standard_rated_2025-04.pgn.zst.  Games kept: 2000.  Positions: 143534 (mover in check, excluded: 9399; eligible: 134135).

Strict duels found: **48** (35.8 per 100,000 eligible positions; Wilson 95% 27.0 to 47.4, positions treated as independent, which they are not).

Per game: 0.0240 duel positions per game (bootstrap over games 95%: 0.0170 to 0.0320); games with at least one: 43 of 2000.

Unknown (solver budget exhausted, not assigned): 0.

## Funnel (all occurrences)

| outcome | positions |
|---|---|
| mover_in_check | 9399 |
| mate_in_1 | 709 |
| no_quiet_mate_in_2 | 133212 |
| no_checking_mate_in_3 | 86 |
| loud_mate_in_2 | 80 |
| DUEL | 48 |
| UNKNOWN | 0 |

## By time control (descriptive)

| class | eligible | duels | per 100k |
|---|---|---|---|
| blitz | 63627 | 17 | 26.72 |
| bullet | 52880 | 26 | 49.17 |
| classical | 860 | 0 | 0.0 |
| correspondence | 40 | 0 | 0.0 |
| rapid | 15724 | 3 | 19.08 |
| ultrabullet | 1004 | 2 | 199.2 |

## By piece count (descriptive)

| pieces | eligible | duels | per 100k |
|---|---|---|---|
| 11-16 | 18302 | 11 | 60.1 |
| 17-24 | 37076 | 1 | 2.7 |
| 25-32 | 68697 | 0 | 0.0 |
| 7-10 | 6982 | 20 | 286.45 |
| <=6 | 3078 | 16 | 519.82 |

## By ply (descriptive)

| ply | eligible | duels | per 100k |
|---|---|---|---|
| 1-20 | 39152 | 0 | 0.0 |
| 21-40 | 35978 | 0 | 0.0 |
| 41-60 | 27233 | 1 | 3.67 |
| 61+ | 31772 | 47 | 147.93 |

## Validation
Distinct positions fully re-judged with corner_window.classify: 659; compared: 659; disagreements: 0; full verdict UNKNOWN: 0.

## What this is not
One sample of the next games in one file from one site; Lichess players, not a normal population; positions within a game are correlated and early positions repeat; a duel on the board is not a duel found or played; the strict-duel predicate is the project's, not a chess rule. Descriptive only. A sandbox run is a hypothesis; only a run on the project machine counts as a finding.
