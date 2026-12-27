\# Pre-registration: H1-8x8 — small-board S-duels embedded on an 8x8 board



Date: 2026-12-27. Written in the Lumo lane (Claude paused) before any run.

To be folded into docs/CLAIMS\_LEDGER.md by Claude in a later revision.



\## Question



H1 found stalemate-variant duels (S-duels) on small boards: 168 (4x4 k=1), 452

(5x5 k=1), 3,224 (4x4 k=2). Do they survive when the same positions are placed on a

full 8x8 board, and if so where? S-duels and strict duels are disjoint by definition

(S-duel clause 4 is the negation of strict clause 4), so the pawnless strict duels of

the base-rate pilot are not a pool for this question.



\## Inputs



\- Pool A: mini\_worlds/h1\_sdual\_4x4\_k1/s\_duels.txt, 168 lines,

&#x20; SHA-256 2fc9908e984dfc2e863c8b89207961563188f1b14f1b98e6e021f436df9f13d0

&#x20; (committed 9fe2fe4).

\- Pool B: mini\_worlds/h1\_sdual\_5x5\_k1/s\_duels.txt, 452 lines,

&#x20; SHA-256 f19b5390960055c60c09b665ba84689362a1afdaff62e2fbb6f493909aa78869

&#x20; (committed 9fe2fe4).



\## Definition



For each S-duel in a pool, place its whole piece set at every offset on an empty

8x8 board (pool A: offsets dr, df in 0..4, 25 offsets; pool B: 0..3, 16 offsets),

White to move, no pawns, no castling. Judge each placed position with the H1 judge,

stalemate\_variant\_scan.judge(b, 8) (v1.1, SHA-256 9723e1594240b674265134492d11cfb4dc68f8da25558f519e0a389afab04463):

the same S-duel definition (clauses 1-5) used in H1, only the board size changes.



Pool A trials: 168 x 25 = 4,200. Pool B trials: 452 x 16 = 7,232.

A trial is a survivor if judge returns sduel true. The strict verdict it also

returns is used only for the gate against project oracle.py v0.4

(SHA-256 c89dbbaf...ec36), which cannot judge stalemate.



Offset classes as in the board-size runs: corner = block touches two walls, edge =

one, interior = none.



\## Predictions



\- E1: at least one S-duel survives on the 8x8 board, in pool A or pool B (refuted

&#x20; only if zero survivors in both pools).

\- E2: no survivor at an interior offset in either pool.

\- E3: every survivor occurs at a corner offset.

\- E4: the gate passes: on every cross-checked 8x8 trial the scan's strict verdict

&#x20; equals the project oracle's (0 disagreements), and the scan's stalemate recursion

&#x20; matches a python-chess recursion on a batch of random 8x8 positions.



E2 and E3 hold vacuously if E1 is refuted; that is recorded, not counted as support.

Anything else is post-hoc and descriptive, including per-offset counts, whether a

survivor's stalemating checking root is the same move as on the small board, and any

comparison with the strict-duel embedding rates.



\## Procedure



Script sduel\_embed.py v1.0, SHA-256 recorded by certutil before the run; both list

hashes checked by the script; oracle cross-check and python-chess stalemate check as

E4; output in a new folder mini\_worlds/sduel\_embed\_8x8 with its own SHA256SUMS.txt.



\## Tier note



Pure-Python only: the project oracle cannot judge stalemate, so the S-duel verdicts

rest on the scan's solver alone (one implementation). The strict clause is

cross-checked against the oracle. No engine.

