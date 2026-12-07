# base_rate_pilot v1.0: strict duels in real-game positions

Source: https://database.lichess.org/standard/lichess_db_standard_rated_2025-01.pgn.zst.  Games kept: 2000.  Positions: 140867 (mover in check, excluded: 9042; eligible: 131825).

Strict duels found: **57** (43.2 per 100,000 eligible positions; Wilson 95% 33.4 to 56.0, positions treated as independent, which they are not).

Per game: 0.0285 duel positions per game (bootstrap over games 95%: 0.0200 to 0.0385); games with at least one: 43 of 2000.

Unknown (solver budget exhausted, not assigned): 0.

## Funnel (all occurrences)

| outcome | positions |
|---|---|
| mover_in_check | 9042 |
| mate_in_1 | 675 |
| no_quiet_mate_in_2 | 130928 |
| no_checking_mate_in_3 | 90 |
| loud_mate_in_2 | 75 |
| DUEL | 57 |
| UNKNOWN | 0 |

## By time control (descriptive)

| class | eligible | duels | per 100k |
|---|---|---|---|
| blitz | 60272 | 12 | 19.91 |
| bullet | 56490 | 37 | 65.5 |
| classical | 657 | 0 | 0.0 |
| rapid | 13182 | 7 | 53.1 |
| ultrabullet | 1224 | 1 | 81.7 |

## By piece count (descriptive)

| pieces | eligible | duels | per 100k |
|---|---|---|---|
| 11-16 | 17517 | 12 | 68.5 |
| 17-24 | 37189 | 2 | 5.38 |
| 25-32 | 67416 | 0 | 0.0 |
| 7-10 | 6719 | 30 | 446.5 |
| <=6 | 2984 | 13 | 435.66 |

## By ply (descriptive)

| ply | eligible | duels | per 100k |
|---|---|---|---|
| 1-20 | 39172 | 0 | 0.0 |
| 21-40 | 35743 | 0 | 0.0 |
| 41-60 | 27226 | 3 | 11.02 |
| 61+ | 29684 | 54 | 181.92 |

## Validation
Distinct positions fully re-judged with corner_window.classify: 631; compared: 631; disagreements: 0; full verdict UNKNOWN: 0.

## What this is not
One sample of the next games in one file from one site; Lichess players, not a normal population; positions within a game are correlated and early positions repeat; a duel on the board is not a duel found or played; the strict-duel predicate is the project's, not a chess rule. Descriptive only. A sandbox run is a hypothesis; only a run on the project machine counts as a finding.
