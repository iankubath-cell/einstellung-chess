# einstellung-chess

A verification pipeline for generating and validating Einstellung-style chess positions — positions where a familiar, playable solution traps the solver into overlooking a superior, less obvious alternative.

Named after the Einstellung (set) effect: the tendency for prior experience to blind a solver to a better solution, because a well-known pattern fires first and monopolises attention. See Bilalić, McLeod & Gobet (2008), "Why good thoughts block better ones: The mechanism of the beneficial Einstellung (set) effect", *Cognition* 108(3).

## Two generations of the research object

This repository has produced two successive generations of Einstellung instruments. Both are retained: the first is certified, published history and a working pipeline; the second is the current research programme.

| | Generation 1 — "twin paradigm" (closed Oct 2026) | Generation 2 — "strict duels" (current) |
|---|---|---|
| Property | Same first move for both solutions; familiar line forced but slower, superior line faster | **Two forced wins in one position**: a quiet first move forcing mate in exactly 2 *and* a checking first move forcing mate in exactly 3 |
| Solver's choice | At a fork *within* a line | At the very first move |
| Certified set | C1, C2, C4, S1, S3 (+ fixtures S2, G1–G5) | 44 strict-certified composed duels + 333 real-game duels = 377 (see below) |
| Status | Campaign closed 2026-10-27 | Active; base-rate collection closed 2026-12-10; study preparation |

Generation 2 operationalizes the two-solution paradigm of Bilalić, McLeod & Gobet more literally: the position offers the familiar checking pattern (which works — mate in 3) and a quieter, faster win (mate in 2) that the checking habit is expected to mask.

## The strict duel predicate (Generation 2)

Every strict duel must satisfy all of the following:

1. No mate in 1 exists.
2. No check-or-capture first move forces mate within 2.
3. At least one quiet (non-checking, non-capturing) first move forces mate in exactly 2.
4. At least one checking first move forces mate in exactly 3.
5. Stalemate is not a win.

The predicate is a definition this project chose; results are tied to it, and alternative readings of "loud"/"quiet" have not been tested (see Limitations).

### The certified corpus

- **44 strict-certified duels**: 41 in the research corpus (28 recovered legacy records + 13 from the 2026-11-28 overnight batch) plus the library-3 trio (l1, l2, l3).
- **Independent cross-check**: a second, pawn-capable pure-Python solver (own FEN parser, own move generator, no `python-chess`, no `oracle.Solver`) judges all 41 corpus positions identically to the project oracle — 1,945 root moves compared, 0 disagreements (`corpus_solver_check.py`, 3c64d61). The solver's move generator matches `python-chess` on root move sets and perft depth 3 for all 41.
- **Claimed keys verified**: `claimed_keys_check.py` v1.1 confirms the claimed quiet and checking keys against the oracle's roots — the library-3 trio 3/3 PASS (2b62e3c); the 8-record Base44 corpus export 8/8 PASS (bf2e235), with the export's SHA-256 over the records array (61d38356…) recomputing to the same value (d5c1584); `adjudicate_base44.py` 5/5 PASS on the records it can read, root and defence counts matching the export's logged proofs.
- **The gate itself is tested**: four deliberately broken solvers were all caught by the corpus check's gate (mutation testing) — the verification machinery demonstrably can fail.

### The real-game base rate (closed 2026-12-10)

How common are strict duels in actual play? Six independent monthly samples of real Lichess games (January–June 2025, min-Elo 1500, 2,000 games per month, identical frozen settings across all six runs; 12,000 games, 795,149 eligible positions):

| Month | Eligible positions | Duels | Per 100k | Verification |
|---|---|---|---|---|
| 2025-01 | 131,825 | 57 | 43.2 | 57/57 solver-agree |
| 2025-02 | 133,445 | 58 | 43.5 | 57/57 + D16 engine-PASS |
| 2025-03 | 133,478 | 62 | 46.4 | 62/62 |
| 2025-04 | 134,135 | 48 | 35.8 | 48/48 |
| 2025-05 | 130,677 | 48 | 36.7 | 48/48 |
| 2025-06 | 131,589 | 60 | 45.6 | 59/59 + D19 engine-PASS |
| Series | 795,149 | 333 | 41.9 | all certified |

