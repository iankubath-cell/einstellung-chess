#!/usr/bin/env python3
"""piece_deletion_count.py v1.0 -- hypothesis D1 (ledger, pre-registered 2026-12-27 before any run).
For every strict duel in the 4x4 k=2 census list, delete each non-king piece in turn and test whether the reduced
position is one of the strict duels of the 4x4 k=1 census list.  Pure set operation: no search, no solver.
Fail-closed: line counts, duplicates, piece counts and (optionally) SHA-256 of both input files are checked first.
Usage: python piece_deletion_count.py --k2 PATH --k1 PATH --outdir NEW_DIR [--k2-sha256 HEX] [--k1-sha256 HEX]"""
import argparse, csv, hashlib, json, os, sys
from collections import Counter

FILES = "abcd"

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        h.update(f.read())
    return h.hexdigest()

def parse(line):
    toks = line.split()
    out = []
    for t in toks:
        ch, sq = t[0], t[1:]
        if ch not in "KQRBNkqrbn" or len(sq) != 2 or sq[0] not in FILES or sq[1] not in "1234":
            raise ValueError("bad token %r in %r" % (t, line))
        out.append((ch, sq))
    if len({sq for _, sq in out}) != len(out):
        raise ValueError("two pieces on one square: %r" % line)
    return out

def canon(pieces):
    return " ".join(sorted(ch + sq for ch, sq in pieces))

def load(path, extra, n_expected):
    with open(path, encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip()]
    if len(lines) != n_expected:
        sys.exit("STOP: %s has %d lines, expected %d" % (path, len(lines), n_expected))
    rows = []
    for l in lines:
        p = parse(l)
        kinds = Counter(ch for ch, _ in p)
        if kinds["K"] != 1 or kinds["k"] != 1 or len(p) != 2 + extra:
            sys.exit("STOP: bad piece set in %r" % l)
        rows.append((l, p))
    canons = [canon(p) for _, p in rows]
    if len(set(canons)) != len(canons):
        sys.exit("STOP: duplicate positions in %s" % path)
    return rows

def analyse(k2_rows, k1_rows):
    k1set = {canon(p) for _, p in k1_rows}
    per = []
    reached = set()
    by_type = Counter(); by_type_tot = Counter()
    for line, p in k2_rows:
        extras = [(i, ch, sq) for i, (ch, sq) in enumerate(p) if ch not in "Kk"]
        res = []
        for i, ch, sq in extras:
            red = canon([x for j, x in enumerate(p) if j != i])
            inh = red in k1set
            res.append((ch + sq, red, inh))
            by_type_tot[ch] += 1
            if inh:
                by_type[ch] += 1
                reached.add(red)
        per.append((line, res))
    n = len(per)
    n_any = sum(1 for _, r in per if any(x[2] for x in r))
    n_both = sum(1 for _, r in per if all(x[2] for x in r))
    n_none = n - n_any
    return dict(n_duels=n, n_reductions=2 * n, n_any=n_any, n_both=n_both, n_none=n_none,
                share_any=n_any / n, reached_of_k1=len(reached), k1_total=len(k1set),
                inherited_by_deleted_type={k: [by_type[k], by_type_tot[k]] for k in sorted(by_type_tot)},
                n_inherited_reductions=sum(by_type.values())), per, sorted(reached)

def self_test():
    k1 = [("Ka1 Qc4 kd1", parse("Ka1 Qc4 kd1")), ("Kb1 Rc3 kd2", parse("Kb1 Rc3 kd2"))]
    # synthetic k2 list: (a) k1 duel + spectator on b4 (white N): deleting Nb4 must be inherited;
    # (b) both reductions inherited: Ka1 Qc4 kd1 + Rc3?? no -- build Ka1 Qc4 kd1 with a spectator that is itself k1-compatible is impossible
    # here, so test "both" with the k1 set {Ka1 Qc4 kd1 ; Ka1 Nb4 kd1} and k2 position Ka1 Qc4 Nb4 kd1.
    k1b = k1 + [("Ka1 Nb4 kd1", parse("Ka1 Nb4 kd1"))]
    k2 = [("Ka1 Qc4 Nb4 kd1", parse("Ka1 Qc4 Nb4 kd1")),      # both reductions inherited
          ("Ka1 Qc4 Bd4 kd1", parse("Ka1 Qc4 Bd4 kd1")),      # only deleting Bd4 inherited
          ("Ka1 Rc4 Bd4 kd1", parse("Ka1 Rc4 Bd4 kd1"))]      # none
    r, per, reached = analyse(k2, k1b)
    assert (r["n_any"], r["n_both"], r["n_none"]) == (2, 1, 1), r
    assert r["reached_of_k1"] == 2, r
    assert canon(parse("Qc4 Ka1 kd1")) == canon(parse("Ka1 Qc4 kd1"))      # order independence
    print("self-test PASS (both / one / none / canonical order)")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--k2", required=True); ap.add_argument("--k1", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--k2-sha256"); ap.add_argument("--k1-sha256")
    ap.add_argument("--n2", type=int, default=6008); ap.add_argument("--n1", type=int, default=116)
    a = ap.parse_args()
    if os.path.exists(a.outdir):
        sys.exit("STOP: output folder exists: " + a.outdir)
    self_test()
    h2, h1 = sha(a.k2), sha(a.k1)
    for nm, got, want in (("k2", h2, a.k2_sha256), ("k1", h1, a.k1_sha256)):
        if want and not got.startswith(want.lower().rstrip(".")):
            sys.exit("STOP: %s file hash %s does not start with %s" % (nm, got, want))
    k2 = load(a.k2, 2, a.n2); k1 = load(a.k1, 1, a.n1)
    res, per, reached = analyse(k2, k1)
    res.update(k2_file_sha256=h2, k1_file_sha256=h1, script_version="1.0",
               prediction_D1_holds=res["n_any"] >= 1,
               prediction_D2_range=[301, 2403], prediction_D2_holds=301 <= res["n_any"] <= 2403)
    os.makedirs(a.outdir)
    json.dump(res, open(os.path.join(a.outdir, "results.json"), "w"), indent=1)
    with open(os.path.join(a.outdir, "per_duel.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["position", "deleted_1", "inherited_1", "reduced_1", "deleted_2", "inherited_2", "reduced_2"])
        for line, r in per:
            w.writerow([line, r[0][0], int(r[0][2]), r[0][1], r[1][0], int(r[1][2]), r[1][1]])
    with open(os.path.join(a.outdir, "k1_duels_reached.txt"), "w") as f:
        f.write("\n".join(reached) + ("\n" if reached else ""))
    with open(os.path.join(a.outdir, "SHA256SUMS.txt"), "w") as f:
        for nm in sorted(os.listdir(a.outdir)):
            if nm != "SHA256SUMS.txt":
                f.write("%s  %s\n" % (sha(os.path.join(a.outdir, nm)), nm))
    print(json.dumps(res, indent=1))

if __name__ == "__main__":
    main()