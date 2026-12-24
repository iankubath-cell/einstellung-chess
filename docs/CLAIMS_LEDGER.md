# Einstellung toolkit: claims ledger

Nov 29, 2026 · @Ian

## How to read this ledger

Every claim below carries one evidence tier, and only tiers A and B count as project findings. A claim never says more than its tier allows.

| Tier | Meaning | Counts as a finding? |
| --- | --- | --- |
| A | Run on Ian's machine with the project oracle and two independent engines | Yes |
| B | Run on Ian's machine with the project oracle, Python solver only (no engine) | Yes, at that tier |
| C | Run in Claude's sandbox only, including independent re-implementations | No: hypothesis until reproduced on Ian's machine |
| D | Relayed from Lumo or Base44; Claude has not seen the receipts | No: recorded as stated, with its source |

Two working rules apply throughout. Analyses written after the data were seen are labelled post-hoc and are never described as pre-registered. Evidence files are never overwritten: every run writes a new folder with its own SHA256SUMS.

## Corpus claims

The project has 41 strict-certified positions according to Lumo, and Claude has independently seen 28 of them pass the strict duel check on Ian's machine.

| Claim | Tier | Evidence |
| --- | --- | --- |
| The 28 recovered records are all strict duels under the project oracle. | B | corner\_window v0.2 full-board gate, 28 of 28 (bfab5b4); adjudicate\_base44.py 28 of 28 PASS, root counts matching on the 25 records that carried one (restore commit b9a4d1b). |
| A sample of 8 positions is certified with two engines under oracle v0.4 with the engine cap, including the two earlier stallers E-u1-142 and E-u1-212. | A | Capped acceptance dry-run recorded in commit 5d1349d. |
| The 13 batch duels were certified on 2026-11-28 (13 of 13 PASS on the project oracle), giving 41 strict-certified positions in total. | B / D | Tier B (project machine, project oracle, python-only): on Ian's machine the three files in docs/corpus/ match the hashes Lumo listed (batch13\_for\_adjudication.json ffd962d2...d384, overnight\_certification\_13\_2026-11-28T21-16-00-316Z.json 454b1101...647f, receipts\_batch13\_adjudication.txt f0fe0b7e...914a), and the receipts file on disk shows adjudicate\_base44.py reporting 13/13 PASS with roots matching. Separately, the 13 are strict duels in the 41-position corner\_window v0.2 gate (5340f6b). Claude read adjudicate\_base44.py v0.1.2 as printed from Ian's terminal: its PASS covers every clause of the strict predicate (see open items). It and corner\_window both call oracle.Solver, but an independent pure-Python solver (corpus\_solver\_check.py, 3c64d61) also judges all 41 corpus positions, the 13 included, and agrees. Tier D: Base44 run 6b0b5964, source sha 751dc2a5...1eb8, the intake commit 5f5c8af, the certification file's internal checksum, and whether a second engine was used; Claude has not seen these. |
| Base44 corpus export (8 verified records in its research log): the file's SHA-256 over the records array is 61d38356...e02f and recomputes to the same value. adjudicate\_base44.py passes 5 of 5 of the records it can read (the five small pawnless positions): root counts 47, 40, 42, 51 and 38 equal the export's, defence counts 12, 14, 9, 14 and 15 equal its logged proofs. The three 19 to 20 piece composer records were not adjudicated by this script, because their stored proof has no replayable slower line; their verdicts are covered by the solver check. | B (the 5 adjudicated records and the checksum); C (claimed keys of all 8, sandbox check) | Run on Ian's machine, d5c1584, docs/corpus/adjudication\_base44\_export\_5of8: adapt\_base44\_export.py v1.0 (checksum MATCH, 5 adapted, 3 skipped, output byte-identical to the earlier one-liner) then adjudicate\_base44.py, 5/5 PASS, 0 FAIL, 0 UNPROVEN. In Claude's sandbox the quiet roots forcing mate in 2 equal the claimed quiet key in all 8 records and the claimed check key is among the mate-in-3 checking roots in all 8 (independent pawn-capable solver and sandbox oracle copy, 305 roots, 0 disagreements); that sandbox check is tier C. Relayed and still tier D: that the 8 are all inside the 41 and passed the solver check on Ian's machine (raw output not seen by Claude), and the trio gate (relayed result, d4b60d2, raw output not seen). |
| Library-3 trio (l1, l2, l3, from docs/corpus/length-duels-library-3-2026-11-30T19-23-56-200Z.json): the claimed keys match the oracle's roots. The quiet roots forcing mate in 2 equal the claimed quiet keys exactly (l1 Rd8; l3 Qc7, Qd7, Qd5, Qc6, Qa6); no mate-in-1 and no loud mate-in-2 root exists; the claimed checking keys are checking mate-in-3 roots (l1 Nxf7+, l3 Re8+); and l3's two claimed non-checking keys, Rxb7 and Qb4, force mate in exactly 3 when tested directly with the oracle. 3 of 3 PASS. | B | claimed\_keys\_check.py v1.1 on Ian's machine with the project oracle (2b62e3c, mini\_worlds/claimed\_keys\_check\_trio\_v11), reading the per-root table of the trio corpus\_solver\_check run (mini\_worlds/corpus\_solver\_check\_trio, d4b60d2). The check also confirms that the table's roots are the legal moves of each library FEN. Claude has not seen the console output of the trio solver-check run itself, only this check's reading of its table. A first run with v1.0 (untracked folder mini\_worlds/claimed\_keys\_check\_trio, not committed) failed l3 because v1.0 assumed every claimed check key is a check; the per-root table records mate in 3 only for checking roots. v1.0 is superseded; in Claude's sandbox the oracle copy gave the same result for Rxb7 and Qb4 (tier C). adjudicate\_base44.py was not run on the trio: the library records hold only a count of quiet defences, not the list it reads. |
| Base44's log holds 8 verified records, all contained in the 28. | D | Lumo's account of a two-sided reconciliation. |
| The "43 cross-stack duels" figure has no local file and is retired. | B / D | Claude's repository search found only 3 positions with duel keys at the time (duels\_ondisk5.json); Lumo records the figure as retired with no materializable basis. |
| All 41 corpus positions are strict duels under an independent pawn-capable pure-Python solver as well as under the project oracle: 41 of 41 verdicts agree, 1,945 root moves compared with 0 disagreements. The independent solver's move generator equals python-chess on root move sets and perft depth 3 for all 41. | B | corpus\_solver\_check.py on Ian's machine (3c64d61, mini\_worlds/corpus\_solver\_check\_41), gate passed. The solver has its own FEN parser, move generator and mate search, with no castling, and imports neither python-chess nor oracle.Solver for judging. It shows two implementations of the same predicate agree on these positions; it does not review oracle.py. Sandbox validation beforehand: 436 oracle-judged positions agree, and four deliberate solver breaks are each caught by the gate. |

