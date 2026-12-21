"""Compare mirror entrances with independently measured native records and restored play."""

import argparse
import collections
import importlib
import json
from pathlib import Path
import subprocess
import zlib
import gc

import roster_intro_native as native
import roster_intro_points as points
import roster_umbrella_intro as umbrella
from roster_inventory import CHARACTERS
from roster_reference import RosterReference

runner = importlib.import_module("compare-roster")
ROOT = runner.ROOT


def trial(key, info, restore):
    slug, variant, side, right = key.split(".")
    side = int(side)
    variant = int(variant)
    count = max(1, len(info["rows"]))
    cycle = (variant - side) % info["count"]
    return f"{key} {side} {right} {cycle} {count} {count // 3 if restore else -1}"


def host(binary, data, slug, cases, restore=False, output=None):
    lines = [slug] + [trial(k, v, restore) for k, v in cases.items()]
    stream = "\n".join(lines) + "\n"
    raw = subprocess.check_output([binary, data, "--roster-intro"], input=stream.encode("ascii"), timeout=500)
    if output:
        output.mkdir(exist_ok=True, parents=True)
        mark = "restore" if restore else "intro"
        (output / (mark + ".txt")).write_bytes(raw)
        (output / (mark + ".in")).write_text(stream)
    result = {k: [] for k in cases}
    for line in raw.decode("ascii").splitlines():
        key, tick, variant, *values = line.split()
        rows = result[key]
        if (
            int(tick) != len(rows)
            or int(variant) != int(key.split(".")[1])
            or len(rows) >= max(1, len(cases[key]["rows"]))
        ):
            raise ValueError(line)
        if values == ["end"]:
            rows.append(None)
            continue
        values = list(map(float, values))
        n = len(native.FIELDS)
        if len(values) < n or (len(values) - n) % (n + 3):
            raise ValueError(line)
        row = {"body": values[:n]}
        for i in range(n, len(values), n + 3):
            cid, entity, parent = map(int, values[i : i + 3])
            row[f"{cid}.{entity}"] = [*values[i + 3 : i + 3 + n], parent]
        rows.append(row)
    for k, rows in result.items():
        if (
            not rows
            or None in rows[:-1]
            or rows[-1] is not None
            and len(rows) != max(1, len(cases[k]["rows"]))
        ):
            raise ValueError("truncated " + k)
    return result


def compare(cases, key, actual, restored):
    slug, v, slot, right = key.split(".")
    side = int(slot)
    info = cases[key]
    rows = info["rows"]
    n = info["count"]
    mirror = f"{slug}.{(int(v) + 1 - 2 * side) % n}.{1 - side}.{1 - int(right)}"
    partner = cases.get(mirror, {})
    known = slug != "umbrella" and not info["reason"] and partner and not partner["reason"]
    at_end = known and len(partner["rows"]) <= len(rows)
    fields = native.UMBRELLA if slug == "umbrella" else native.FIELDS
    checked = props = 0
    first = None
    counts = collections.Counter()
    ids = {}
    for tick, ref in enumerate(rows):
        diff = {}
        h = actual[tick] if tick < len(actual) else None
        if h is None:
            if not (
                tick == len(rows) - 1 and not info["reason"] and slug != "umbrella" and (not known or at_end)
            ):
                diff["scene"] = ["live", "end"]
        else:
            if tick == len(rows) - 1 and at_end:
                diff["scene"] = ["end", "live"]
            checked += 1

            def groups(row):
                groups = collections.defaultdict(list)
                for k in row:
                    child = k.split(".")[0]
                    if slug == "umbrella" and child != "body" and int(child) not in umbrella.SLOTS:
                        continue
                    groups[child].append(k)
                return groups

            a, b = groups(ref), groups(h)
            for name in sorted(set(a) | set(b)):
                if len(a[name]) != len(b[name]):
                    diff[name + ".count"] = [len(a[name]), len(b[name])]
                for expected, seen in zip(a[name], b[name]):
                    if name != "body":
                        props += 1
                        if ids.setdefault(expected, seen) != seen:
                            diff[expected + ".serial"] = [ids[expected], seen]
                    for label, x, y in zip(fields, ref[expected], h[seen]):
                        if not runner.filia.equal(x, y):
                            diff[expected + "." + label] = [x, y]
        if diff and first is None:
            first = {"tick": tick, "diff": diff}
        counts.update(diff.keys())
    rollback = actual != restored
    return dict(
        id=key,
        entry=info["entry"],
        ticks=len(rows),
        body=checked,
        props=props,
        ended=bool(actual and actual[-1] is None),
        status="different" if first or rollback else "unsupported" if info["reason"] else "matched",
        first=first,
        rollback=rollback,
        fields=dict(counts),
        reason=info["reason"],
    )


