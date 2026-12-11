# probe_corner_anomaly v1.0: 4x4 k=2 (sample, seed 3), corner offsets only

Small-board duels regenerated: 847.  Corner trials per board: 3388.

Corner survivors by board: 6x6: 1082, 7x7: 1048, 8x8: 1051, 9x9: 1048, 10x10: 1048, 11x11: 1048, 12x12: 1048, 13x13: 1048, 14x14: 1048.

Gate against the old run: PASS.

Boards compared for oddness: 7, 8, 9, 10, 11, 12, 13, 14.  Survival patterns (one digit per board, 1 = still a duel): 01111111: 3, 11000000: 3

Odd trials (status not the same on every board compared): **6**.

- duel 97 corner lo_hi: categories {"6": "DUEL", "7": "DUEL", "8": "DUEL", "9": "loud_mate_in_2", "10": "loud_mate_in_2", "11": "loud_mate_in_2", "12": "loud_mate_in_2", "13": "loud_mate_in_2", "14": "loud_mate_in_2"}; project oracle on 8x8: DUEL/None, root disagreements with the pure-Python solver: 0.  8x8 FEN: `8/8/8/8/7k/8/5K2/5QR1 w - - 0 1`
- duel 337 corner hi_lo: categories {"6": "DUEL", "7": "DUEL", "8": "DUEL", "9": "loud_mate_in_2", "10": "loud_mate_in_2", "11": "loud_mate_in_2", "12": "loud_mate_in_2", "13": "loud_mate_in_2", "14": "loud_mate_in_2"}; project oracle on 8x8: DUEL/None, root disagreements with the pure-Python solver: 0.  8x8 FEN: `3k4/R7/QK6/8/8/8/8/8 w - - 0 1`
- duel 406 corner lo_hi: categories {"6": "DUEL", "7": "no_checking_mate_in_3", "8": "DUEL", "9": "DUEL", "10": "DUEL", "11": "DUEL", "12": "DUEL", "13": "DUEL", "14": "DUEL"}; project oracle on 8x8: DUEL/None, root disagreements with the pure-Python solver: 0.  8x8 FEN: `8/8/8/8/7k/8/4QR2/5K2 w - - 0 1`
- duel 476 corner hi_hi: categories {"6": "DUEL", "7": "no_checking_mate_in_3", "8": "DUEL", "9": "DUEL", "10": "DUEL", "11": "DUEL", "12": "DUEL", "13": "DUEL", "14": "DUEL"}; project oracle on 8x8: DUEL/None, root disagreements with the pure-Python solver: 0.  8x8 FEN: `5K2/4QR2/8/7k/8/8/8/8 w - - 0 1`
- duel 574 corner hi_lo: categories {"6": "DUEL", "7": "no_checking_mate_in_3", "8": "DUEL", "9": "DUEL", "10": "DUEL", "11": "DUEL", "12": "DUEL", "13": "DUEL", "14": "DUEL"}; project oracle on 8x8: DUEL/None, root disagreements with the pure-Python solver: 0.  8x8 FEN: `3k4/8/KR6/1Q6/8/8/8/8 w - - 0 1`
- duel 791 corner hi_lo: categories {"6": "DUEL", "7": "DUEL", "8": "DUEL", "9": "loud_mate_in_2", "10": "loud_mate_in_2", "11": "loud_mate_in_2", "12": "loud_mate_in_2", "13": "loud_mate_in_2", "14": "loud_mate_in_2"}; project oracle on 8x8: DUEL/None, root disagreements with the pure-Python solver: 0.  8x8 FEN: `1RQ5/2K5/8/k7/8/8/8/8 w - - 0 1`

## Roots that mate (in 1, 2 or 3) on some board compared and differ between boards (first 30; squares relative to the block: (rank,file) with the block at 0..3)

- duel 97 lo_hi root (0,1)>(0,-10): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '11': 'absent', '12': 'absent', '13': 'absent', '14': '2'}, not a legal move on boards [7, 8, 9, 10, 11, 12, 13]
- duel 97 lo_hi root (0,1)>(0,-4): length by board {'7': 'absent', '8': '2', '9': '2', '10': '2', '11': '2', '12': '2', '13': '2', '14': '2'}, not a legal move on boards [7]
- duel 97 lo_hi root (0,1)>(0,-5): length by board {'7': 'absent', '8': 'absent', '9': '2', '10': '2', '11': '2', '12': '2', '13': '2', '14': '2'}, not a legal move on boards [7, 8]
- duel 97 lo_hi root (0,1)>(0,-6): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': '2', '11': '2', '12': '2', '13': '2', '14': '2'}, not a legal move on boards [7, 8, 9]
- duel 97 lo_hi root (0,1)>(0,-7): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '11': '2', '12': '2', '13': '2', '14': '2'}, not a legal move on boards [7, 8, 9, 10]
- duel 97 lo_hi root (0,1)>(0,-8): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '11': 'absent', '12': '2', '13': '2', '14': '2'}, not a legal move on boards [7, 8, 9, 10, 11]
- duel 97 lo_hi root (0,1)>(0,-9): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '11': 'absent', '12': 'absent', '13': '2', '14': '2'}, not a legal move on boards [7, 8, 9, 10, 11, 12]
- duel 97 lo_hi root (0,1)>(10,-9): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '11': 'absent', '12': 'absent', '13': '2', '14': '2'}, not a legal move on boards [7, 8, 9, 10, 11, 12]
- duel 97 lo_hi root (0,1)>(11,-10): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '11': 'absent', '12': 'absent', '13': 'absent', '14': '2'}, not a legal move on boards [7, 8, 9, 10, 11, 12, 13]
- duel 97 lo_hi root (0,1)>(3,-2): length by board {'7': '3', '8': '3', '9': '2', '10': '2', '11': '2', '12': '2', '13': '2', '14': '2'}
- duel 97 lo_hi root (0,1)>(5,-4): length by board {'7': 'absent', '8': '>2', '9': '>2', '10': '>2', '11': '>2', '12': '>2', '13': '2', '14': '2'}, not a legal move on boards [7]
    - on 8x8 (mate in 2 on 13x13) refuted by: K (3, 3)->(4, 3)
    - on 9x9 (mate in 2 on 13x13) refuted by: K (3, 3)->(4, 3)
    - on 10x10 (mate in 2 on 13x13) refuted by: K (3, 3)->(4, 3)
    - on 11x11 (mate in 2 on 13x13) refuted by: K (3, 3)->(4, 3)
    - on 12x12 (mate in 2 on 13x13) refuted by: K (3, 3)->(4, 3)