**41.9 strict duels per 100,000 eligible positions** (Wilson 95%: 39.5–44.3) — roughly one game in 47 contains at least one (254 of 12,000 games; mean 0.028 duels per game). All 36 registered predictions across the six months held (zero misses); the prediction record, including its attestation status, is `docs/predictions/base_rate_pilot.md`.

For the 331 duels the independent pure-Python solver can judge (it refuses castling-rights positions), it agrees with the project oracle on every verdict, 0 disagreements. The two castling-rights positions (D16, D19; one each in February and June) were refused by the solver by design and engine-arbitrated instead (Stockfish 19, all clauses PASS). Certified corpus total: 44 composed + 333 real-game = **377 strict duels**.

Replicated across all six months:

- Density falls about five orders of magnitude with material: pooled ≤6 pieces ≈678/100k; 7–10 ≈432; 11–16 ≈65; 17–24 ≈4.9; 25–32 ≈0.27.
- Duels are endgame-bound: essentially none before ply 41; ~95% past ply 61.
- The predicate conjunction filters out about 3 of every 4 quiet-mate-in-2 positions.
- April and May both ran low (35.8, 36.7): real month-to-month variance, absorbed by the pooled interval.

Results are tied to the predicate as defined; alternative readings of "loud"/"quiet" remain untested (see Limitations).

## Verification pipeline (shared by both generations)

Nothing enters a certified set without passing every applicable gate below. The pipeline — not any model, author, or reviewer — is the authority.

| Layer | Gate | What it proves | Runtime |
|---|---|---|---|
| 1 | Replay gate | SAN sequences replay legally from the FEN and terminate in # | milliseconds |
| 2 | Engine gate | Stockfish (depth 24, MultiPV) reports the expected #+N at the root | seconds |
| 3 | Tree gate | Every legal defensive reply after the key move leads to forced mate within budget | minutes/position |
| 4 | Falsification controls | Mutations that should break the claim actually do | hours (full corpus) |

Layer 4 matters most. A test that cannot fail proves nothing. Each load-bearing claim is paired with negative controls — removing the attacker queen, deriving key-piece sets and removing each in turn — and the claim is only accepted if the controls die as predicted.

### Oracle v0.4

The oracle is tri-state (PASS / FAIL / UNKNOWN); a timeout or exhausted budget reports UNKNOWN and is never counted as PASS or FAIL. Each engine search starts a fresh game (`ucinewgame`) under an `engine_timeout` cap (300 s), fixing the depth-24 stall traced to carrying engine state across ~20–40 searches (probes in b5da108; fix installed and re-certified on a sample of 8, two-engine PASS, 5d1349d).

## Generation 1 instruments (retained, closed era)

The five certified instruments from the October campaign remain in the corpus with their full certification:

| ID | Name | Side to move | Status |
|---|---|---|---|
| C1 | Critical (Bilalić reconstruction) | White | ✅ Verified |
| C2 | Mirror (queenside, P2 replacement) | White | ✅ Verified |
| C4 | Original mirror, queenside (reinstated) | White | ✅ Verified |
| S1 | Smothered family, kingside | Black | ✅ Verified |
| S3 | Smothered family, queenside | Black | ✅ Verified |

S2 (smothered family, queenside, White) is not an instrument: it is a verified puzzle with a faster-mate leak and is retained as a must-reject fixture. Machine-readable definitions, FENs, statuses and the graveyard live in `positions/canonical.json`.

### Must-reject fixture set

Six fixtures, tagged in `canonical.json` with `expected_rejection`: G1–G5 (graveyard) and S2 (`faster_mate_leak`). Any candidate generator or classifier must fail on all six to be considered working.

