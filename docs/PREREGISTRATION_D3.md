\# Pre-registration: D3 — piece deletion from the 4x4 k=3 sampled duels



Date: 2026-12-27. Written in the Lumo lane (Claude paused) before any run.

To be folded into docs/CLAIMS\_LEDGER.md by Claude in a later revision.



\## Inputs



\- k=3 list: mini\_worlds/embed\_4x4\_k3\_sample/small\_duels.txt, 366 lines,

&#x20; SHA-256 ddce6d3d747e542e89efd8b3f86ddcddfd01fde0eef895acc51149b2164b78b3

&#x20; (from the sampled run 854a5e4, 4x4 with 3 extra pieces, seed 2).

\- k=2 list: mini\_worlds/embed\_4x4\_k2\_exact/small\_duels.txt, 6,008 lines,

&#x20; SHA-256 ef517fad...eccf (the same file used for D1).



\## Definition



For each strict duel of the k=3 list, delete each of its three non-king pieces

in turn (any colour), keep every other piece and square, White to move. That

gives 1,098 reduced positions. A reduction is inherited if it is exactly one

of the 6,008 strict duels of the k=2 census, compared by piece letters and

squares. No search is run: the k=2 file is the complete list, so membership is

the test.



The k=2 side is an exact census; the k=3 side is a sample (366 duels). Rates

are therefore sample rates, not census rates.



\## Predictions



\- D3a: N\_any >= 1 (refuted only by zero).

\- D3b: N\_any lies between 5% and 40% of 366, that is 19 to 146 (the same band

&#x20; as D2, not fitted to the D1 result).

\- D3c: the inheritance rate depends on the type of piece deleted, in the

&#x20; direction D1 showed: deleting a white queen or rook inherits in fewer than

&#x20; 5% of its occurrences; deleting a white bishop or knight inherits in more

&#x20; than 10% of its occurrences.



Anything else, including per-type counts, how many of the 6,008 k=2 duels are

reached, and any link to D1's 1,076, is post-hoc and descriptive.



\## Procedure



Script piece\_deletion\_k3.py v1.0, SHA-256 recorded by certutil before the run;

both input hashes checked by the script; output in a new folder

mini\_worlds/piece\_deletion\_k3 with its own SHA256SUMS.txt.

