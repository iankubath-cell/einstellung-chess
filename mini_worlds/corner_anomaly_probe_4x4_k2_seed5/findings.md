# probe_corner_anomaly v1.0: 4x4 k=2 (sample, seed 5), corner offsets only

Small-board duels regenerated: 873.  Corner trials per board: 3492.

Corner survivors by board: 6x6: 1129, 7x7: 1091, 8x8: 1092, 9x9: 1090, 10x10: 1090, 12x12: 1090.

Gate against the old run: PASS.

Boards compared for oddness: 7, 8, 9, 10, 12.  Survival patterns (one digit per board, 1 = still a duel): 01111: 1, 11000: 2

Odd trials (status not the same on every board compared): **3**.

- duel 44 corner hi_hi: categories {"6": "DUEL", "7": "DUEL", "8": "DUEL", "9": "loud_mate_in_2", "10": "loud_mate_in_2", "12": "loud_mate_in_2"}; project oracle on 8x8: DUEL/None, root disagreements with the pure-Python solver: 0.  8x8 FEN: `4k3/7R/6KQ/8/8/8/8/8 w - - 0 1`
- duel 313 corner lo_lo: categories {"6": "DUEL", "7": "DUEL", "8": "DUEL", "9": "loud_mate_in_2", "10": "loud_mate_in_2", "12": "loud_mate_in_2"}; project oracle on 8x8: DUEL/None, root disagreements with the pure-Python solver: 0.  8x8 FEN: `8/8/8/8/8/QK6/R7/3k4 w - - 0 1`
- duel 713 corner lo_hi: categories {"6": "DUEL", "7": "no_checking_mate_in_3", "8": "DUEL", "9": "DUEL", "10": "DUEL", "12": "DUEL"}; project oracle on 8x8: DUEL/None, root disagreements with the pure-Python solver: 0.  8x8 FEN: `8/8/8/8/7k/8/4QR2/5K2 w - - 0 1`

## Roots that mate (in 1, 2 or 3) on some board compared and differ between boards (first 30; squares relative to the block: (rank,file) with the block at 0..3)

- duel 44 hi_hi root (1,3)>(-2,0): length by board {'7': '3', '8': '3', '9': '2', '10': '2', '12': '2'}
- duel 44 hi_hi root (1,3)>(-4,3): length by board {'7': 'absent', '8': '2', '9': '2', '10': '2', '12': '2'}, not a legal move on boards [7]
- duel 44 hi_hi root (1,3)>(-5,-3): length by board {'7': 'absent', '8': 'absent', '9': '2', '10': '2', '12': '2'}, not a legal move on boards [7, 8]
- duel 44 hi_hi root (1,3)>(-5,3): length by board {'7': 'absent', '8': 'absent', '9': '2', '10': '2', '12': '2'}, not a legal move on boards [7, 8]
- duel 44 hi_hi root (1,3)>(-6,-4): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': '2', '12': '2'}, not a legal move on boards [7, 8, 9]
- duel 44 hi_hi root (1,3)>(-6,3): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': '2', '12': '2'}, not a legal move on boards [7, 8, 9]
- duel 44 hi_hi root (1,3)>(-7,-5): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '12': '2'}, not a legal move on boards [7, 8, 9, 10]
- duel 44 hi_hi root (1,3)>(-7,3): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '12': '2'}, not a legal move on boards [7, 8, 9, 10]
- duel 44 hi_hi root (1,3)>(-8,-6): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '12': '2'}, not a legal move on boards [7, 8, 9, 10]
- duel 44 hi_hi root (1,3)>(-8,3): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '12': '2'}, not a legal move on boards [7, 8, 9, 10]
- duel 44 hi_hi root (2,3)>(2,-4): length by board {'7': 'absent', '8': '2', '9': '2', '10': '2', '12': '2'}, not a legal move on boards [7]
- duel 44 hi_hi root (2,3)>(2,-5): length by board {'7': 'absent', '8': 'absent', '9': '2', '10': '2', '12': '2'}, not a legal move on boards [7, 8]
- duel 44 hi_hi root (2,3)>(2,-6): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': '2', '12': '2'}, not a legal move on boards [7, 8, 9]
- duel 44 hi_hi root (2,3)>(2,-7): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '12': '2'}, not a legal move on boards [7, 8, 9, 10]
- duel 44 hi_hi root (2,3)>(2,-8): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '12': '2'}, not a legal move on boards [7, 8, 9, 10]
- duel 313 lo_lo root (1,0)>(1,10): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '12': '2'}, not a legal move on boards [7, 8, 9, 10]
- duel 313 lo_lo root (1,0)>(1,11): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '12': '2'}, not a legal move on boards [7, 8, 9, 10]
- duel 313 lo_lo root (1,0)>(1,7): length by board {'7': 'absent', '8': '2', '9': '2', '10': '2', '12': '2'}, not a legal move on boards [7]
- duel 313 lo_lo root (1,0)>(1,8): length by board {'7': 'absent', '8': 'absent', '9': '2', '10': '2', '12': '2'}, not a legal move on boards [7, 8]
- duel 313 lo_lo root (1,0)>(1,9): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': '2', '12': '2'}, not a legal move on boards [7, 8, 9]
- duel 313 lo_lo root (2,0)>(10,0): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '12': '2'}, not a legal move on boards [7, 8, 9, 10]
- duel 313 lo_lo root (2,0)>(10,8): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '12': '2'}, not a legal move on boards [7, 8, 9, 10]
- duel 313 lo_lo root (2,0)>(11,0): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '12': '2'}, not a legal move on boards [7, 8, 9, 10]
- duel 313 lo_lo root (2,0)>(11,9): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '12': '2'}, not a legal move on boards [7, 8, 9, 10]
- duel 313 lo_lo root (2,0)>(5,3): length by board {'7': '3', '8': '3', '9': '2', '10': '2', '12': '2'}
- duel 313 lo_lo root (2,0)>(7,0): length by board {'7': 'absent', '8': '2', '9': '2', '10': '2', '12': '2'}, not a legal move on boards [7]
- duel 313 lo_lo root (2,0)>(8,0): length by board {'7': 'absent', '8': 'absent', '9': '2', '10': '2', '12': '2'}, not a legal move on boards [7, 8]
- duel 313 lo_lo root (2,0)>(8,6): length by board {'7': 'absent', '8': 'absent', '9': '2', '10': '2', '12': '2'}, not a legal move on boards [7, 8]
- duel 313 lo_lo root (2,0)>(9,0): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': '2', '12': '2'}, not a legal move on boards [7, 8, 9]
- duel 313 lo_lo root (2,0)>(9,7): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': '2', '12': '2'}, not a legal move on boards [7, 8, 9]

Descriptive only.  A sandbox run is a hypothesis; only a run on the project machine with the project oracle is a finding.