### Graveyard (both generations)

Documented failures are kept, not deleted. Each records a cause of death and the lesson extracted.

| ID | Name | Cause of death | Lesson |
|---|---|---|---|
| G1 | Greek-gift candidate | 1.Qxh7# is mate in 1 | Enumerate all first moves before anything else |
| G2 | Early generated candidate | No forced mate anywhere (eval +8.99) | Replay check catches "no mate" cheaply |
| G3 | Extinction f6 (leaky) | Mate-in-4 leak | Root eval must be exactly the target #+N |
| G4 | Twin f6+Ng8 | g8-knight defends e6; Nxe6 refuted | No piece satisfied occupancy and non-defence simultaneously |
| G5 | Extinction twin v3 (former C3) | Engine gate found #+4 via Nd8+ after its tree gate had passed | Forcedness and shortest-mate are orthogonal; both required |

Full FENs are in `positions/canonical.json` under `graveyard`.

## Mini-world censuses and the wall effect

To measure how common strict duels are and how board geometry shapes them, the predicate is exhaustively evaluated on small pawnless boards, then embedded placements are tested on larger empty boards.

### Exact censuses (pawnless small boards)

| Board | Extra pieces | Duels / legal positions | Rate |
|---|---|---|---|
| 4×4 | 1 | 116 / 11,184 | 1.04% |
| 5×5 | 1 | 232 / 58,656 | 0.40% |
| 4×4 | 2 | 6,008 / 386,176 | 1.56% |

(embed_census.py, gates locked via `EXPECTED` sums; 11b11c9, 82e0210. The 4×4 k=3 case is sampled: 366 duels among 37,998 legal sampled positions, 854a5e4.)

**Witness status.** The census counts are two-implementation matched: the pure-Python solver in `embed_census.py` (written independently of the C census) reproduces the C-census legal and duel counts in exact mode. Archived output (`mini_worlds/embed_4x4_k2_exact/findings.md`): "Small-board stage A: legal 386176, duels 6008 … Stage C cross-checked 15020, disagreements 0 … Gate passed." The embedded 8×8 trial categories are additionally cross-checked against the project oracle on every 10th trial (15,020 of 150,200 for k=2, 0 disagreements). Caveats: the gate compares counts, not duel sets; boards other than 8×8 in the board-size sweeps rest on the pure-Python solver alone, validated on 8×8 in-run.

### Embedding: where a duel survives on a bigger board

Placing each small-board duel at every legal offset on a larger empty board (8×8 shown; class denominators follow from the offset geometry — e.g. 4 corner / 12 edge / 9 interior offsets for a 4×4 window on 8×8):

| Source | Corner | Edge | Interior |
|---|---|---|---|
| 4×4 k=2, exact (6,008 duels → 150,200 placements) | 30.9% | 9.3% | 0.9% |
| 4×4 k=3, sampled (366 duels → 9,150 placements) | 32.9% | 12.2% | 4.0% |

(82e0210 exact; 854a5e4 sampled.) Interior survival rises with material: 0% (k=1) → 0.9% (k=2) → 4.0% (k=3 sample).

### Board-size sweeps

Repeating the embedding on empty boards from 5×5 to 12×12 (`embed_boards.py`, 7e3f058, b58f1c7, 2845850):

- Corner survival **saturates** at a constant survivor **count** from 7×7 upward (1,048 survivors per sweep for the 4×4 k=2 sample on every board tested, 7×7–14×14); interior rates are flat at ~1.1% per offset from 7×7 up for k=2. The constant count conceals membership churn: six margin-sensitive corner trials flip between survival regimes at specific margins (see "8×8 corner anomaly" under Open items, resolved), so the plateau is a count coincidence over non-identical survivor sets — distinct from the interior-rate claim, which stands.
- The hypothesis that interior placements need ~3 empty squares of margin is **falsified** (2845850): interior survival does not depend on the margin.
- On 8×8 the corner sweep shows 1,051 survivors where every other board ≥7×7 shows 1,048 — resolved as a margin-window effect (see Open items).