The strict duel predicate is a definition this project chose: no mate in 1; no check-or-capture first move forces mate within 2; at least one quiet first move forces mate in exactly 2; at least one checking first move forces mate in exactly 3. Stalemate is not a win.

## Oracle and tooling claims

The depth-24 engine stall is fixed by a per-search engine reset and a time cap, and a capped run that times out reports UNKNOWN, never PASS.

| Claim | Tier | Evidence |
| --- | --- | --- |
| The stall came from carrying engine state across roughly 20 to 40 searches on one engine, combined with an unbounded depth-24 search. | A | Probe runs on Ian's machine (probe\_search.py, probe\_replay.py, committed in b5da108). The mechanism is the best-supported explanation, not a proof. |
| Oracle v0.4 starts a new game for every engine search (python-chess game=object(), which sends ucinewgame) and accepts an engine\_timeout cap. | A | Installed and re-certified on a sample of 8, two-engine PASS, including E-u1-142 and E-u1-212 (5d1349d). |
| The pipeline forwards engine\_timeout (300) to the judge call. | B | pipeline\_config.json line 25 and pipeline.py lines 739 to 752, read on Ian's machine on 2026-11-29. patch\_pipeline.py was applied in 5d1349d and must not be rerun. |
| Verdicts are tri-state (PASS, FAIL, UNKNOWN). A timeout or exhausted budget gives UNKNOWN and is never counted as PASS or FAIL. | A | oracle v0.4 behaviour, exercised in the capped runs above. |
| recovered\_records.json was found empty on disk after commit e37795d and committed empty in 2ec0257. It was restored byte-identical from e37795d and re-adjudicated 28 of 28 PASS (b9a4d1b). Lumo reports its forensics closed the cause as environmental with the author unidentified (reflog clean, no in-tree script opens the file for writing, modified time equals the restore); Claude has not seen that analysis. | B | Ian's console output and commit message. |

