#!/usr/bin/env python3
"""piece_deletion_k3.py v1.0 -- hypothesis D3 (pre-registered 2026-12-27 in docs/PREREGISTRATION_D3.md,
with Addendum 1: the k=3 list has 3 duplicate lines, run keeps first occurrence, n = 363 duels).
For each strict duel of the sampled 4x4 k=3 list, delete each non-king piece in turn and test whether the
reduced position is one of the strict duels of the exact 4x4 k=2 census.  Pure set operation: no search.
Fail-closed: line counts, piece counts and the full SHA-256 of both inputs are checked first.
Duplicates in the k=3 list stop the run unless --dedupe is given (Addendum 1); duplicates in the exact
k=2 census always stop the run.
Usage: python piece_deletion_k3.py --k3 PATH --k2 PATH --outdir NEW_DIR --k3-sha256 HEX --k2-sha256 HEX [--dedupe]"""
import argparse, csv, hashlib, json, os, sys
from collections import Counter

FILES = "abcd"

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def parse(line):
    toks = line.split()
    if not toks:
        raise ValueError("empty line")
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
        raw = f.read().splitlines()
    lines = [l.strip() for l in raw if l.strip()]
    if len(lines) != len(raw):
        sys.exit("STOP: %s has %d blank line(s) (expected %d non-blank lines, no blanks)"
                 % (path, len(raw) - len(lines), n_expected))
    if len(lines) != n_expected:
        sys.exit("STOP: %s has %d lines, expected %d" % (path, len(lines), n_expected))
    rows = []
    for l in lines:
        try:
            p = parse(l)
        except ValueError as e:
            sys.exit("STOP: %s: %s" % (path, e))
        kinds = Counter(ch for ch, _ in p)
        if kinds["K"] != 1 or kinds["k"] != 1 or len(p) != 2 + extra:
            sys.exit("STOP: bad piece set in %r" % l)
        rows.append((l, p))
    seen = {}
    dups = []
    keep = []
    for l, p in rows:
        c = canon(p)
        if c in seen:
            dups.append({"dropped": l, "kept": seen[c]})
        else:
            seen[c] = l
            keep.append((l, p))
    return keep, dups

def analyse(k3_rows, k2_rows):
    k2set = {canon(p) for _, p in k2_rows}
    per = []
    reached = set()
    by_type = Counter(); by_type_tot = Counter()
    for line, p in k3_rows:
        extras = [(i, ch, sq) for i, (ch, sq) in enumerate(p) if ch not in "Kk"]
        if len(extras) != 3:
            sys.exit("STOP: expected 3 non-king pieces in %r" % line)
        res = []
        for i, ch, sq in extras:
            red = canon([x for j, x in enumerate(p) if j != i])
            inh = red in k2set
            res.append((ch + sq, red, inh))
            by_type_tot[ch] += 1
            if inh:
                by_type[ch] += 1
                reached.add(red)
        per.append((line, res))
    n = len(per)
    n_any = sum(1 for _, r in per if any(x[2] for x in r))
    n_all_three = sum(1 for _, r in per if all(x[2] for x in r))
    n_none = n - n_any
    return dict(n_duels=n, n_reductions=3 * n, n_any=n_any, n_all_three=n_all_three, n_none=n_none,
                share_any=n_any / n, reached_of_k2=len(reached), k2_total=len(k2set),
                inherited_by_deleted_type={k: [by_type[k], by_type_tot[k]] for k in sorted(by_type_tot)},
                n_inherited_reductions=sum(by_type.values())), per, sorted(reached)

def self_test():
    k2 = [("Ka1 Nb4 Qc4 kd1", parse("Ka1 Nb4 Qc4 kd1")),
          ("Ka1 Nb4 Bd3 kd1", parse("Ka1 Nb4 Bd3 kd1")),
          ("Ka1 Qc4 Bd3 kd1", parse("Ka1 Qc4 Bd3 kd1"))]
    k3 = [("Ka1 Qc4 Nb4 Bd3 kd1", parse("Ka1 Qc4 Nb4 Bd3 kd1")),   # all three deletions inherited
          ("Ka1 Rc4 Rd3 Rc2 kd1", parse("Ka1 Rc4 Rd3 Rc2 kd1"))]   # none
    r, per, reached = analyse(k3, k2)
    assert r["n_duels"] == 2 and r["n_reductions"] == 6, r
    assert (r["n_any"], r["n_all_three"], r["n_none"]) == (1, 1, 1), r
    assert r["reached_of_k2"] == 3, r
    assert canon(parse("Qc4 Ka1 Nb4 kd1")) == canon(parse("Ka1 Nb4 Qc4 kd1"))   # order independence
    for b in ["Ka9 Nb4 Qc4 kd1", "Ka1 Ka1 Nb4 kd1", "Ka1 Nb4 Pd3 kd1"]:        # fail-closed
        try:
            parse(b)
            raise AssertionError("parse accepted %r" % b)
        except ValueError:
            pass
    print("self-test PASS (all-three / none / canonical order / fail-closed parse)")