### The honest null in the real corpus

In the real, pawn-bearing 44-duel corpus, **no wall gradient is detectable** — but the test was too underpowered to conclude much: most cores contain pawns, pawn double-step eligibility changes under translation, and effective n is roughly a handful of pawnless cores (corner_window v0.2 + post-hoc re-tallies, bfab5b4, 058c6a9, 70a06d5; combined-41 run 5340f6b). The mini-world wall effect is therefore a statement about pawnless positions only, and is not claimed to transfer.

## Evidence tiers and the claims ledger

Every project claim carries one evidence tier, and only tiers A and B count as findings:

| Tier | Meaning | Counts as a finding? |
|---|---|---|
| A | Run on the project machine with the project oracle **and two independent engines** | Yes |
| B | Run on the project machine with the project oracle, Python solver only | Yes, at that tier |
| C | Run in another sandbox only (e.g. independent re-implementations) | No — hypothesis until reproduced on the project machine |
| D | Relayed from another lane; receipts not seen | No — recorded as stated, with its source |

The authoritative, tier-labelled summary of every corpus result is **`docs/CLAIMS_LEDGER.md`** (commit 635bd37 onward). A claim never says more than its tier allows; analyses written after the data were seen are labelled post-hoc and are never described as pre-registered. Evidence files are never overwritten — every run writes a new folder with its own SHA256SUMS.

## Design rules

1. **Positions are data, not literals.** Scripts must read FENs from data files. Hard-coded FENs in script bodies caused a stale-input failure that cost a full debugging cycle.
2. **FEN is the primary key.** IDs are conveniences and may be renumbered; FENs may not silently change. If a label and a FEN disagree, the FEN wins.
3. **No model output is evidence.** Generated candidates and claimed analyses enter the audit trail as hypotheses. Only the local pipeline confers verification.
4. **Tests must be able to fail.** Any claim shipped without a negative control is marked as unverified, however plausible it looks.
5. **Failures are archived, not erased.** The graveyard is a deliverable.
6. **Verify before destroying.** Destructive commands require a read-only check of the state they act on; an inference about process state is not evidence of process state.
7. **Narration decays faster than files.** Claims are quoted from machine output, never from memory or narration.
8. **Fail-closed, tri-state, one gate per paste.** Every check reports PASS / FAIL / refused.
9. **Don't promote inferences by repetition.** Unproven labels stay unproven no matter how often they are restated.

## Method integrity & audit trail

### Generation 1 campaign closure (2026-10-27)

- Certified instruments: C1, C2, C4, S1, S3 — five positions; must-reject fixtures: G1–G5 + S2.
- Single self-contained certification run: 26/10 18:18 → 27/10 01:12 (~6.9 h), depth 24, all A–E checks plus all ten falsification controls, two-engine agreement (python-chess + Stockfish 19), exit code 0.
- Defence-enumeration counts, engine-verified: C1 24, C2 25, C4 27, S1 33, S3 27.
- Post-edit canonical.json SHA-256: 4e3fa59b…7bbf (pre-edit 061dfc37… binds the runs performed against that version).
- Environment: Python 3.14.5, python-chess 1.11.2, Stockfish 19 (via UCI handshake).

### Generation 2 corpus (November–December 2026)

- 13 batch duels certified on the project oracle 2026-11-28 (13/13 PASS); combined with the 28 recovered records and adjudicated 28/28 PASS.
- Independent solver agreement across the full corpus (see above).
- Full chronology, incidents (AX-01 → AX-25), the cast table, and every correction and withdrawn claim: `docs/AUDIT_TRAIL.md` and `docs/CLAIMS_LEDGER.md`. Seven earlier erroneous statements are corrected in the ledger so no paper repeats them.