## Corner-window and translation claims

In the real, pawn-bearing corpus no wall gradient is detectable, and the test cannot say more, because only about 3 positions were informative.

| Claim | Tier | Evidence |
| --- | --- | --- |
| Corner-window v0.1 on 3 positions found 9 surviving windows, all nested cuts of those 3 positions. Window class was confounded with king location, and no interior window was testable. Descriptive only, n=3. | B | f1d6031, mini\_worlds/corner\_window\_ondisk5. |
| In v0.2, all 28 full-board identities are strict duels. 16 positions have a smaller core (5x5 to 7x7 and one 4x4), and 12 are duels only on the full board. | B | bfab5b4, mini\_worlds/corner\_window\_v02\_recovered28. |
| v0.2's pooled table (corner 34 of 68, edge 24 of 102, interior 4 of 42) is not a gradient. It counted guaranteed identity placements and double-counted left-right mirror pairs. | B | Recorded in the bfab5b4 commit message as a design flaw. |
| Mirror consistency: all 408 placements have a mirror partner with the identical verdict, 0 disagreements. | B | Post-hoc re-tally, 058c6a9. |
| Post-hoc re-tally: no evidence of a wall gradient in the real corpus. | B, post-hoc | 058c6a9, script hash c4459c38...e6f2. |

The post-hoc re-tally excludes identity and mirror placements and counts only placements the solver actually tested (duels over tested placements):

| Tally | Corner | Edge | Interior |
| --- | --- | --- | --- |
| Pooled placements | 5 of 22 | 8 of 47 | 2 of 21 |
| Without rec-03 | 2 of 19 | 4 of 43 | 1 of 20 |
| One vote per distinct core | 3 of 12 | 3 of 13 | 2 of 5 |

