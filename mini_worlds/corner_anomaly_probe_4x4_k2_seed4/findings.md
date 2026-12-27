# probe_corner_anomaly v1.0: 4x4 k=2 (sample, seed 4), corner offsets only

Small-board duels regenerated: 870.  Corner trials per board: 3480.

Corner survivors by board: 6x6: 1090, 7x7: 1059, 8x8: 1059, 9x9: 1058, 10x10: 1058, 12x12: 1058.

Gate against the old run: PASS.

Boards compared for oddness: 7, 8, 9, 10, 12.  Survival patterns (one digit per board, 1 = still a duel): 11000: 1

Odd trials (status not the same on every board compared): **1**.

- duel 717 corner lo_lo: categories {"6": "DUEL", "7": "DUEL", "8": "DUEL", "9": "loud_mate_in_2", "10": "loud_mate_in_2", "12": "loud_mate_in_2"}; project oracle on 8x8: DUEL/None, root disagreements with the pure-Python solver: 0.  8x8 FEN: `8/8/8/8/k7/8/2K5/1RQ5 w - - 0 1`

## Roots that mate (in 1, 2 or 3) on some board compared and differ between boards (first 30; squares relative to the block: (rank,file) with the block at 0..3)

- duel 717 lo_lo root (0,1)>(10,1): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '12': '2'}, not a legal move on boards [7, 8, 9, 10]
- duel 717 lo_lo root (0,1)>(11,1): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '12': '2'}, not a legal move on boards [7, 8, 9, 10]
- duel 717 lo_lo root (0,1)>(7,1): length by board {'7': 'absent', '8': '2', '9': '2', '10': '2', '12': '2'}, not a legal move on boards [7]
- duel 717 lo_lo root (0,1)>(8,1): length by board {'7': 'absent', '8': 'absent', '9': '2', '10': '2', '12': '2'}, not a legal move on boards [7, 8]
- duel 717 lo_lo root (0,1)>(9,1): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': '2', '12': '2'}, not a legal move on boards [7, 8, 9]
- duel 717 lo_lo root (0,2)>(0,10): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '12': '2'}, not a legal move on boards [7, 8, 9, 10]
- duel 717 lo_lo root (0,2)>(0,11): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '12': '2'}, not a legal move on boards [7, 8, 9, 10]
- duel 717 lo_lo root (0,2)>(0,7): length by board {'7': 'absent', '8': '2', '9': '2', '10': '2', '12': '2'}, not a legal move on boards [7]
- duel 717 lo_lo root (0,2)>(0,8): length by board {'7': 'absent', '8': 'absent', '9': '2', '10': '2', '12': '2'}, not a legal move on boards [7, 8]
- duel 717 lo_lo root (0,2)>(0,9): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': '2', '12': '2'}, not a legal move on boards [7, 8, 9]
- duel 717 lo_lo root (0,2)>(3,5): length by board {'7': '3', '8': '3', '9': '2', '10': '2', '12': '2'}
- duel 717 lo_lo root (0,2)>(6,8): length by board {'7': 'absent', '8': 'absent', '9': '2', '10': '2', '12': '2'}, not a legal move on boards [7, 8]
- duel 717 lo_lo root (0,2)>(7,9): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': '2', '12': '2'}, not a legal move on boards [7, 8, 9]
- duel 717 lo_lo root (0,2)>(8,10): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '12': '2'}, not a legal move on boards [7, 8, 9, 10]
- duel 717 lo_lo root (0,2)>(9,11): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '12': '2'}, not a legal move on boards [7, 8, 9, 10]

Descriptive only.  A sandbox run is a hypothesis; only a run on the project machine with the project oracle is a finding.
