"""claimed_keys_check.py v1.1 -- compare the keys a corpus file claims with the
root moves the project oracle found, using the per-root table written by
corpus_solver_check.py.

usage: python claimed_keys_check.py RECORDS.json PER_ROOT.csv --outdir NEW_DIR [--oracle oracle.py]

RECORDS.json   a corpus file: a list of records, or an object with a
               "records" list.  Each record needs id, fen, quiet_keys (SAN
               list) and check_keys (SAN list).
PER_ROOT.csv   per_root.csv from a corpus_solver_check.py run on the same
               positions (same ids).  Its columns oracle_L / oracle_loud /
               oracle_check hold what the project oracle found for each root.

For each record it checks, from the oracle columns (and again from the
independent solver's columns):
  - no root forces mate in 1;
  - no loud root (capture or check) forces mate in 2 or less;
  - the quiet roots that force mate in exactly 2 are EXACTLY the claimed
    quiet_keys;
  - every claimed check_key that is a check (SAN ends in + or #) is a checking
    root that forces mate in exactly 3 (the result also says whether the
    claimed checking keys are all of the checking mate-in-3 roots);
  - a claimed check_key that is NOT a check (a quiet move or a capture that
    also mates in three) cannot be tested from the table, because the table
    records mate in 3 only for checking roots.  Such a record is reported
    PARTIAL and the gate does not pass, unless --oracle oracle.py is given:
    then each claimed key is tested directly with the oracle's
    Solver.len_after(board, root, 3) == 3 (needs corner_window.py beside this
    script, as for corpus_solver_check.py);
  - the file's roots are the position's legal moves (the FEN and the table
    describe the same position).
It judges nothing itself: it only compares claims with the recorded roots.
It refuses to overwrite an existing outdir.
"""
import argparse
import csv
import hashlib
import json
import sys
import time
from pathlib import Path

import chess


def load_records(path):
    d = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if isinstance(d, dict):
        d = d.get("records")
    if not isinstance(d, list):
        raise SystemExit("records file holds no list of records")
    return d


