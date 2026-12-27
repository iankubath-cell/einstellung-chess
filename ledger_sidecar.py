#!/usr/bin/env python3
"""ledger_sidecar.py v1.0 -- write and check docs/CLAIMS_LEDGER.header.json, the ledger's provenance sidecar.

A ledger revision cannot name its own commit, so the sidecar records what CAN be known when the ledger file is
saved: Doc revision number, byte count and SHA-256 (as stored, and with CRLF turned into LF so a Windows checkout
still matches).  The commit that contains both files is recorded in the NEXT ledger revision, together with the
sidecar's own SHA-256, which `write` prints.  `check` recomputes and compares, so an out-of-band edit of the ledger
file (such as the damaged web edits b98ab3f and fada452) is caught.

  python ledger_sidecar.py write --ledger docs\\CLAIMS_LEDGER.md --rev 107 --expect-sha256 PREFIX
  python ledger_sidecar.py check --ledger docs\\CLAIMS_LEDGER.md
Exit codes: 0 ok, 1 mismatch, 2 usage or input problem.  Sidecar default: next to the ledger, CLAIMS_LEDGER.header.json."""
import argparse, hashlib, json, os, subprocess, sys
from datetime import datetime, timezone

VERSION = "1.0"

def sha(b):
    return hashlib.sha256(b).hexdigest()

def facts(path):
    raw = open(path, "rb").read()
    lf = raw.replace(b"\r\n", b"\n")
    return {"bytes": len(raw), "sha256": sha(raw), "bytes_lf": len(lf), "sha256_lf": sha(lf),
            "line_endings": "CRLF" if b"\r\n" in raw else "LF", "final_newline": raw.endswith(b"\n")}

def default_sidecar(ledger):
    return os.path.join(os.path.dirname(os.path.abspath(ledger)), "CLAIMS_LEDGER.header.json")

def git_last_commit(path):
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%h %H", "--", os.path.basename(path)],
                             cwd=os.path.dirname(os.path.abspath(path)), capture_output=True, text=True, timeout=20)
        return out.stdout.strip() or None
    except Exception:
        return None

def cmd_write(a):
    if not os.path.isfile(a.ledger):
        sys.exit("STOP: ledger file not found: " + a.ledger)
    f = facts(a.ledger)
    ok = [x for x in (f["sha256"], f["sha256_lf"]) if x.startswith(a.expect_sha256.lower())]
    if not ok:
        print("STOP: the ledger file's SHA-256 is %s (LF form %s), which does not start with %s; nothing written."
              % (f["sha256"], f["sha256_lf"], a.expect_sha256))
        return 1
    out = a.out or default_sidecar(a.ledger)
    old = None
    if os.path.exists(out):
        try:
            old = json.load(open(out, encoding="utf-8"))
        except Exception:
            old = {"unreadable": True}
    rec = {"tool": "ledger_sidecar.py v" + VERSION,
           "ledger_file": os.path.basename(a.ledger).replace("\\", "/"),
           "doc_rev": a.rev, **f,
           "written_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "note": "The commit that holds this file and the ledger is recorded in the next ledger revision, not here."}
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(rec, indent=1, sort_keys=True) + "\n")
    if old:
        print("replaced sidecar: rev %s -> %s, sha256 %s... -> %s..." % (old.get("doc_rev"), a.rev,
              str(old.get("sha256_lf", ""))[:8], f["sha256_lf"][:8]))
    print("wrote", out)
    print("sidecar SHA-256 (put this in the next ledger revision):", sha(open(out, "rb").read()))
    return 0

def cmd_check(a):
    side = a.sidecar or default_sidecar(a.ledger)
    for p in (a.ledger, side):
        if not os.path.isfile(p):
            sys.exit("STOP: file not found: " + p)
    rec = json.load(open(side, encoding="utf-8"))
    f = facts(a.ledger)
    problems = []
    if f["sha256_lf"] != rec.get("sha256_lf"):
        problems.append("ledger content differs from the sidecar (LF-normalised SHA-256 %s, sidecar says %s)"
                        % (f["sha256_lf"], rec.get("sha256_lf")))
    if f["bytes_lf"] != rec.get("bytes_lf"):
        problems.append("byte count differs (%s against %s, LF-normalised)" % (f["bytes_lf"], rec.get("bytes_lf")))
    print("sidecar: Doc revision %s, written %s, %s" % (rec.get("doc_rev"), rec.get("written_utc"), rec.get("tool")))
    print("ledger on disk: %d bytes, %s line endings, SHA-256 %s" % (f["bytes"], f["line_endings"], f["sha256"]))
    if f["sha256"] != rec.get("sha256") and not problems:
        print("note: stored form differs from the sidecar's (%s there), but the LF-normalised content is identical"
              % rec.get("line_endings"))
    c = git_last_commit(a.ledger)
    print("last commit touching the ledger (compare with the commit row in the next revision):", c or "not available")
    if problems:
        for p in problems:
            print("MISMATCH:", p)
        return 1
    print("CHECK PASS: the ledger file equals the revision the sidecar describes")
    return 0

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("write"); w.add_argument("--ledger", required=True); w.add_argument("--rev", type=int, required=True)
    w.add_argument("--expect-sha256", required=True); w.add_argument("--out")
    c = sub.add_parser("check"); c.add_argument("--ledger", required=True); c.add_argument("--sidecar")
    a = ap.parse_args()
    return cmd_write(a) if a.cmd == "write" else cmd_check(a)

if __name__ == "__main__":
    sys.exit(main())