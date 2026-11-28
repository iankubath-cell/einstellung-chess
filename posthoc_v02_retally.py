#!/usr/bin/env python3
"""posthoc_v02_retally.py -- POST-HOC, EXPLORATORY re-tally of a corner_window_v02 run.

STATUS.  Written AFTER the v02 run on duels_recovered28.json was seen.  It is not part of the pre-registration of
corner_window_v02.py and must be cited as post-hoc.  It reads one committed per_placement.csv and changes nothing.

WHY.  The v02 pooled table counts (a) the identity placement and (b) left-right mirror placements.  (a) is a duel by
construction (it is the gate); (b) repeats the verdict of its mirror partner, so every verdict is counted twice.
This script removes both and tallies per core.

WHAT IT DOES (all definitions fixed here, before it is run on anything but the Claude sandbox copy)
  0. INTEGRITY  sha256 of the CSV must equal its entry in SHA256SUMS.txt in the same folder; otherwise STOP.
  1. MIRROR CHECK  every placement's left-right mirror image (python-chess flip_horizontal on the FEN) must be present
     in the same (id, core) and carry the same status.  Any disagreement is listed and the run exits 2: it points at the
     oracle or the script, and the tallies below are then not to be trusted.
  2. DISTINCT CORES  cores are compared up to translation and mirror (piece set + relative layout); identical cores of
     different positions are reported, and collapsed in table C.
  3. RE-TALLY  only rows with mirror == 0 and identity == 0, and only solver-tested statuses (DUEL, NOT_DUEL).
       A  by class, pooled placements;
       B  by class, pooled placements with one named core removed (default rec-03, the largest contributor; use --drop);
       C  by class, one vote per DISTINCT core (a core counts as DUEL in a class if any of its tested placements in
          that class is a DUEL; NOT_DUEL if it was tested there and none survived; blank if untested there).
     Untested counts (INVALID, PAWN_STEP_CHANGED) and the number of cores that contain pawns are printed so that the
     power of the test is visible.
  4. SURVIVORS  every non-trivial DUEL placement is listed with its class, shift and whether the ORIGINAL keys still work.
No significance test.  Descriptive only.  Placements of one core are not independent; the effective n is the number of
distinct cores with at least one tested non-trivial placement.

USAGE  python posthoc_v02_retally.py PER_PLACEMENT.csv --outdir NEW_DIR [--drop rec-03]
OUTPUT a NEW directory (refused if it exists): retally.md, tables.csv, survivors.csv, run_provenance.json, SHA256SUMS.txt.
"""
import argparse
import collections
import csv
import hashlib
import json
import os
import platform
import sys

import chess

CLS = ["corner", "edge", "interior"]


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def mirror_fen(fen):
    return chess.Board(fen).transform(chess.flip_horizontal).fen()