The test has little power. 13 of the 16 cores contain pawns, and 196 of the 408 placements were untestable (34 invalid, 162 where a pawn's double-step eligibility changed). There are 14 distinct cores. Of the 15 non-trivial surviving placements, 8 come from rec-03, and the 4 from rec-13 survive only with different keys, because its original keys stop working. Effective n is about 3 pawnless cores.

On the combined 41 positions (28 recovered plus 13 batch-13), the corrected re-tally gives the following. Every row is post-hoc and descriptive, with no significance test.

| Claim | Tier | Evidence |
| --- | --- | --- |
| v0.2 on the combined 41: all full-board identities and all core identities pass the strict-duel gate. 632 placements, 26 distinct cores. | B | 5340f6b, mini\_worlds/corner\_window\_v02\_combined41. |
| Mirror consistency holds again: 632 placements, 0 disagreements. | B | 70a06d5, mini\_worlds/corner\_window\_v02\_combined41\_posthoc\_v2. |
| One vote per distinct core, all 26 cores: corner 9 of 24, edge 12 of 22, interior 5 of 12. Pooled placements: 14 of 62, 21 of 91, 5 of 37. | B, post-hoc | Same folder. |
| Pawnless cores only (15): pooled 13 of 51, 20 of 70, 5 of 34; one vote per core 8 of 15, 11 of 12, 5 of 10. Of 10 cores tested in both corner and interior, 4 survive in the corner only, 4 in the interior only, 1 in both, 1 in neither. No corner, edge, interior gradient is visible. | B, post-hoc | Same folder, tables 3D. The edge figure of 11 of 12 rests on 12 cores and is not read as a pattern. |
| Pawn-bearing cores (11): only 2 survive any translation (1 of 9 corner, 1 of 10 edge, 0 of 2 interior). Interior is almost untestable because pawn double-step eligibility changes. | B, post-hoc | Same folder, table 3E. |
| The corrected script (v2) reproduces the 28-position tables 3A to 3C exactly. | B | 70a06d5, mini\_worlds/corner\_window\_v02\_recovered28\_posthoc\_v2. |

Reading: in the real pawnless cores there is no evidence that walls matter, which contrasts with the mini-world embedding result below. This is not a demonstration that walls do not matter, because 15 cores is a small sample and the two populations differ.

## Mini-world census and embedding claims

In pawnless mini-worlds the board walls are load-bearing: duels dropped into a corner of an empty 8x8 board survive about 22% to 24% of the time, along an edge about 3%, in the middle never.

| Claim | Tier | Evidence |
| --- | --- | --- |
| Exact census of strict duels on small pawnless boards, for example 4x4 with 2 extra pieces: 386,176 legal positions, 6,008 duels. Two independent implementations agree, and 1,150 positions were cross-checked against a sandbox copy of the oracle (v0.3) with 0 disagreements. | B / C | mini\_worlds\_census.zip (sandbox, tier C). The 4x4 k=1, 5x5 k=1 and 4x4 k=2 counts of legal positions and duels were also reproduced on Ian's machine by embed\_census stage A (11b11c9, 82e0210), tier B. |
| Duels are about 1% of legal positions on every board from 5x5 to 8x8 at 3 extra pieces (about 1.0% to 1.1%). On 8x8 they thin out as pieces are added, from 1 in 119 at 4 pieces to 1 in 3,064 at 12 pieces. | C | Sampled runs in the sandbox. |
| 4x4 with 1 extra piece: 116 duels, and 140 of 2,900 embedded 8x8 placements are still duels (corner offsets 21.6%, edge 2.9%, interior 0%). | B | embed\_census.py on Ian's machine, gate passed, reproduces the C census exactly (11b11c9). |
| 5x5 with 1 extra piece: 232 duels, and 280 of 3,712 embedded placements are still duels (corner 24.1%, edge 3.0%, interior 0%). | B | Same run and commit; the pure-Python solver and the project oracle agree on all 662 cross-checked trials across the two cases. |
| 4x4 with 2 extra pieces: 6,008 duels, 14,616 of 150,200 embedded placements survive (corner 30.9%, edge 9.3%, interior 0.9%). | B | Exact run on Ian's machine (82e0210, mini\_worlds/embed\_4x4\_k2\_exact): both gates passed, so the small-board counts and every embedding category count equal the sandbox census. Survivors 14,616 of 150,200: corner 7,432 of 24,032, edge 6,720 of 72,096, interior 464 of 54,072. Pure-Python solver cross-check on 15,020 trials, 0 disagreements. The sampled run is in the next row. |
| 4x4 with 2 extra pieces, sampled run: 431 duels among 27,691 legal sampled positions (1.557%, against the exact 1.556%). 1,046 of 10,775 embedded placements are still duels (corner 31.0%, edge 9.5%, interior 0.5%). | B | embed\_census.py on Ian's machine, e634acc, mini\_worlds/embed\_4x4\_k2\_sample. Pure-Python solver and project oracle agree on all 1,078 cross-checked trials. Sampled, so the rates are estimates, and they agree with the sandbox exact figures to within sampling error. |
| 4x4 with 3 extra pieces, sampled (seed 2, 200,000 raw samples): 366 duels among 37,998 legal sampled positions. 1,150 of 9,150 embedded placements are still duels (corner 481 of 1,464 = 32.9%, edge 536 of 4,392 = 12.2%, interior 133 of 3,294 = 4.0%). The gradient holds, and survival rises in every class as pieces are added; the interior rate rose from 0% (1 extra piece) to 0.9% (2) to 4.0% (3). | B | embed\_census.py on Ian's machine, 854a5e4, mini\_worlds/embed\_4x4\_k3\_sample. Pure-Python solver and project oracle agree on all 915 cross-checked trials. Sampled, so rates are estimates. A sandbox pilot of 6,000 samples (12 duels) had suggested an interior rate of 0.9%; it was too small to read, and the seed of this run was chosen after it. |
| Board size: the 116 duels of 4x4 with 1 extra piece, placed on empty boards from 6x6 to 10x10. Corner offsets keep the same 100 survivors from 7x7 up (21.6%); edge survivors follow 4 times the number of edge offsets minus 8 (24, 40, 56 and 72 on 7x7 to 10x10, and 104 on 12x12); interior offsets keep none. The 8x8 row equals the project-machine result (140 of 2,900). This holds only for 1 extra piece: with 2 and 3 extra pieces interior placements do survive. A margin of about 3 empty squares being enough is an untested hypothesis. | B (pure-Python solver off 8x8) | Run on Ian's machine (7e3f058, mini\_worlds/embed\_boards\_4x4\_k1, boards 5x5 to 10x10 and 12x12): gate passed, the small-board and 8x8 counts equal the census, and the pure-Python solver agrees with the project oracle on 290 cross-checked 8x8 trials. Boards other than 8x8 are judged by the pure-Python solver alone; one case only. The solver agrees with the project oracle on 8x8 (0 disagreements on 15,020 trials in 82e0210, plus 290, 372, 1,078 and 915 in earlier runs); the project oracle itself cannot judge other board sizes. 12x12 was also run and fits the same pattern: corner 100 of 464, edge 104 of 3,248, interior 0 of 5,684; 11x11 was not run. |
| Board size, second case: the 232 duels of 5x5 with 1 extra piece, placed on empty boards from 6x6 to 12x12 (11x11 not run). Corner offsets keep 56 survivors per offset from 7x7 up (224 of 928, 24.1%; 232 of 928 on 6x6, where all four offsets are corners). Edge survivors are 24, 56, 88, 120 and 184 on 7x7, 8x8, 9x9, 10x10 and 12x12, which equals 8 times the number of edge offsets minus 8. Interior offsets keep none on any board, including 12x12 where interior offsets sit up to 6 squares from every wall. Same shape as the 4x4 case (4 times edge offsets minus 8). A fit to five boards, not a proven law; 1 extra piece only, pawnless. So for 1 extra piece a margin of 3 squares does not rescue interior placements; the margin hypothesis is untested for 2 and 3 extra pieces on larger boards. | B (pure-Python solver off 8x8) | Run on Ian's machine (b58f1c7, mini\_worlds/embed\_boards\_5x5\_k1, boards 6x6 to 10x10 and 12x12): small-board stage 232 duels of 58,656 legal positions; gate passed; pure-Python solver agrees with the project oracle on 372 cross-checked 8x8 trials, 0 disagreements. 8x8 row equals the earlier census result (280 of 3,712: corner 224, edge 56, interior 0). Boards other than 8x8 are judged by the pure-Python solver alone. Descriptive only; trials of one duel are not independent. |
| Board size, third case (sampled): the 847 duels found in a sample of 4x4 with 2 extra pieces, placed on empty boards from 6x6 to 12x12. Corner offsets keep 1,048 survivors from 7x7 up (262 per offset, 30.9%; 1,082 on 6x6). Interior offsets keep a flat rate of about 1.1% on every board from 7x7 up (1.2% on 6x6): survivors per interior offset are 10.0, 9.5, 9.3, 9.2, 9.2 and 9.1 on 6x6, 7x7, 8x8, 9x9, 10x10 and 12x12, so each added interior offset adds about 9.1. On 6x6 the single interior offset has a margin of 1 square on every side and survives at the same rate as interior offsets with margins up to 6 squares. Edge offsets: per-offset survivors fall slowly (100.8 to 74.0), and each 4 added edge offsets add about 272 to 275 survivors (about 68 to 69 each). So with 2 extra pieces the interior rate does not depend on the margin, and the earlier idea that about 3 empty squares of margin are needed is not supported (this supersedes the last sentence of the 4x4, 1-extra-piece board-size row, which had that as untested). With 1 extra piece, interior survival is 0 at every margin. One seed (3, fixed before the run); trials of one duel are not independent; pawnless; descriptive only. | B (pure-Python solver off 8x8) | Run on Ian's machine (2845850, mini\_worlds/embed\_boards\_4x4\_k2\_sample, boards 6x6 to 10x10 and 12x12; 11x11 not run): 200,000 raw positions sampled, 54,949 legal, 847 duels; gate passed; the pure-Python solver agrees with the project oracle on 2,118 cross-checked 8x8 trials, 0 disagreements. 8x8 row: corner 31.0%, edge 9.6%, interior 1.1%, in line with the exact run (30.9 / 9.3 / 0.9) and the earlier sample (31.0 / 9.5 / 0.5). Boards other than 8x8 are judged by the pure-Python solver alone. |

These results hold for pawnless positions only. They do not transfer to the pawn-bearing real corpus, where the corner-window test was too underpowered to show either a gradient or its absence.

## Corrected and withdrawn claims

Seven earlier statements were wrong or unsupported; each is corrected here so no paper repeats it.

| Earlier statement | Status | Correction |
| --- | --- | --- |
| "Walls are load-bearing" in the real corpus (relayed summary of the v0.1 run). | Withdrawn | Window class was confounded with king location, so v0.1 cannot show it. Supported only in the pawnless embedding results. |
| The edge survival series ran w=5, 6, 7. | Corrected | It ran w=4, 5, 6. Labels had been shifted by one. |
| Corner windows outnumber edge windows at small w. | False | At w=5 there are 8 edge windows against 4 corner windows. Corner windows dominate at w=7 only because no other class exists there. |
| Key invariance was 8 of 8. | Corrected | 9 of 9, and the windows are nested cuts of 3 positions, so effective n is about 3. |
| Up to 12 of 19 pieces were deleted in surviving windows. | Corrected | The maximum was 11 (lp-1); lp-0 deleted only 5 a-file pawns. |
| v0.2's pooled survival table as a corner, edge, interior gradient. | Withdrawn | It included guaranteed identity placements and double-counted mirrors; see the corner-window section. |
| "43 certified positions" and "the transfer test has not been done." | Withdrawn | The 43 had no local file and is retired. The transfer test was already part of the mini-world census and has now been run on Ian's machine for two cases. |
| Post-hoc re-tally v1 (058c6a9, script c4459c38...e6f2), table 3C and its "distinct cores" count. | Withdrawn for multi-core positions | It keyed cores by the lowest position id, which merged the several cores of one position. Found by independent recomputation, fixed in posthoc\_v02\_retally\_v2.py (70a06d5). On the 41 run 3C changes from 8/21, 9/19, 4/9 to 9/24, 12/22, 5/12; 3A and 3B were unaffected; the 28-run tables reproduce exactly. The untracked v1 output folder for the 41 run is not committed. |

## Not claimed or still open

No claim is made about whether real players fall for these positions, because no human data exists yet.

- **Human-trap calibration.** Certification proves the logical structure: a shorter mate exists and a longer familiar line is available. It does not show that people choose the familiar line. Any paper for psychologists must present the positions as stimulus candidates only.
- **Wall dependence in pawn-bearing positions.** Still untestable after the 41-position run: only 2 of 11 pawn-bearing cores survive any translation. v0.2 on the combined 41 positions (5340f6b) raised the pawn-bearing count from about 3 to 11 cores, but not enough to test the question.
- **4x4 with 2 extra pieces on Ian's machine.** Done on Ian's machine, both as a sample (e634acc) and exactly (82e0210). The exact run reproduces 30.9%, 9.3%, 0.9%.
- **Mini-world results beyond 3 extra pieces and beyond 8x8.** Only a sample of 4x4 with 3 extra pieces (854a5e4) has been run on Ian's machine; nothing with more pieces, on 5x5 with 2 or more, or on boards larger than 8x8.
- **Two-engine certification of the other E-u1 survivors.** About 341 survivors were judged at the Python-only tier; the capped two-engine pass has been run on a sample of 8 only.
- **Cause of the emptied recovered\_records.json.** Cause not identified. The commit history was reproduced on Ian's machine (tier B): e37795d added the file, 2ec0257 ("Erratum and byte-normalization") deleted all 2,223 lines, and b9a4d1b restored it. Lumo also reports a clean reflog for that window, no project .py script opening the file for writing, and a live mtime equal to the restore time (tier D, outputs not seen by Claude). Those checks cover only git and the project's Python scripts, so "environmental" is an inference, not a finding. The file was restored and re-verified.
- **Sensitivity to the predicate.** Every result here uses one definition of a duel. Other readings of loud and quiet moves have not been tested.
- **The adjudicator's own definition of PASS.** Reviewed (v0.1.2, read from a terminal printout; on Ian's machine the file on disk (hash 3f56a1ac...3cea) is unmodified from commit c676d0f, per git status and git log. The printout itself was not hashed, so the review is of what was printed). Its PASS requires: White to move and not in check; no mate-in-1 root; the set of roots that force mate in 2 equals exactly the claimed quiet keys, each non-checking and non-capturing, so no loud mate-in-2 root can pass; the primary quiet key forces mate in exactly 2 with every legal reply logged and each answered by a legal checkmate; every claimed slower key is a check forcing mate in exactly 3, with a recorded line that replays to mate. That matches the strict predicate clause by clause, and is stricter where it also demands exhaustive logged defences. Budget overruns give UNPROVEN, and any exception gives FAIL. Not reviewed: oracle.Solver.len\_after itself. The adjudicator and corner\_window both rely on it, so their agreement is not by itself an independent check of the solver. On the 41 corpus positions that gap is now covered by an independent solver (3c64d61); oracle.py is still unreviewed, and tier A still needs the two-engine pass. The comparison of its root and node counts with Base44's is informational only.

