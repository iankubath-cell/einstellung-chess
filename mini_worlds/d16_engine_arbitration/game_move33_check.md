# D16 - castling legality at move 33 of the source game

Game: https://lichess.org/XS5PWImn (JMURDER 1936 vs M8chav 1946, 1+0 Rated Bullet, 0-1, 36...Qxe2#)
Position: after 33.Be2, Black to move (ply 65).

Observed on the lichess analysis board, 2026-12-23: Black king e8, rook a8, squares b8,
c8 and d8 empty, Black king not in check. The game score shows no Black king or rook
move before this point, so the castling right is intact.

Conclusion: 33...O-O-O was a legal move in the game. The game played 33...Qxe2 instead.
This confirms the castling_rights flag on D16 is genuine, and that the independent
solver refusal (UNSUPPORTED, castling_rights) was correct. In the mirrored White-to-move
arbitration frame the castling root e1c1 is legal, quiet, and mates in 3, so it touches
none of the four duel clauses.

Screenshot: lichess_XS5PWImn_move33.png (same folder).
