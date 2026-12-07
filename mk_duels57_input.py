import csv, json

rows = list(csv.DictReader(open(
    "mini_worlds/base_rate_pilot_2025-01_2000g/duels.csv", encoding="utf-8")))

out = [{"id": "D{:02d}|{}|ply{}".format(n + 1, r["game"], r["ply"]),
        "fen": r["fen_white_to_move"]}
       for n, r in enumerate(rows)]

assert len(out) == 57, "expected 57 duels, got {}".format(len(out))

json.dump(out, open("duels57_input.json", "w", encoding="utf-8"), indent=1)
print(len(out), "positions written to duels57_input.json")