## Source index

Every tier A and B claim above traces to one of these commits in iankubath-cell/einstellung-chess, listed newest first.

| Commit | What it holds |
| --- | --- |
| 2b62e3c | claimed\_keys\_check.py v1.1 and its run on the library-3 trio, 3 of 3 PASS (mini\_worlds/claimed\_keys\_check\_trio\_v11) |
| d5c1584 | adapt\_base44\_export.py and the banked adjudicator run on the Base44 corpus export, 5 of 8 records (docs/corpus/adjudication\_base44\_export\_5of8) |
| 2845850 | embed\_boards.py sampled run for 4x4 with 2 extra pieces on boards 6x6 to 12x12, on Ian's machine (mini\_worlds/embed\_boards\_4x4\_k2\_sample) |
| b58f1c7 | embed\_boards.py run for 5x5 with 1 extra piece on boards 6x6 to 12x12, on Ian's machine (mini\_worlds/embed\_boards\_5x5\_k1) |
| 7e3f058 | embed\_boards.py and its run for 4x4 with 1 extra piece on boards 5x5 to 12x12, on Ian's machine |
| 854a5e4 | embed\_census.py sampled run, 4x4 with 3 extra pieces, on Ian's machine (mini\_worlds/embed\_4x4\_k3\_sample) |
| 3c64d61 | corpus\_solver\_check.py and its output on the 41 corpus positions (independent pawn-capable solver versus the project oracle) |
| 82e0210 | embed\_census.py exact run, 4x4 with 2 extra pieces, on Ian's machine (mini\_worlds/embed\_4x4\_k2\_exact) |
| 70a06d5 | posthoc\_v02\_retally\_v2.py (fixes the table 3C core grouping; adds pawnless and pawn-bearing tables) and its outputs on the 28 and 41 runs |
| e634acc | embed\_census.py sampled run, 4x4 with 2 extra pieces, on Ian's machine |
| 5340f6b | corner\_window v0.2 on the combined 41 positions, with duels\_combined41.json |
| 11b11c9 | embed\_census.py and the 4x4 k=1 and 5x5 k=1 embedding runs |
| 058c6a9 | Post-hoc re-tally script and output for v0.2 on the 28 records |
| bfab5b4 | corner\_window v0.2 on the 28 recovered records, with duels\_recovered28.json |
| 5d1349d | engine\_timeout=300 forwarded to the judge call; capped dry-run 8 of 8 two-engine PASS |
| b9a4d1b | recovered\_records.json restored byte-identical; 28 of 28 re-adjudicated PASS |
| 4851a2e | corner\_window v0.2 on the 3 positions |
| 2ec0257 | Committed recovered\_records.json while it was empty on disk |
| e37795d | Overnight batch, estimation archive, recovered legacy corpus; corner\_window\_v02.py first committed |
| d6b51d1 | .gitattributes: -text on checksummed output folders |
| f1d6031 | corner\_window v0.1 script and n=3 outputs |
| b5da108 | probe\_search.py and probe\_replay.py (the engine stall probes) |
| c676d0f | adjudicate\_base44.py v0.1.2, banked with the light pool, constructed counterexamples and the FEN index (per the commit message) |

