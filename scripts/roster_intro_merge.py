"""Validate and merge ordinary and extended intro reports without changing either bank."""

import argparse
from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import zlib

import roster_intro_endings as endings
import roster_intro_points as points
import roster_intros as ordinary
from roster_intros import CHARACTERS, ROOT, runner


def check(value, detail):
    if not value:
        raise ValueError(detail)


def read(path):
    return json.loads(path.read_bytes())


def keyed(rows, ids, name):
    check([row["id"] for row in rows] == list(ids), f"Missing, duplicate or reordered inputs in {name}")
    return {row["id"]: row for row in rows}


def base_bank(folder, name, expected, digest, comparator):
    report = read(folder / "report.json")
    check(
        report["character"] == name and report["host"] == digest and report["comparator"] == comparator,
        f"Stale host or comparison in {folder}",
    )
    check(report["sources"] == expected, f"Stale original dependencies in {folder}")
    saved = json.loads(zlib.decompress((folder / (runner.key([name, expected]) + ".z")).read_bytes()))
    cases = saved["cases"]
    check(
        saved["character"] == name
        and saved["sources"] == expected
        and runner.key(cases) == saved["key"] == report["original"],
        f"Invalid original cache in {folder}",
    )
    count = len(cases) // 4
    check(
        count
        and list(cases)
        == [
            f"{name}.{variant}.{side}.{right}"
            for variant in range(count)
            for side, right in ((0, 1), (0, 0), (1, 1), (1, 0))
        ],
        f"Unpaired entrances for {name}",
    )
    return cases, report


def extended_bank(folder, name, common, report, cases, sources):
    later = read(folder / "report.json")
    check(
        later["character"] == name
        and later["host"] == common["host"] == report["host"]
        and later["sources"] == common["sources"] == sources
        and later["baseline"] == report["original"],
        f"Unrelated extension in {folder}",
    )
    saved = json.loads(zlib.decompress((folder / "native.z").read_bytes()))
    check(
        saved.keys() == cases.keys() and runner.key(saved) == later["original"],
        f"Changed ending bank in {folder}",
    )
    observations = keyed(later["results"], cases, folder)
    result = {}
    for key, old in cases.items():
        new = saved[key]
        row = observations[key]
        if not old["reason"]:
            check(new == old and "prefix" not in row, f"Control changed in {key}")
            result[key] = old
            continue
        count = len(old["rows"])
        check(
            row["prefix"] == count
            and row["previous_stop"] == old["reason"]
            and len(row["events"]) == 1
            and new == dict(old, reason=None, rows=old["rows"] + [new["rows"][-1]])
            and runner.encode(old["rows"]) == runner.encode(new["rows"][:count])
            and new["rows"][-1]["body"][10] == 0,
            f"Invalid continuation in {key}",
        )
        # The canonical JSON sorts object keys lexically. Restore creation
        # order for comparing props that share the same child number.
        last = new["rows"][-1]
        ordered = sorted(last, key=lambda k: -1 if k == "body" else int(k.split(".")[1]))
        result[key] = dict(new, rows=old["rows"] + [{k: last[k] for k in ordered}])
    return result, later


def replay(folder, binary, data, name, cases, report):
    expected = keyed(report["results"], cases, folder)
    with TemporaryDirectory() as tmp:
        out = Path(tmp)
        normal = ordinary.host(binary, data, name, cases, False, out)
        restored = ordinary.host(binary, data, name, cases, True, out)
        for item in ("intro.in", "restore.in", "intro.txt", "restore.txt"):
            check(
                (folder / item).read_bytes() == (out / item).read_bytes(), f"Changed replay {folder / item}"
            )
    for key in cases:
        result = ordinary.compare(cases, key, normal[key], restored[key])
        row = expected[key]
        check(all(row[k] == v for k, v in result.items()), f"Incorrect status or counts for {key}")
        if "prefix" in row and name == "fukua":
            check(row["ended"] and row["body"] == row["prefix"], f"Unexpected Glowball boundary {key}")
        if "incomplete_positions" in row:
            incomplete = any(k.endswith(".count") or k == "scene" for k in result["fields"])
            check(incomplete == row["incomplete_positions"], f"Changed position coverage for {key}")
    return expected