def norm_core(fen):
    pm = chess.Board(fen).piece_map()
    rs = [chess.square_rank(s) for s in pm]
    fs = [chess.square_file(s) for s in pm]

    def key(flip):
        return tuple(sorted((chess.square_rank(s) - min(rs),
                             (max(fs) - chess.square_file(s)) if flip else (chess.square_file(s) - min(fs)),
                             p.symbol()) for s, p in pm.items()))
    return min(key(False), key(True))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("csv")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--drop", default="rec-03", help="id of the core to leave out in table B")
    a = ap.parse_args()
    if os.path.exists(a.outdir):
        sys.exit(f"STOP: {a.outdir} already exists; choose a new name (evidence is never overwritten).")

    # ---- 0. integrity
    folder = os.path.dirname(os.path.abspath(a.csv))
    sums = os.path.join(folder, "SHA256SUMS.txt")
    if not os.path.exists(sums):
        sys.exit(f"STOP: {sums} not found; cannot verify the input.")
    want = None
    for line in open(sums, encoding="utf-8"):
        parts = line.strip().split()
        if len(parts) == 2 and parts[1] == os.path.basename(a.csv):
            want = parts[0]
    got = sha(a.csv)
    if want is None or want != got:
        sys.exit(f"STOP: sha256 mismatch or missing entry for {os.path.basename(a.csv)}: SHA256SUMS={want} file={got}")

    rows = list(csv.DictReader(open(a.csv, encoding="utf-8")))
    by = collections.defaultdict(dict)
    for r in rows:
        by[(r["id"], r["core_idx"])][r["fen"]] = r

    # ---- 1. mirror consistency
    bad, pairs, nopartner = [], 0, 0
    for k, d in by.items():
        for f, r in d.items():
            m = mirror_fen(f)
            if m == f:
                continue
            if m in d:
                pairs += 1
                if d[m]["status"] != r["status"]:
                    bad.append((k[0], f, r["status"], d[m]["status"]))
            else:
                nopartner += 1

    # ---- 2. distinct cores
    ident = {k: next((f for f, r in d.items() if r["identity"] == "1"), None) for k, d in by.items()}
    core_of = {k: norm_core(f) for k, f in ident.items() if f}
    groups = collections.defaultdict(list)
    for k, c in core_of.items():
        groups[c].append(k[0])
    core_id = {k: min(groups[c]) for k, c in core_of.items()}   # representative id per distinct core

    # ---- 3. re-tally
    def tally(rows_iter):
        t = {c: [0, 0] for c in CLS}
        for r in rows_iter:
            t[r["class"]][0 if r["status"] == "DUEL" else 1] += 1
        return t

    tested = [r for r in rows if r["mirror"] == "0" and r["identity"] == "0" and r["status"] in ("DUEL", "NOT_DUEL")]
    A = tally(tested)
    B = tally([r for r in tested if r["id"] != a.drop])
    perdistinct = collections.defaultdict(lambda: {c: None for c in CLS})
    for r in tested:
        k = (r["id"], r["core_idx"])
        rep = core_id.get(k, r["id"])
        cur = perdistinct[rep][r["class"]]
        if r["status"] == "DUEL":
            perdistinct[rep][r["class"]] = "DUEL"
        elif cur is None:
            perdistinct[rep][r["class"]] = "NOT_DUEL"
    C = {c: [sum(1 for v in perdistinct.values() if v[c] == "DUEL"),
             sum(1 for v in perdistinct.values() if v[c] == "NOT_DUEL")] for c in CLS}

    untested = collections.Counter(r["status"] for r in rows if r["status"] not in ("DUEL", "NOT_DUEL", "UNKNOWN"))
    unknown = sum(1 for r in rows if r["status"] == "UNKNOWN")
    pawn_cores = {r["id"] for r in rows if any(ch in r["fen"].split()[0] for ch in "pP")}
    surv = [r for r in rows if r["status"] == "DUEL" and r["mirror"] == "0" and r["identity"] == "0"]

    def fmt(t):
        return "\n".join(f"| {c} | {t[c][0]} | {t[c][0] + t[c][1]} | "
                         f"{(str(round(100 * t[c][0] / (t[c][0] + t[c][1]))) + '%') if t[c][0] + t[c][1] else '-'} |"
                         for c in CLS)
    head = "| class | DUEL | tested | rate |\n|---|---|---|---|\n"

    os.makedirs(a.outdir)
    out = lambda n: os.path.join(a.outdir, n)
    md = []
    md.append("# POST-HOC re-tally of a corner_window_v02 run (exploratory; not part of the pre-registration)\n")
    md.append(f"Input: {os.path.basename(a.csv)}  sha256 {got}  (matches SHA256SUMS.txt)\n")
    md.append(f"Rows: {len(rows)}; (id, core) groups: {len(by)}; distinct cores: {len(groups)}\n")
    md.append("## 1. Mirror consistency\n")
    md.append(f"Ordered pairs checked: {pairs}; disagreements: {len(bad)}; placements with no mirror partner: {nopartner}\n")
    for b in bad:
        md.append(f"- DISAGREE {b[0]} {b[2]} vs {b[3]}  {b[1]}")
    md.append("\n## 2. Distinct cores (up to shift/mirror); groups with more than one position\n")
    multi = [sorted(v) for v in groups.values() if len(v) > 1]
    md.append("; ".join(", ".join(m) for m in multi) if multi else "none")
    md.append("\n## 3A. Re-tally: original orientation, identity excluded, solver-tested, pooled placements\n")
    md.append(head + fmt(A))
    md.append(f"\n## 3B. Same, without core {a.drop}\n")
    md.append(head + fmt(B))
    md.append("\n## 3C. One vote per distinct core (DUEL if any tested non-trivial placement in that class survived)\n")
    md.append(head + fmt(C))
    md.append("\n## Power of the test\n")
    md.append(f"Not tested: {dict(untested)}; UNKNOWN: {unknown}.")
    md.append(f"Cores with pawns: {len(pawn_cores)} of {len({r['id'] for r in rows})} positions.")
    md.append("Distinct cores with at least one tested non-trivial placement: "
              f"{len([v for v in perdistinct.values() if any(x is not None for x in v.values())])}\n")
    md.append("## 4. Non-trivial surviving placements\n")
    md.append(f"{len(surv)} placements, from {len({r['id'] for r in surv})} positions.")
    for r in surv:
        md.append(f"- {r['id']} [{r['class']}] dr {r['dr']} df {r['df']} original keys still work: {r['keys_preserved']}")
    md.append("\nPlacements of one core are not independent; no significance test is applied.")
    open(out("retally.md"), "w", encoding="utf-8", newline="\n").write("\n".join(md) + "\n")
    with open(out("tables.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["table", "class", "duel", "tested"])
        for name, t in (("A_pooled", A), ("B_without_" + a.drop, B), ("C_distinct_cores", C)):
            for c in CLS:
                wr.writerow([name, c, t[c][0], t[c][0] + t[c][1]])
    with open(out("survivors.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["id", "class", "dr", "df", "keys_preserved", "fen"])
        for r in surv:
            wr.writerow([r["id"], r["class"], r["dr"], r["df"], r["keys_preserved"], r["fen"]])
    prov = {"script": os.path.abspath(__file__), "script_sha256_raw": sha(__file__), "input": os.path.abspath(a.csv),
            "input_sha256": got, "drop": a.drop, "python": platform.python_version(), "python_chess": chess.__version__,
            "platform": platform.platform(), "mirror_disagreements": len(bad), "command": sys.argv}
    json.dump(prov, open(out("run_provenance.json"), "w", encoding="utf-8"), indent=1)
    with open(out("SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n") as f:
        for n in sorted(os.listdir(a.outdir)):
            if n != "SHA256SUMS.txt":
                f.write(f"{sha(out(n))}  {n}\n")
    print(open(out("retally.md"), encoding="utf-8").read())
    print("outputs:", a.outdir)
    return 2 if bad else 0


if __name__ == "__main__":
    sys.exit(main())