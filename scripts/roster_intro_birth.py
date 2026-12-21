"""Audit immediate entrance marker ordering while retaining earlier staged results."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
import zlib

import roster_intro_beowulf as camera
import roster_intro_marie as flames
from roster_intro_merge import check, read, summary
from roster_intros import ROOT, runner, compare, host, native


def launch(obj):
    """Run the first script on creation, deferring its movement to the stage pass."""
    dispatch = obj.dispatch

    def spawn(script):
        obj.dispatch = dispatch
        dispatch(script)
        check(obj.slot(0x3A) != 0, "Expected a nonzero birth marker")
        clock = obj.frame
        movement = obj.native.step
        held = []

        def defer(*args, **kwargs):
            # Record the exact pending velocity and CA/CB displacement.
            # The final 39 determines whether to apply the carrier step.
            held.append((args, kwargs))
            return args[0], args[1], args[2], args[3], args[5]

        obj.native.step = defer
        try:
            row = clock()
        finally:
            obj.native.step = movement
        check(len(held) == 1, "Unexpected number of motion passes at birth")

        def commit():
            obj.frame = clock
            args, kwargs = held.pop()
            obj.x, obj.y, vx, vy, obj.support = movement(obj.x, obj.y, *args[2:], **kwargs)
            obj.set(0x9E, vx)
            obj.set(0x9F, vy)
            row[4:6] = [obj.x, obj.y]
            row[12:14] = [vx, vy]
            return row

        obj.frame = commit

    obj.dispatch = spawn


class Flash(camera.Mirror):
    def actor(self, slot, table, side, right):
        obj = super().actor(slot, table, side, right)
        if slot and table.moves[0]["name"] == "Camera_Flash":
            launch(obj)
        return obj


class Sparks(flames.Stage):
    def actor(self, slot, table, side, right):
        obj = super().actor(slot, table, side, right)
        if slot and table.fighter["entity_name"] == "SKULLGIRL_BACK_FLAME":
            original = obj.dispatch

            def attach(script):
                # The shared stage installs the real source before the
                # spawn script. Only particles have a flame as spawner.
                obj.dispatch = original
                if obj.source.fighter["entity_name"] == "SKULLGIRL_BACK_FLAME":
                    launch(obj)
                obj.dispatch(script)

            obj.dispatch = attach
        return obj


def boundary(key):
    slug, variant, side, _ = key.split(".")
    if slug == "beowulf" and variant == "1":
        return (32, 36)[int(side)]
    if slug == "marie":
        return {"0": 11, "2": 5}.get(variant)
    return None


def bank(path, intro, host_digest):
    folder = path.parent
    report = read(path)
    raw = json.loads(zlib.decompress((folder / "native.z").read_bytes()))
    check(report["original"] == runner.key(raw) == intro["extended"]
          and report["host"] == host_digest and report["baseline"] == intro["original"],
          "Unrelated paired bank")
    for case in raw.values():
        for i, row in enumerate(case["rows"]):
            order = sorted(row, key=lambda k: -1 if k == "body" else int(k.split(".")[1]))
            case["rows"][i] = {k: row[k] for k in order}
    return report, raw


def audit(key, old, new, draws):
    start = boundary(key)
    check(start is not None and not old["reason"] and not new["reason"], "Incomplete birth replay")
    a, b = old["rows"], new["rows"]
    check(len(a) == len(b) and b[-1]["body"][10] == 0, "Changed release boundary")
    check(runner.encode(a[:start]) == runner.encode(b[:start]) and a[start] != b[start],
          "Unexpected first changed sample")
    side = int(key.split(".")[2])
    seed = 1
    for tick, player, width, before in draws:
        check(before == seed and 0 <= tick < len(a) and player in (0, 1) and width > 0,
              "Unexpected native random draw")
        seed = (seed * 0x41C64E6D + 0x3039) & 0xFFFFFFFF
    bounds = [width for tick, player, width, _ in draws if tick == start and player == side]
    expected = [100, 300, 12] if key.startswith("beowulf.") else [5, 4, 40, 1000, 360, 3, 100, 1]
    check(bounds == expected, "Missing first child clock or delayed parent draw")
    return start


def run(args, slug, base, binary):
    from roster_fast import FastRosterReference

    item = base["characters"][slug]["intro"]
    path = Path(item["evidence"])
    prior, cases = bank(path, item, base["host"])
    check(prior["character"] == slug, "Fighter mismatch")
    deps = runner.dependencies(args, args.dump)
    check(all(prior["sources"].get(k) == v for k, v in deps.items()), "Stale native inputs")
    adapter = camera if slug == "beowulf" else flames
    check(prior["sources"][Path(adapter.__file__).name] == runner.filia.digest(Path(adapter.__file__)),
          "Stale paired adapter")
    old = {r["id"]: r for r in prior["results"]}
    oracle = FastRosterReference(args.exe, args.dump, args.data, args.modules)
    scene = Flash(oracle) if slug == "beowulf" else Sparks(oracle)
    scene.seed, scene.cleanup = 1, True
    info = {}
    for key, earlier in cases.items():
        if boundary(key) is None:
            continue
        _, variant, side, right = key.split(".")
        now = native.capture(scene, int(side), int(right), int(variant))
        first = audit(key, earlier, now, scene.draws)
        info[key] = dict(prefix=first, draws=scene.draws, previous_status=old[key]["status"])
        if slug == "marie":
            check(scene.events == old[key]["retirement"], "Changed spawner retirement")
            info[key]["retirement"] = scene.events
        cases[key] = dict(earlier, **now)
        print(key, first, len(scene.draws), flush=True)
    folder = args.out / slug
    a = host(binary, args.data, slug, cases, output=folder)
    b = host(binary, args.data, slug, cases, True, folder)
    rows = []
    for key in cases:
        result = compare(cases, key, a[key], b[key])
        if key in info:
            result.update(info[key])
        else:
            check(all(old[key][k] == v for k, v in result.items()), "Changed control " + key)
        rows.append(result)
    check(len(info) == (4 if slug == "beowulf" else 8), "Missing launch trial")
    report = dict(character=slug, baseline=prior["original"], host=base["host"],
                  original=runner.key(cases), sources=prior["sources"], results=rows)
    report["sources"][Path(__file__).name] = runner.filia.digest(Path(__file__))
    (folder / "native.z").write_bytes(zlib.compress(json.dumps(cases, allow_nan=False).encode()))
    (folder / "report.json").write_bytes(runner.encode(report))
    gaps = ["Selected mirror entries only. Rendering, audio and automatic selection are separate."]
    if any(row["status"] != "matched" for row in rows):
        gaps.append("See first differences in the immediate birth comparison.")
    item.update(**summary(rows), birth=report["original"], evidence=(folder / "report.json").as_posix(),
                gaps=gaps)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "combined", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--dump", type=Path)
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    args = parser.parse_args()
    args.dump = args.dump or args.build / ("skullgirls-foit-dump" + runner.EXT)
    args.fast = True
    check(args.combined.resolve() != (args.out / "combined.json").resolve(), "Preserve the earlier report")
    binary = args.build / ("intro-moves-test" + runner.EXT)
    base = read(args.combined)
    check(base["host"] == runner.filia.digest(binary)
          and base["stage"] == runner.filia.digest(Path(flames.__file__))
          and base["paired"] == runner.filia.digest(Path(camera.__file__)), "Unrelated prior report")
    earlier = []
    for slug, item in base["characters"].items():
        intro = item["intro"]
        report = read(Path(intro["evidence"]))
        check(report["host"] == base["host"] and report["character"] == slug and "birth" not in intro
              and all(intro[k] == v for k, v in summary(report["results"]).items()),
              "Stale earlier result " + slug)
        earlier.extend(report["results"])
    check(all(base[k] == v for k, v in summary(earlier).items()), "Earlier aggregate changed")
    for slug in ("beowulf", "marie"):
        run(args, slug, base, binary)
    rows = [r for item in base["characters"].values()
            for r in read(Path(item["intro"]["evidence"]))["results"]]
    check(len(rows) == len(set(r["id"] for r in rows)) == 220 and runner.filia.digest(binary) == base["host"],
          "Missing or duplicated input or changed host")
    changes = Counter((r["previous_status"], r["status"]) for r in rows if boundary(r["id"]) is not None)
    check(sum(changes.values()) == 12, "Expected twelve updated references")
    base.update(summary(rows), birth=runner.filia.digest(Path(__file__)),
                prior_stage=runner.filia.digest(args.combined))
    (args.out / "combined.json").write_bytes(runner.encode(base))
    print(summary(rows), changes)
    return int(base["counts"].get("matched", 0) != 220)


if __name__ == "__main__":
    sys.exit(main())

