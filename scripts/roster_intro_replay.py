"""Replay the validated paired intro bank against another host executable."""

import argparse
import json
from pathlib import Path
import sys
import zlib

from roster_intro_merge import check, keyed, read, summary
from roster_intros import ROOT, CHARACTERS, compare, host, runner


def references(folder, item, report, sources, args):
    # The ordinary bank embeds its inputs and keys. An extension uses
    # native.z and explicitly links the earlier bank in its report.
    metadata = report["sources"]
    check(all(metadata.get(k) == value for k, value in sources.items()), "Changed original inputs")
    for filename, expected in metadata.items():
        if filename in sources:
            continue
        if filename == args.reader.name:
            path = args.reader
        elif filename == "characters-art.gfs":
            path = args.data / filename
        elif filename.endswith((".inc", ".cpp")):
            path = ROOT / "tests" / filename
        elif filename.endswith(".py"):
            path = ROOT / "scripts" / filename
        else:
            raise ValueError("Unrecognized original input " + filename)
        check(path.is_file() and runner.filia.digest(path) == expected, "Changed input " + filename)
    if item.get("birth") or item.get("extended"):
        path = folder / "native.z"
        cases = json.loads(zlib.decompress(path.read_bytes()))
        check(report["baseline"] == (item["extended"] if item.get("birth") else item["original"]),
              "Missing earlier reference")
    else:
        key = runner.key([report["character"], metadata])
        path = folder / (key + ".z")
        cache = json.loads(zlib.decompress(path.read_bytes()))
        check(cache["sources"] == metadata and cache["key"] == report["original"]
              and cache["character"] == report["character"], "Stale original cache")
        cases = cache["cases"]
    expected = item.get("birth") or item["extended"] or item["original"]
    check(report["original"] == runner.key(cases) == expected, "Unrelated original data")
    keys = [r["id"] for r in report["results"]]
    check(len(set(keys)) == len(keys) == len(cases) and set(keys) == set(cases), "Incomplete native bank")
    for case in cases.values():
        check(not case["reason"], "Original trace has an unresolved stop")
        for i, row in enumerate(case["rows"]):
            # Canonical JSON orders 30.10 before 30.9. The original
            # record stream orders surviving props by their birth serial.
            # The canopy fixture has one object per slot and names
            # each by its unqualified decimal child number.
            order = sorted(row, key=lambda k: -1 if k == "body" else int(k.rsplit(".", 1)[-1]))
            case["rows"][i] = {k: row[k] for k in order}
    return {key: cases[key] for key in keys}, path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "reference", "out", "reader"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--dump", type=Path)
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    args = parser.parse_args()
    args.fast = True
    binary = args.build / ("intro-moves-test" + runner.EXT)
    args.dump = args.dump or args.build / ("skullgirls-foit-dump" + runner.EXT)
    digest = runner.filia.digest
    executable = digest(binary)
    sources = runner.dependencies(args, args.dump)
    before = read(args.reference)
    check(set(before["characters"]) == set(CHARACTERS), "Unexpected roster")
    for field, module in (("comparator", "roster_intros"), ("validator", "roster_intro_merge"),
                          ("rider", "roster_intro_rider"), ("paired", "roster_intro_beowulf"),
                          ("stage", "roster_intro_marie"), ("birth", "roster_intro_birth")):
        check(before[field] == digest(ROOT / "scripts" / (module + ".py")), "Changed " + module)
    check(args.out.resolve() not in args.reference.resolve().parents, "Preserve the prior report")
    merged = dict(before, host=executable, reference=digest(args.reference), replay=digest(Path(__file__)))
    old_rows, new_rows = [], []
    for name in CHARACTERS:
        item = merged["characters"][name]["intro"]
        evidence = Path(item["evidence"])
        report = read(evidence)
        rows = report["results"]
        check(report["character"] == name and report["host"] == before["host"]
              and all(item[k] == v for k, v in summary(rows).items()), "Stale earlier report for " + name)
        cases, source = references(evidence.parent, item, report, sources, args)
        old = keyed(rows, cases, evidence)
        dest = args.out / name
        check(dest.resolve() != evidence.parent.resolve(), "Use a separate replay directory")
        normal = host(binary, args.data, name, cases, output=dest)
        restored = host(binary, args.data, name, cases, True, dest)
        fresh = []
        for key in cases:
            row = compare(cases, key, normal[key], restored[key])
            row["prior_status"] = old[key]["status"]
            if name == "fukua" and "prefix" in old[key]:
                check(row["ended"] and row["body"] == old[key]["prefix"], "Changed hidden end marker")
            fresh.append(row)
        new = dict(report, host=executable, results=fresh, original_path=source.as_posix(),
                   original_file=digest(source), prior_report=digest(evidence))
        output = dest / "report.json"
        output.write_bytes(runner.encode(new))
        gaps = ["Selected mirror entrances only. Automatic choice, audio and rendering are separate checks."]
        if name == "fukua":
            gaps.append("The hidden last Glowball location is visible only in the native trace.")
        if any(row["status"] != "matched" for row in fresh):
            gaps.append("See first differences in the replay report.")
        item.update(**summary(fresh), evidence=output.as_posix(), gaps=gaps)
        old_rows.extend(rows)
        new_rows.extend(fresh)
        print(name, summary(fresh), flush=True)
    check(all(before[k] == v for k, v in summary(old_rows).items()), "Earlier aggregate changed")
    check(len(new_rows) == len(set(r["id"] for r in new_rows)) == 220 and digest(binary) == executable,
          "Missing trial or changed executable")
    merged.update(summary(new_rows))
    (args.out / "combined.json").write_bytes(runner.encode(merged))
    print(summary(new_rows))
    return int(merged["counts"].get("matched", 0) != 220)


if __name__ == "__main__":
    sys.exit(main())