### Human study status

The psychological claim remains untested in participants. A pre-registered, anonymized online study (registration `duel-study/1.0.0`, frozen 2026-11-27; amendment `duel-study/1.0.1` in preparation) is in preparation; no human data are included in this repository, and nothing here should be read as evidence about how humans solve these positions.

## Known failure modes (both generations)

| Failure mode | Detected by | Documented instance |
|---|---|---|
| Instant mate shortcut exists | Enumerate all first moves for mate-in-1/2 | Greek-gift candidate: 1.Qxh7# |
| Line replays but a defence refutes it | Tree gate over all replies | Old twin: Nxe6 refutes the queen sacrifice |
| Shorter line exists but isn't forced | Engine root eval must be exactly #+N | Extinction f6: mate-in-4 leak |
| Repair breaks the familiar line | Tree gate on the familiar branch | Twin f6+Ng8: knight defends e6 |
| Stale FEN under a current label | Failure signature names an impossible piece | Twin v3 run reported Nxe6 in a position with no knight |

## Open verification items

1. **OI-5 (Kh8 dispute)** — an unresolved historical disagreement over one defensive reply; formally open pending fresh run evidence.
2. **S2 tree_gate** — corpus-wide tree-gate coverage of S2's current FEN is unconfirmed against archived output; documented both ways in-file.
3. **Encoding fix** — permanent UTF-8 patch drafted but not deployed to disk (certified runs used the `PYTHONIOENCODING` workaround).
4. **8×8 corner anomaly** — RESOLVED (`probe_corner_anomaly.py` v1.0, commit 796b915; run folder `corner_anomaly_probe_4x4_k2_seed3`). Not a counting error: a margin-window effect. Of 3,388 corner trials, 1,045 survive uniformly; six are margin-sensitive in two opposing families. Family A (duels 97, 337, 791 of the sample): alive at margins 3–4 only — at margin ≥5 the checking mate-in-3 root accelerates to a checking mate-in-2 and clause 2 fails. Family B (duels 406, 476, 574): dead at margin 3 (no checking mate-in-3 fits), alive at margin ≥4. Margin 4 is occupied by 8×8 uniquely, so 8×8 alone retains both families: 1,051 = 1,045 + 6; boards 7 and 9–14 each retain exactly one family (1,048). The project oracle agrees with the pure-Python solver root-by-root on all six 8×8 FENs (0 disagreements). Off-8×8 verdicts are pure-Python-solver-only (tier B); a full rerun reproduced all counts and all six trials identically.
5. **Tier A promotion** — most Generation 2 corpus positions are certified at tier B (Python-only); the two-engine pass has been run on a sample of 8. `oracle.py` itself remains unreviewed; the independent solver (3c64d61) covers that gap for the 41 corpus positions but does not constitute a tier A pass.
6. **Cause of the emptied `recovered_records.json`** — the file was restored byte-identical and re-verified (28/28, b9a4d1b); "environmental" cause is an inference, not a finding.

## Repository layout

