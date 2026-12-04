"""adapt_base44_export.py v1.0 -- turn a Base44 corpus export into the input
format of adjudicate_base44.py.

usage: python adapt_base44_export.py EXPORT.json OUT.json

What it does
  1. Reads the export and recomputes its SHA-256 over the records array
     (json.dumps(records, separators=(',', ':'), ensure_ascii=False)); it
     stops if that differs from the checksum the export claims.
  2. Keeps each record whose proof block already holds a slowerLine (the
     shape the adjudicator needs), as proof + outcome.
  3. Names every record it leaves out, with the reason.  Nothing is
     rebuilt or invented: a record that does not fit is skipped, not repaired.
  4. Refuses to overwrite an existing OUT file.

The adjudicator is then run on OUT.json by hand.  This script judges nothing.
"""
import hashlib
import json
import sys
from pathlib import Path


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    src, dst = Path(argv[1]), Path(argv[2])
    if dst.exists():
        print(f"refusing to overwrite {dst}")
        return 2
    try:
        d = json.loads(src.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        print(f"input file not found: {src}")
        return 2
    except json.JSONDecodeError as e:
        print(f"invalid JSON in {src}: {e}")
        return 2
    records = d.get("records")
    if not isinstance(records, list):
        print("export has no records list")
        return 2
    text = json.dumps(records, separators=(",", ":"), ensure_ascii=False)
    got = hashlib.sha256(text.encode("utf-8")).hexdigest()
    claimed = (d.get("integrity") or {}).get("checksum")
    print(f"computed {got}")
    print(f"claimed  {claimed}")
    if got != claimed:
        print("MISMATCH: not adapting")
        return 1
    print("MATCH")
    keep, skipped = [], []
    for r in records:
        proof = r.get("proof") or {}
        if "slowerLine" in proof:
            keep.append(dict(proof, outcome=r.get("outcome")))
        else:
            skipped.append(r.get("id", "?"))
    with dst.open("w", encoding="utf-8") as f:
        json.dump(keep, f, indent=1)
    print(f"records in export: {len(records)}; adapted: {len(keep)}; "
          f"skipped: {len(skipped)}")
    for i in skipped:
        print(f"  skipped {i}: proof has no slowerLine block "
              f"(different record shape; not rebuilt)")
    print(f"wrote {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))