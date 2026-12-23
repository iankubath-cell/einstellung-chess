\# Base-rate pilot: prediction record



| Month | Predictions recorded in | Before data? | Score |

|---|---|---|---|

| 2025-06 | Claude lane conversation (written before run; quoted in commit 12dd430) | Yes, transcript-attested | 3/3 held |

| 2025-03 | Lumo lane conversation, before the run (block as quoted below) | Yes, transcript-attested | 7/7 held |

| 2025-02 | Lumo lane conversation, before the first attempt (block below) | Yes, transcript-attested | 8/8 held; D16 held out for engine arbitration |



| 2025-04 | Registered block, committed as 66b0eda at 2026-12-10 11:22:22 UTC, before the run (~11:49 UTC) | Yes, file-attested | 9/9 held. Strata scored from base_rate_pilot_2025-04_2000g/findings.md: 97.9% at ≤16 pieces, 0 at ≥25 (cl. 3); none before ply 41, 97.9% at ply 61+ (cl. 4); low-material bands combined 357.9 per 100k, within 350–700 (cl. 5); games-with-one 43 of 2,000, within 35–55 (cl. 2) |



Caveat stated openly: the blocks above were recorded in conversation transcripts, not in

pre-committed files. Transcript order is the evidence; the transcription below was made after

the runs, from the unedited conversation record. Months 5-6 are pre-registered by committed

file before the run (procedure: commit this file, then launch the run).



\## Pre-registered predictions for month 5, written BEFORE any run



1\. Overall rate 35-55 duels per 100k eligible positions (pooled prior: 44.7)

2\. Per-game rate 0.02-0.04; between 35 and 55 games of 2,000 contain at least one duel

3\. At least 90% of duels at 16 or fewer pieces; at most 1 with 25 or more

4\. Zero duels before ply 21; at least 90% at ply 61+

5\. The <=6 and 7-10 piece bands combined land between 350 and 700 per 100k

6\. Time-control differences are not predicted (withdrawn after failing to replicate)

7\. Validation disagreements: 0; unknowns: 0

8\. At most 1 duel carries castling rights; any castling find is held out for engine

&#x20;  arbitration before it counts, per the D19/D16 procedure

9\. Same block governs month 6 (any month after 5) unless amended by a later commit

&#x20;  before its run.



If any miss, that matters more than the ones that hold.