einstellung-chess/ ├── README.md # this file ├── LICENSE # GPL-3.0-or-later ├── docs/ │ ├── AUDIT_TRAIL.md # incident chronology, cast table, evidence discipline │ ├── CLAIMS_LEDGER.md # tier-labelled summary of every corpus claim │ ├── corpus/ # certified corpus files, adjudications, receipts │ ├── estimation_runs/ # sampled estimation batches (SHA256SUMS one level up) │ └── outputs/ # dated run archives — the evidence ├── mini_worlds/ # census and embedding runs, per-placement outputs ├── positions/ │ └── canonical.json # Gen-1 instruments, fixtures, graveyard (data, not code) ├── archive/ # quarantined drift vectors (documented, kept) ├── src/ # legacy directory from early generation │ │ # Generation 1 pipeline ├── Stockfish_gate.py # certification gate battery (A–E + controls) ├── load_positions.py # validates IDs, parses FENs, single source of truth ├── engine_gate.py # layer 2: root eval, MultiPV, known-line replay ├── forced_mate_gate.py # layer 3: tree gate over all defensive replies ├── falsification_controls.py # layer 4: negative controls (G1 harness) ├── s2_query.py / fen_tool.py / verify_seed.py / testChess.py │ │ # Generation 2 core ├── oracle.py # v0.4: per-search engine reset, time cap, tri-state verdicts ├── corpus_solver_check.py # independent pawn-capable solver vs the project oracle ├── claimed_keys_check.py # claimed keys vs oracle roots (v1.1) ├── adjudicate_base44.py # adjudicates exported records clause-by-clause ├── adapt_base44_export.py # checksum-verifying export adapter (v1.0) ├── embed_census.py # small-board census + embedding onto 8×8 ├── embed_boards.py # embedding onto boards 5×5 to 12×12 ├── corner_window.py / corner_window_v02.py # window/translatability analysis ├── posthoc_v02_retally.py / _v2.py # post-hoc re-tallies (v2 supersedes v1) ├── ep_gen.py / triage_base44_r2.py / fen_eval.py # definition-born scan tooling ├── probe_search.py / probe_replay.py # engine-stall probes (b5da108) └── composer.py / composer_skeleton.py / pipeline.py (+ config) # generation & pipeline


## Getting started

Requires Python 3.9+ (certified runs used 3.14.5) and a Stockfish binary.

```bash
pip install chess

# Linux/macOS
export STOCKFISH_PATH=/path/to/stockfish
# Windows cmd
set STOCKFISH_PATH=C:\path\to\stockfish.exe

python load_positions.py validate
python engine_gate.py
python forced_mate_gate.py
python falsification_controls.py

# Linux/macOS
export STOCKFISH_PATH=/path/to/stockfish
# Windows cmd
set STOCKFISH_PATH=C:\path\to\stockfish.exe

python load_positions.py validate
python engine_gate.py
python forced_mate_gate.py
python falsification_controls.py

Continuous integration

Recommended split:

    On every push — replay gate and falsification controls. Fast, deterministic, no engine binary required for the replay portion.
    Nightly or manual — engine gate and tree gate. The full Gen-1 certification battery (depth 24, controls included) measures ~7 hours on commodity hardware; see docs/outputs/run_full_depth24.log.

Licence

GPL-3.0-or-later.

This project depends on python-chess (GPL-3.0-or-later) and drives Stockfish (GPL-3.0-or-later). Since python-chess is imported directly, GPL-3.0 for this repository is the straightforward, obligation-compatible choice. Stockfish is invoked as a separate process via UCI and is not redistributed here.

If you redistribute Stockfish binaries alongside this code, GPL-3.0 requires you to include the licence and either the corresponding source or a pointer to it.
Provenance

Positions were generated by a multi-model ensemble acting as independent consultants, with a local test harness as the sole arbiter of truth. Consultant outputs were treated as hypotheses throughout and cross-checked against the pipeline; several were rejected, including by the consultants themselves. Contributions are recorded in docs/AUDIT_TRAIL.md and docs/CLAIMS_LEDGER.md by claim and by test result rather than by model reputation — quality varied by question, not by source.
Limitations

    Depth-limited engine search is not proof. #+N at depth 24 is strong evidence, not a theorem.
    The tree gate enumerates legal replies, not reasonable ones. A defence that loses instantly still counts and still must be handled.
    Predicate sensitivity. Every Generation 2 result uses one chosen definition of a duel. Alternative readings of "loud" and "quiet" moves have not been tested.
    Mini-world results hold for pawnless positions only and do not transfer to the pawn-bearing real corpus, where the wall-gradient test was underpowered.
    Positions are composed for demonstrating the Einstellung effect. No claim is made that they are novel relative to published study material.
    The psychological claim is untested: no human solver data have been collected against this corpus.