- duel 97 lo_hi root (0,1)>(6,-5): length by board {'7': 'absent', '8': 'absent', '9': '2', '10': '2', '11': '2', '12': '2', '13': '2', '14': '2'}, not a legal move on boards [7, 8]
- duel 97 lo_hi root (0,1)>(7,-6): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': '2', '11': '2', '12': '2', '13': '2', '14': '2'}, not a legal move on boards [7, 8, 9]
- duel 97 lo_hi root (0,1)>(8,-7): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '11': '2', '12': '2', '13': '2', '14': '2'}, not a legal move on boards [7, 8, 9, 10]
- duel 97 lo_hi root (0,1)>(9,-8): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '11': 'absent', '12': '2', '13': '2', '14': '2'}, not a legal move on boards [7, 8, 9, 10, 11]
- duel 97 lo_hi root (0,2)>(10,2): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '11': '2', '12': '2', '13': '2', '14': '2'}, not a legal move on boards [7, 8, 9, 10]
- duel 97 lo_hi root (0,2)>(11,2): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '11': 'absent', '12': '2', '13': '2', '14': '2'}, not a legal move on boards [7, 8, 9, 10, 11]
- duel 97 lo_hi root (0,2)>(12,2): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '11': 'absent', '12': 'absent', '13': '2', '14': '2'}, not a legal move on boards [7, 8, 9, 10, 11, 12]
- duel 97 lo_hi root (0,2)>(13,2): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '11': 'absent', '12': 'absent', '13': 'absent', '14': '2'}, not a legal move on boards [7, 8, 9, 10, 11, 12, 13]
- duel 97 lo_hi root (0,2)>(7,2): length by board {'7': 'absent', '8': '2', '9': '2', '10': '2', '11': '2', '12': '2', '13': '2', '14': '2'}, not a legal move on boards [7]
- duel 97 lo_hi root (0,2)>(8,2): length by board {'7': 'absent', '8': 'absent', '9': '2', '10': '2', '11': '2', '12': '2', '13': '2', '14': '2'}, not a legal move on boards [7, 8]
- duel 97 lo_hi root (0,2)>(9,2): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': '2', '11': '2', '12': '2', '13': '2', '14': '2'}, not a legal move on boards [7, 8, 9]
- duel 337 hi_lo root (1,0)>(-10,0): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '11': 'absent', '12': 'absent', '13': 'absent', '14': '2'}, not a legal move on boards [7, 8, 9, 10, 11, 12, 13]
- duel 337 hi_lo root (1,0)>(-10,11): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': 'absent', '11': 'absent', '12': 'absent', '13': 'absent', '14': '2'}, not a legal move on boards [7, 8, 9, 10, 11, 12, 13]
- duel 337 hi_lo root (1,0)>(-2,3): length by board {'7': '3', '8': '3', '9': '2', '10': '2', '11': '2', '12': '2', '13': '2', '14': '2'}
- duel 337 hi_lo root (1,0)>(-4,0): length by board {'7': 'absent', '8': '2', '9': '2', '10': '2', '11': '2', '12': '2', '13': '2', '14': '2'}, not a legal move on boards [7]
- duel 337 hi_lo root (1,0)>(-4,5): length by board {'7': 'absent', '8': '>2', '9': '>2', '10': '>2', '11': '>2', '12': '>2', '13': '2', '14': '2'}, not a legal move on boards [7]
    - on 8x8 (mate in 2 on 13x13) refuted by: K (3, 3)->(3, 4)
    - on 9x9 (mate in 2 on 13x13) refuted by: K (3, 3)->(3, 4)
    - on 10x10 (mate in 2 on 13x13) refuted by: K (3, 3)->(3, 4)
    - on 11x11 (mate in 2 on 13x13) refuted by: K (3, 3)->(3, 4)
    - on 12x12 (mate in 2 on 13x13) refuted by: K (3, 3)->(3, 4)
- duel 337 hi_lo root (1,0)>(-5,0): length by board {'7': 'absent', '8': 'absent', '9': '2', '10': '2', '11': '2', '12': '2', '13': '2', '14': '2'}, not a legal move on boards [7, 8]
- duel 337 hi_lo root (1,0)>(-5,6): length by board {'7': 'absent', '8': 'absent', '9': '2', '10': '2', '11': '2', '12': '2', '13': '2', '14': '2'}, not a legal move on boards [7, 8]
- duel 337 hi_lo root (1,0)>(-6,0): length by board {'7': 'absent', '8': 'absent', '9': 'absent', '10': '2', '11': '2', '12': '2', '13': '2', '14': '2'}, not a legal move on boards [7, 8, 9]

Descriptive only.  A sandbox run is a hypothesis; only a run on the project machine with the project oracle is a finding.
