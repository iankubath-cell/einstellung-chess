PRE-REGISTRATION AMENDMENT — Duel Study, version duel-study/1.0.1
Registered 2026-12-07. Amends duel-study/1.0.0 (registered 2026-11-27).

The 1.0.0 document is unchanged and remains published beside this amendment. Where the two differ, this amendment governs sessions collected from its registration date onward.

1. SCOPE AND FREEZE. This amendment is frozen when its document hash is written to the registration record. A session is analysed under 1.0.1 only if its record cites this version and this hash. Sessions already collected under 1.0.0 are analysed under 1.0.0 and are unaffected.

2. SESSIONS COLLECTED BEFORE THIS AMENDMENT. Two records exist from 2026-12-05: 6b13f21b53b1ad789ba6d8cc (11:14 UTC) and 6b1408dd0a891240231f4e52 (12:51 UTC). Both are excluded from every 1.0.1 analysis, by database record id and by the session identifier each carries. The human attribution of both runs is unresolved: the instrument records no identity and no route, so neither record establishes who completed it. This amendment does not assert that either run was operator activity, and does not assert that either reached the explanation page, because a record is written at the debrief and the later step is not logged.

3. WARM-UPS: FUNCTIONAL CRITERIA, ASYMMETRY MEASURED. Warm-ups are judged by function rather than by numeric parity between arms. The requested move type is the phenomenon under study, so the two arms cannot be matched on difficulty without removing the manipulation. Per-arm completion, time to first move, total time and attempts are recorded and reported; cumulative warm-up time is carried as a descriptive covariate. The 90-second limit per warm-up is declared here: it is an operational setting and was not stated in the 1.0.0 document. In the two excluded blind sessions, F04 reached that limit in both runs (90,160 ms and 90,181 ms; first moves at about 60 s and 39 s). F04 is retained as an honest observation of quiet-move difficulty and is declared rather than left unexamined.

4. CALIBRATION. Calibration positions are timed and unmarked, identical for both conditions, and used to describe the sample. They never exclude a participant and are not used to bin or stratify skill in the 1.0.1 analysis. This supersedes exclusion rule 4 of 1.0.0.

5. COMPLETION AND DROPOUT. A session is complete when the participant reaches the debrief, which is where the record is written. A session abandoned before the debrief writes nothing, so the log reports completed sessions only. No abandonment rate is inferred from the log, and no record is written for a session that stops early.

6. C07 TERMINAL STATE. C07 (7k/1Q2K3/5N2/8/6n1/8/4n2B/7R w) re-checked at 1.0.1: after the quiet key Kf8 every legal defence has at least one mating reply, and no defence produces stalemate. C07 is retained. From this amendment a critical whose quiet key allows a defence ending in stalemate rather than mate is excluded before collection, and a game that ends without checkmate is recorded as not solved.

7. PARTICIPANT FEEDBACK. A rejected warm-up attempt is answered with an arm-neutral message that makes no claim about the fastest mate: "That is not the intended solution. The position is reset and the clock keeps running." Critical positions give no feedback of any kind.

8. ACCESS VERIFICATION MARKER. Every successful access-code verification writes a server-side marker: UTC timestamp, the matched tier (participant or researcher), and a short keyed fingerprint of the matched configured code. The submitted code, the configured code, and any unkeyed hash of either are never stored. The marker is admin-readable and records no participant identity.

9. RECRUITMENT CLOSED BY DEFAULT. The recruitment gate is closed unless a release has been recorded. Opening recruitment requires a dated release record confirming, in one checklist, that the registration is frozen and hashed, that the stimulus manifest matches, and that the participant route is publicly reachable at the study address. The platform visibility setting and the recruitment flag are separate systems: the release verifies both and claims no atomicity. Closing recruitment is a single recorded action and needs no checklist. The participant study and study methods are not listed on the site's home page. Participants reach /study only via a direct link provided to them; the home page serves as a public overview of the puzzle sets and research tools and carries no study invitation.

10. INSTRUMENT CORRECTIONS. The stimulus manifest comments are corrected. P01 and F01 are different boards, with 13 and 12 pieces; P02 to P04 and F02 to F04 are the same boards asking for opposite solutions. No claim of matched material across the warm-up sets is made.

11. SESSION TIMING. Duration is computed from the runtime start stamped at consent and the runtime end stamped at the debrief, and both are written with the record.

12. UNRESOLVED PROVENANCE. The platform provides no field-level revision history. Whether the recruitment flag was open when the 1.0.0 record was created (2026-11-27 20:21:55 UTC) or set during its update at 20:58:31 the same evening is not recoverable, and the timing of the app visibility change on 2026-12-05 is likewise not recoverable. Both are recorded as unresolved rather than inferred. The response is prospective: the flag is closed by default and every opening is recorded.

13. ANALYSIS. The 1.0.0 analysis plan stands. Warm-up measures are added as descriptive covariates and no new hypothesis test is introduced.

EXCLUSION RULES (1.0.1).
  1. Sessions collected before 1.0.1 are excluded from the 1.0.1 analysis by database record id and by the session identifier each carries.
  2. A session that did not reach the debrief writes no record at all, so the log contains completed sessions only and no abandonment rate is estimated from it.
  3. A critical puzzle flagged for a tab blur longer than 5 seconds is retained but marked, so it can be re-analysed with and without flagged positions.
  4. Calibration is used only to describe the sample. It never excludes a participant.
  5. No participant is excluded for performance, and no position is dropped for its result.

ANALYSIS PLAN (1.0.1).
  1. Analysis runs outside this app on the exported session JSON, under the terms written here.
  2. Primary: proportion of critical duels whose first move is the quiet key, by condition, with the per-session distribution reported alongside the pooled rate.
  3. Secondary: the same proportion split by anatomy tag, comparing the priming effect between attack-key and zone-coverage duels.
  4. Time to first move is reported as a secondary descriptive measure, not as a hypothesis test.
  5. Flagged (tab-blur) positions are reported both included and excluded.
  6. No p-values, no significance claims and no effect sizes are produced by this app. It records raw measurements only.
  7. Warm-up measures are reported per arm and per position, and cumulative warm-up time is carried as a descriptive covariate of the criticals analysis. Equal warm-up metrics between arms are not required and are not claimed.

FREEZE. This amendment is frozen when its document hash is written to the registration record, before any session is collected under it.