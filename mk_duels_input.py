import csv, json, sys

# mk_duels_input.py -- convert a base_rate_pilot duels.csv into corpus_solver_check input
# usage: python mk_duels_input.py <duels.csv path> <expected count> <output json path>

csv_path, expected, out_path = sys.argv[1], int(sys.argv[2]), sys.argv[3]

rows = list(csv.DictReader(open(csv_path, encoding="utf-8")))
assert len(rows) == expected, "expected {} duels, got {}".format(expected, len(rows))

out = [{"id": "D{:02d}|{}|ply{}".format(n + 1, r["game"], r["ply"]),
        "fen": r["fen_white_to_move"]}
       for n, r in enumerate(rows)]

json.dump(out, open(out_path, "w", encoding="utf-8"), indent=1)
print(len(out), "positions written to", out_path)