def originals(args, dump, slug, output, inputs):
    key = runner.key([slug, inputs])
    cache = output / (key + ".z")
    if cache.exists() and not args.fresh:
        saved = json.loads(zlib.decompress(cache.read_bytes()))
        if (
            saved["sources"] != inputs
            or saved["character"] != slug
            or runner.key(saved["cases"]) != saved["key"]
        ):
            raise ValueError(f"Stale or damaged reference {cache}")
        return saved["cases"]
    factory = RosterReference
    if args.fast:
        from roster_fast import FastRosterReference

        factory = FastRosterReference
    oracle = factory(args.exe, dump, args.data, args.modules)
    scene = (points.PointEntrance if slug in points.CHARACTERS else native.Entrance)(oracle, slug)
    cases = {}
    if not scene.clips:
        raise ValueError(f"No entrance for {slug}")
    for i, clip in enumerate(scene.clips):
        for side, right in ((0, 1), (0, 0), (1, 1), (1, 0)):
            id_ = f"{slug}.{i}.{side}.{right}"
            info = native.capture(scene, side, right, i)
            info.update(entry=clip["name"], index=clip["index"], count=len(scene.clips))
            cases[id_] = info
    saved = dict(sources=inputs, character=slug, key=runner.key(cases), cases=cases)
    # Preserve creation order for actors sharing a child ID in the same tick.
    cache.write_bytes(zlib.compress(json.dumps(saved, allow_nan=False).encode(), 1))
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, default=ROOT / "build/roster-w42")
    parser.add_argument("--dump", type=Path)
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument(
        "--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe"
    )
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--out", type=Path, default=ROOT / "build/roster-results/intros")
    parser.add_argument("--character", choices=CHARACTERS, action="append")
    parser.add_argument("--fast", action="store_true", help="Use the existing fast original executor")
    parser.add_argument(
        "--fresh", action="store_true", help="Remeasure the original even when the input digest is unchanged"
    )
    args = parser.parse_args()
    dump = args.dump or args.build / ("skullgirls-foit-dump" + runner.EXT)
    binary = args.build / ("intro-moves-test" + runner.EXT)
    sources = runner.dependencies(args, dump)
    for name in (
        "roster_intro_native",
        "roster_anchors",
        "roster_entities",
        "roster_umbrella_intro",
        "roster_hunger",
    ):
        path = ROOT / ("scripts/" + name + ".py")
        sources[path.name] = runner.filia.digest(path)
    overview = {
        "characters": {},
        "sources": sources,
        "host": runner.filia.digest(binary),
        "comparator": runner.filia.digest(Path(__file__)),
    }
    failed = False
    for slug in args.character or CHARACTERS:
        output = args.out / slug
        output.mkdir(exist_ok=True, parents=True)
        inputs = dict(sources)
        if slug in points.CHARACTERS:
            adapter = Path(points.__file__)
            inputs[adapter.name] = runner.filia.digest(adapter)
        cases = originals(args, dump, slug, output, inputs)
        gc.collect()
        h = host(binary, args.data, slug, cases, output=output)
        restored = host(binary, args.data, slug, cases, True, output)
        results = [compare(cases, k, h[k], restored[k]) for k in cases]
        path = output / "report.json"
        path.write_bytes(
            runner.encode(
                dict(
                    character=slug,
                    host=overview["host"],
                    comparator=overview["comparator"],
                    original=runner.key(cases),
                    sources=inputs,
                    results=results,
                )
            )
        )
        counts = dict(collections.Counter(r["status"] for r in results))
        gaps = ["Entrance selection, sound and rendering are outside these record checks."]
        if slug == "umbrella":
            gaps.append("185 ticks with body and canopy props. The manager uses its own resource test.")
        gaps.extend(sorted(set(r["reason"] for r in results if r["reason"])))
        if counts.get("different"):
            gaps.append("See first divergent fields by entrance in report.json.")
        stats = dict(
            status="partial",
            checked=len(results),
            counts=counts,
            frames=sum(r["body"] for r in results),
            props=sum(r["props"] for r in results),
            rollback_differences=sum(r["rollback"] for r in results),
            gaps=gaps,
            evidence=path.as_posix(),
        )
        overview["characters"][slug] = {"intro": stats}
        (args.out / "report.json").write_bytes(runner.encode(overview))
        print(
            slug,
            counts,
            stats["frames"],
            "body ticks,",
            stats["props"],
            "prop ticks,",
            stats["rollback_differences"],
            "restore failures",
            flush=True,
        )
        failed |= counts.get("matched", 0) != len(results)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