def check_hash(name, got, want):
    w = (want or "").strip().lower().rstrip(".")
    if len(w) != 64:
        sys.exit("STOP: --%s-sha256 must be the full 64-character SHA-256" % name)
    if got != w:
        sys.exit("STOP: %s file hash %s does not equal %s" % (name, got, w))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--k3", required=True); ap.add_argument("--k2", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--k3-sha256", required=True); ap.add_argument("--k2-sha256", required=True)
    ap.add_argument("--n3", type=int, default=366); ap.add_argument("--n2", type=int, default=6008)
    ap.add_argument("--dedupe", action="store_true")
    a = ap.parse_args()
    if os.path.exists(a.outdir):
        sys.exit("STOP: output folder exists: " + a.outdir)
    self_test()
    h3, h2 = sha(a.k3), sha(a.k2)
    check_hash("k3", h3, a.k3_sha256); check_hash("k2", h2, a.k2_sha256)
    k3, dup3 = load(a.k3, 3, a.n3)
    k2, dup2 = load(a.k2, 2, a.n2)
    if dup2:
        sys.exit("STOP: duplicates in the exact k=2 census: %r" % dup2[:3])
    if dup3 and not a.dedupe:
        sys.exit("STOP: %d duplicate position(s) in %s; rerun with --dedupe" % (len(dup3), a.k3))
    if not dup3 and a.dedupe:
        print("note: --dedupe given, no duplicates found")
    res, per, reached = analyse(k3, k2)

    bt = res["inherited_by_deleted_type"]
    def pair(t):
        return bt.get(t, [0, 0])
    rates = {t: (pair(t)[0] / pair(t)[1] if pair(t)[1] else None) for t in ("Q", "R", "B", "N")}
    evaluable = all(pair(t)[1] > 0 for t in ("Q", "R", "B", "N"))
    d3c = None
    if evaluable:
        d3c = (rates["Q"] < 0.05 and rates["R"] < 0.05 and rates["B"] > 0.10 and rates["N"] > 0.10)
    res.update(k3_file_sha256=h3, k2_file_sha256=h2, script_version="1.0",
               duplicates_dropped=dup3,
               prediction_D3a_holds=res["n_any"] >= 1,
               prediction_D3b_range=[19, 145],
               prediction_D3b_holds=19 <= res["n_any"] <= 145,
               prediction_D3c_rates=rates,
               prediction_D3c_evaluable=evaluable,
               prediction_D3c_holds=d3c)

    os.makedirs(a.outdir)
    with open(os.path.join(a.outdir, "results.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1, sort_keys=True); f.write("\n")
    with open(os.path.join(a.outdir, "per_duel.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["position", "deleted_1", "inherited_1", "reduced_1",
                    "deleted_2", "inherited_2", "reduced_2",
                    "deleted_3", "inherited_3", "reduced_3"])
        for line, rr in per:
            w.writerow([line, rr[0][0], int(rr[0][2]), rr[0][1],
                        rr[1][0], int(rr[1][2]), rr[1][1],
                        rr[2][0], int(rr[2][2]), rr[2][1]])
    with open(os.path.join(a.outdir, "k2_duels_reached.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(reached) + ("\n" if reached else ""))
    with open(os.path.join(a.outdir, "SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n") as f:
        for nm in sorted(os.listdir(a.outdir)):
            if nm != "SHA256SUMS.txt":
                f.write("%s  %s\n" % (sha(os.path.join(a.outdir, nm)), nm))
    print(json.dumps(res, indent=1, sort_keys=True))

if __name__ == "__main__":
    main()