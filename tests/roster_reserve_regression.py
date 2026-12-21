"""Compare two reserve builds against exactly the same original measurements."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from roster_inventory import CHARACTERS


def check(condition, message):
    if not condition:
        raise ValueError(message)


def read(folder, name, simulator):
    path = folder / (name + ".json")
    doc = json.loads(path.read_bytes())
    check(doc["character"] == name and doc["fixture"] == "grounded reserve actors", path)
    check(doc["simulator_sha256"] == simulator and doc["order_checked"] and doc["restore_checked"], path)
    inputs = path.with_suffix(".jsonl").read_bytes()
    cases = [json.loads(line) for line in inputs.splitlines()]
    keys = [case["id"] for case in cases]
    rows = doc["results"]
    check(len(set(keys)) == doc["cases"] == len(keys) > 0 and keys == [r["id"] for r in rows], path)
    check(doc["counts"] == Counter(r["status"] for r in rows), path)
    check(doc["checked"] == sum(r["checked"] for r in rows), path)
    original = (folder / doc["reference_file"]).read_bytes()
    references = json.loads(original)
    check(set(keys) == references.keys(), path)
    for case, row in zip(cases, rows, strict=True):
        ref = references[row["id"]]
        check(case["character"] == name and case["opponent"] in (name, "filia"), row["id"])
        check(row["original_ticks"] == len(ref["frames"]), row["id"])
        if row["status"] in ("matched", "unreached"):
            check(not any(k in row for k in ("first", "reverse", "reason", "host_error", "reverse_error")),
                  row["id"])
            check(row["original_ticks"] == row["checked"] == row["host_ticks"] > 0, row["id"])
            check(not ref.get("reason") and bool(ref.get("unreached")) == (row["status"] == "unreached"),
                  row["id"])
    return (doc["reference_hashes"], doc["reference_key"], sha256(original).digest(), inputs), cases, rows


def digest(build):
    suffix = ".exe" if sys.platform == "win32" else ""
    return sha256((build / ("filia-trace" + suffix)).read_bytes()).hexdigest()


def compare(before, after, old, new):
    changes = Counter()
    gained = Counter()
    lost = []
    for name in CHARACTERS:
        prior, cases, previous = read(before, name, old)
        current, _, latest = read(after, name, new)
        check(prior == current, f"{name} has different inputs or original references")
        for case, a, b in zip(cases, previous, latest, strict=True):
            source, result = a["status"], b["status"]
            changes[source, result] += 1
            if source in ("matched", "unreached") and source != result:
                lost.append(case["id"])
            if source != "matched" and result == "matched":
                gained[case["probe"]] += 1
    print(sum(changes.values()), "identical inputs and reference traces")
    for (source, result), count in sorted(changes.items()):
        print(source, "to", result, count)
    print("New confirmations by probe", dict(gained))
    check(not lost, f"{len(lost)} regressions, first ten {lost[:10]}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("before", "after", "old-build", "new-build"):
        parser.add_argument("--" + option, required=True, type=Path)
    args = parser.parse_args()
    compare(args.before, args.after, digest(args.old_build), digest(args.new_build))