def check_record(rec, rows, solver=None):
    problems = []
    try:
        board = chess.Board(rec["fen"])
    except Exception as e:
        return {"problems": [f"bad fen: {e}"]}
    legal = {m.uci(): board.san(m) for m in board.legal_moves}
    got = {r["uci"] for r in rows}
    if got != set(legal):
        problems.append(f"roots in table ({len(got)}) are not the legal moves "
                        f"({len(legal)})")
        return {"problems": problems}
    out = {"roots": len(rows), "problems": problems}
    claimed_q = sorted(rec.get("quiet_keys") or [])
    claimed_c = sorted(rec.get("check_keys") or [])
    if not claimed_q:
        problems.append("record claims no quiet_keys")
    if not claimed_c:
        problems.append("record claims no check_keys")
    for who in ("oracle", "mine"):
        L = f"{who}_L"
        loud = f"{who}_loud"
        chk = f"{who}_check"
        mate1 = [legal[r["uci"]] for r in rows if r[L] == "1"]
        loud_short = [legal[r["uci"]] for r in rows
                      if r[L] in ("1", "2") and r[loud] == "True"]
        q = sorted(legal[r["uci"]] for r in rows
                   if r[L] == "2" and r[loud] == "False")
        c = sorted(legal[r["uci"]] for r in rows
                   if r[L] == "3" and r[chk] == "True")
        out[f"{who}_quiet_roots"] = q
        out[f"{who}_check_roots"] = c
        if mate1:
            problems.append(f"{who}: mate-in-1 roots exist: {mate1}")
        if loud_short:
            problems.append(f"{who}: loud roots forcing mate in 2 or less: "
                            f"{loud_short}")
        if q != claimed_q:
            problems.append(f"{who}: quiet roots {q} != claimed {claimed_q}")
        claimed_chk = [k for k in claimed_c if ("+" in k or "#" in k)]
        if not set(claimed_chk) <= set(c):
            problems.append(f"{who}: claimed checking keys {claimed_chk} are not "
                            f"all checking mate-in-3 roots {c}")
        out[f"{who}_check_claim_equals_all"] = (sorted(claimed_chk) == c)
    out["claimed_quiet"] = claimed_q
    out["claimed_check"] = claimed_c
    nonchk = [k for k in claimed_c if not ("+" in k or "#" in k)]
    out["claimed_nonchecking_keys"] = nonchk
    out["partial"] = False
    if nonchk:
        if solver is None:
            out["partial"] = True
            out["note"] = (f"claimed non-checking keys {nonchk} are not "
                           f"testable from the table; rerun with --oracle")
        else:
            by_san = {legal[u]: u for u in legal}
            res = {}
            for k in nonchk:
                if k not in by_san:
                    problems.append(f"claimed key {k} is not a legal move")
                    continue
                mv = chess.Move.from_uci(by_san[k])
                L = solver.len_after(board, mv, 3)
                res[k] = L
                if L != 3:
                    problems.append(f"oracle: claimed key {k} does not force "
                                    f"mate in exactly 3 (len_after {L})")
            out["oracle_len_after_nonchecking_claims"] = res
    return out


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("records")
    ap.add_argument("per_root")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--oracle")
    ap.add_argument("--budget", type=int, default=5_000_000)
    a = ap.parse_args(argv[1:])
    out = Path(a.outdir)
    if out.exists():
        print(f"refusing to overwrite {out}")
        return 2
    recs = load_records(a.records)
    solver = None
    if a.oracle:
        import corner_window as cw
        cw._init(a.oracle, a.budget)
        solver = cw.O.Solver(a.budget)
    rows_by_id = {}
    with open(a.per_root, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            rows_by_id.setdefault(r["id"], []).append(r)
    results, nbad = [], 0
    for rec in recs:
        rid = rec.get("id")
        if rid not in rows_by_id:
            res = {"problems": [f"id {rid!r} not in the per-root table"]}
        else:
            res = check_record(rec, rows_by_id[rid], solver)
        res["id"] = rid
        res["fen"] = rec.get("fen")
        res["pass"] = not res["problems"] and not res.get("partial")
        res["verdict"] = ("FAIL" if res["problems"]
                          else "PARTIAL" if res.get("partial") else "PASS")
        nbad += 0 if res["pass"] else 1
        results.append(res)
        print(f"{rid}: {res['verdict']}")
        if res.get("note"):
            print(f"   {res['note']}")
        for p in res["problems"]:
            print(f"   {p}")
    unused = sorted(set(rows_by_id) - {r.get("id") for r in recs})
    npass = len(results) - nbad
    nfail = sum(1 for r in results if r["verdict"] == "FAIL")
    npart = sum(1 for r in results if r["verdict"] == "PARTIAL")
    gate = nbad == 0 and not unused
    out.mkdir(parents=True)
    (out / "results.json").write_text(json.dumps(
        {"records": len(results), "pass": npass, "fail": nfail, "partial": npart,
         "oracle_used": bool(a.oracle),
         "per_root_ids_not_in_records": unused, "gate_passed": gate,
         "results": results}, indent=1), encoding="utf-8")
    with open(out / "per_record.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "verdict", "roots", "claimed_quiet", "oracle_quiet",
                    "claimed_check", "oracle_check", "claim_equals_all_check"])
        for r in results:
            w.writerow([r["id"], r["verdict"], r.get("roots", ""),
                        " ".join(r.get("claimed_quiet", [])),
                        " ".join(r.get("oracle_quiet_roots", [])),
                        " ".join(r.get("claimed_check", [])),
                        " ".join(r.get("oracle_check_roots", [])),
                        r.get("oracle_check_claim_equals_all", "")])
    (out / "findings.md").write_text(
        "# claimed_keys_check v1.0\n\n"
        f"Records: {len(results)}.  PASS: {npass}.  FAIL: {nfail}.  PARTIAL: {npart}.\n"
        f"Per-root ids with no record: {unused or 'none'}.\n\n"
        + ("Gate passed.\n" if gate else "Gate NOT passed.\n")
        + "\nThis compares the keys a file claims with the root moves "
          "recorded by the oracle and the independent solver.  It does not "
          "review oracle.py.\n", encoding="utf-8")
    (out / "run_provenance.json").write_text(json.dumps(
        {"script": "claimed_keys_check.py v1.1",
         "records_file": str(a.records),
         "records_sha256": hashlib.sha256(
             Path(a.records).read_bytes()).hexdigest(),
         "per_root_file": str(a.per_root),
         "per_root_sha256": hashlib.sha256(
             Path(a.per_root).read_bytes()).hexdigest(),
         "run_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
        indent=1), encoding="utf-8")
    sums = "".join(hashlib.sha256(p.read_bytes()).hexdigest() + "  " + p.name
                   + "\n" for p in sorted(out.iterdir()))
    (out / "SHA256SUMS.txt").write_text(sums, encoding="utf-8", newline="\n")
    print(f"\n{npass}/{len(results)} PASS, {nfail} FAIL, {npart} PARTIAL")
    print("Gate passed." if gate else "Gate NOT passed.")
    print(f"outputs: {out}")
    return 0 if gate else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))