def summary(rows):
    return dict(
        checked=len(rows),
        counts=dict(Counter(r["status"] for r in rows)),
        frames=sum(r["body"] for r in rows),
        props=sum(r["props"] for r in rows),
        rollback_differences=sum(r["rollback"] for r in rows),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "baseline", "endings", "anchor", "reader", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument(
        "--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe"
    )
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--dump", type=Path)
    args = parser.parse_args()
    for folder in (args.baseline, args.anchor, args.endings):
        check(folder.resolve() not in args.out.resolve().parents, "Write the merge outside the input reports")
    args.fast = True
    binary = args.build / ("intro-moves-test" + runner.EXT)
    dump = args.dump or args.build / ("skullgirls-foit-dump" + runner.EXT)
    digest = runner.filia.digest(binary)
    sources = runner.dependencies(args, dump)
    for item in (
        "roster_intro_native",
        "roster_anchors",
        "roster_entities",
        "roster_umbrella_intro",
        "roster_hunger",
    ):
        path = ROOT / "scripts" / (item + ".py")
        sources[path.name] = runner.filia.digest(path)
    before = read(args.baseline / "report.json")
    supplement = read(args.endings / "report.json")
    comparator = runner.filia.digest(Path(ordinary.__file__))
    check(
        before["host"] == supplement["host"] == digest
        and before["sources"] == sources
        and before["comparator"] == comparator
        and set(before["characters"]) == set(CHARACTERS),
        "The host, source files or roster disagree",
    )
    selected = {"fukua", "painwheel", "annie"}
    check(set(supplement["characters"]) == selected, "Unexpected ending set")
    extra = dict(sources)
    for path in (
        Path(endings.__file__),
        args.reader,
        args.data / "characters-art.gfs",
        ROOT / "tests/roster_intro_occupancy.cpp",
        Path(ordinary.__file__),
    ):
        extra[path.name] = runner.filia.digest(path)
    merged = dict(
        host=digest,
        comparator=comparator,
        validator=runner.filia.digest(Path(__file__)),
        baseline=args.baseline.as_posix(),
        endings=args.endings.as_posix(),
        anchor=args.anchor.as_posix(),
        characters={},
    )
    total = []
    ending_totals = Counter()
    extended = Counter()
    for name in CHARACTERS:
        inputs = dict(sources)
        if name in points.CHARACTERS:
            adapter = Path(points.__file__)
            inputs[adapter.name] = runner.filia.digest(adapter)
        folder = args.baseline / name
        cases, report = base_bank(folder, name, inputs, digest, comparator)
        anchored = read(args.anchor / name / "report.json")
        check(
            report["original"] == anchored["original"] and report["sources"] == anchored["sources"],
            f"Frozen reference changed for {name}",
        )
        rows = replay(folder, binary, args.data, name, cases, report)
        prior = before["characters"][name]["intro"]
        check(all(prior[k] == v for k, v in summary(rows.values()).items()), f"Bad summary for {name}")
        reference = dict(original=report["original"], extended=None)
        gaps = list(prior["gaps"])
        if name in selected:
            folder = args.endings / name
            revised, later = extended_bank(folder, name, supplement, report, cases, extra)
            final = replay(folder, binary, args.data, name, revised, later)
            for key, row in final.items():
                if not cases[key]["reason"]:
                    check(all(row[k] == v for k, v in rows[key].items()), f"Changed control in {key}")
                else:
                    if rows[key]["first"]:
                        check(rows[key]["first"] == row["first"], f"Changed first difference in {key}")
                    extended.update([row["status"]])
            reference["extended"] = later["original"]
            rows = final
            stats = summary(rows.values())
            missing = sum(row["incomplete_positions"] for row in rows.values())
            check(
                supplement["characters"][name]
                == dict(
                    counts=stats["counts"],
                    body=stats["frames"],
                    props=stats["props"],
                    rollback=stats["rollback_differences"],
                    incomplete_positions=missing,
                ),
                f"Bad extension summary for {name}",
            )
            ending_totals.update(stats["counts"])
            gaps = ["Entrance selection, sound and rendering are outside these record checks."]
            if name == "fukua":
                gaps.append("The final Glowball position is visible only in the native trace.")
            if missing:
                gaps.append(f"{missing} inputs have incomplete positional coverage before the end marker.")
            if stats["counts"].get("different"):
                gaps.append("See first divergent fields by entrance in report.json.")
        total.extend(rows.values())
        merged["characters"][name] = {
            "intro": dict(
                status="partial",
                **summary(rows.values()),
                **reference,
                evidence=(folder / "report.json").as_posix(),
                gaps=gaps,
            )
        }
        print(name, merged["characters"][name]["intro"]["counts"], flush=True)
    check(
        ending_totals == supplement["counts"]
        and extended == supplement["extended"]
        and sum(extended.values()) == 24,
        "Bad ending totals",
    )
    check(
        len(total) == len(set(row["id"] for row in total)) == 220 and digest == runner.filia.digest(binary),
        "Incomplete or changed host replay",
    )
    merged.update(summary(total))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(runner.encode(merged))
    print(summary(total), args.out)


if __name__ == "__main__":
    main()
