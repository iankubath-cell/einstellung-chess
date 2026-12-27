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



\## Addendum 1 (2026-12-27, before any result was computed)



The pre-registered k=3 list (366 lines) was found to contain 3 duplicated lines

(same position, same tokens): 'Kc3 Nd2 Nb4 Rc4 kc1', 'Kc1 Ra1 Ba3 Bb3 kd3',

'Kc4 Na3 Qb3 kd2 na1'. This is a sampling artifact of the k=3 sampled run

(854a5e4): the list holds 363 distinct strict duels. It was found by the

script's fail-closed duplicate check, which stopped the run before any output

was written; no count or inheritance result was computed before this addendum.



Amendment: the run keeps the first occurrence of each position and drops the

three repeats, so n = 363 duels and 3 x 363 = 1,089 reduced positions. The

dropped lines are recorded in results.json (duplicates\_dropped). D3b is

re-scored on the 363-duel base: the same 5% to 40% band is 19 to 145 duels.

D3a and D3c are unchanged. The file hash of the 366-line k=3 list

(ddce6d3d...78b3) is unchanged; no input file was edited.