File hashes are SHA-256 as installed on Ian's machine (CRLF, no final newline, as saved from Notepad), shown as first 8 and last 4 characters; the full values are in each output folder's run\_provenance.json.

| File | Hash |
| --- | --- |
| oracle.py v0.4 | c89dbbaf...ec36 |
| composer.py v0.3 | 0f4acc88...12e7 |
| corner\_window\_v02.py | 6d391dce...2b4d |
| posthoc\_v02\_retally.py | c4459c38...e6f2 |
| embed\_census.py | 42271874...affa |
| per\_placement.csv (28 records) | 62c6425b...ea86 |
| posthoc\_v02\_retally\_v2.py | a0559809...203e |
| per\_placement.csv (41 positions) | 1e78ef91...9ec3 |
| adjudicate\_base44.py v0.1.2 | 3f56a1ac...3cea |
| corpus\_solver\_check.py | 5377e811...36b5 (as pasted, CRLF, no final newline) |
| embed\_boards.py | d5eae102...dcfb (as pasted, CRLF, no final newline) |
| adapt\_base44\_export.py v1.0 | 535ea2d2...71cd (as pasted, CRLF, no final newline) |
| claimed\_keys\_check.py v1.1 | 3601138d...4675 (as pasted, CRLF, no final newline) |
