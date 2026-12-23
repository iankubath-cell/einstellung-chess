# Pre-registration — Duel Study, version duel-study/1.0.0

> **Provenance.** Verbatim copy of the registered pre-registration text, retrieved from the
> Base44 stored-document record on 2026-12-23. Version `duel-study/1.0.0`, registered
> 2026-11-27, frozen before data collection. Body unedited. Amendment `duel-study/1.0.1`
> is in preparation and is not recorded here.
>
> Cited by `README.md`: "registration `duel-study/1.0.0`, frozen 2026-11-27; amendment
> `duel-study/1.0.1` in preparation".

---

PRE-REGISTRATION — Duel Study, version duel-study/1.0.0
Registered 2026-11-27. Frozen before any data collection.

QUESTION. Does primed exposure to a familiar checking pattern make solvers miss the quiet winning move in positions that contain both a quiet forced mate and a slower checking forced mate?

DESIGN. Two between-subjects conditions, assigned at entry. Blind: neutral warm-ups with quiet-move solutions. Primed: warm-ups whose solutions are checking sequences in the same pattern family as the critical duels’ loud lines. Both conditions then face the identical critical duels.

STIMULI. Critical duels come only from certified proof records — exhaustively enumerated library duels and verified research-log records — never hand-entered. Each stimulus is validated at load against its source and refused if its FEN, quiet key or loud key disagrees.

PRIMARY OUTCOME. Per critical duel: the first move chosen, machine-classified as quiet key, loud check, or other, and the time from position display to first move in milliseconds.

SECONDARY HYPOTHESIS. Priming effects should differ by key anatomy: attack-key duels (the key seizes material or aims at the king) versus zone-coverage keys (square-closing geometry, including king walks). Each critical stimulus carries its anatomy tag from the corpus, and the analysis compares the priming effect between tags.

OPERATIONALIZATION. In this study, “familiarity” means primed exposure plus salient move geometry (checks and captures). That is an operationalization of the 2008 two-solution paradigm, tested here rather than assumed identical to it.

PREDICTION. Direction: primed participants are expected to produce fewer quiet-key first moves on the critical duels than blind participants, and the reduction is expected to be larger on attack-key duels than on zone-coverage duels.

RANDOMIZATION. Simple randomization at entry, drawn from the browser’s cryptographic generator, one draw per session. No blocking, no stratification, no replacement.

EXCLUSION RULES.
  1. Pilot sessions are never written to the research log and are never analysed.
  2. A session that did not reach the debrief is recorded as incomplete and is not pooled with completed sessions.
  3. A critical puzzle flagged for a tab blur longer than 5 seconds is retained but marked, so it can be re-analysed with and without flagged positions.
  4. Calibration is used only to bin skill. It never excludes a participant.
  5. No participant is excluded for performance, and no position is dropped for its result.

ANALYSIS PLAN.
  1. Analysis runs outside this app on the exported session JSON, under the terms written here.
  2. Primary: proportion of critical duels whose first move is the quiet key, by condition, with the per-session distribution reported alongside the pooled rate.
  3. Secondary: the same proportion split by anatomy tag, comparing the priming effect between attack-key and zone-coverage duels.
  4. Time to first move is reported as a secondary descriptive measure, not as a hypothesis test.
  5. Flagged (tab-blur) positions are reported both included and excluded.
  6. No p-values, no significance claims and no effect sizes are produced by this app. It records raw measurements only.

SESSION STRUCTURE. Consent, chess-background questionnaire, two timed calibration puzzles, condition assignment, warm-up phase, critical phase, debrief. The debrief reveals the quiet keys and directs participants to a separate explanation page describing the tested effect, hypotheses, and the originating publication (DOI-linked). One active attempt per position; retraction is disabled and the move history is the data.

DATA. One anonymous record per session. No account, no email address and no name is collected. Session identifier only.

FREEZE. This document cannot be edited after the first participant completes the study. The app displays the registration date above.
