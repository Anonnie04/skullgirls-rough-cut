"""Replay Black Dahlia's car rider with the active point as the opponent's target."""

import argparse
from pathlib import Path
import json
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
import zlib

import roster_intro_merge as merge
from roster_intro_merge import check, read, summary
from roster_intro_points import PointEntrance
from roster_intros import ROOT, compare, host, native, runner


NAME = "blackdahlia"
ENTRY = "Intro_Car_ForReal"
RIDER = "BLACKDAHLIA_INTRO_CAR_IMPOSTOR"


class CarEntrance(PointEntrance):
    """Preserve the normal actor clock and share the point's opponent with its rider."""

    def word(self, address):
        return struct.unpack("<I", self.native.cpu.mem_read(address, 4))[0]

    def target(self, actor):
        return self.word(actor + 0x2D8)

    def actor(self, slot, table, side, right):
        actor = super().actor(slot, table, side, right)
        if not slot:
            self.point = actor.actor
            self.events = []
            self.tick = -1
            scan = actor.frame

            def frame():
                self.tick += 1
                return scan()

            actor.frame = frame
        elif table.fighter["entity_name"] == RIDER:
            # 0048BEC0..0048BED8 resolves 19 and 38 by following two
            # opponent links. _Trial gives each isolated clip a dummy
            # that points back to that clip. Share the point's opponent
            # as in the ordinary paired child setup in roster_entities.
            old = self.target(actor.actor)
            other = self.target(self.point)
            check(old and self.target(old) == actor.actor, "Unexpected original rider link")
            check(other and self.target(other) == self.point, "Missing active point link")
            self.native.put(actor.actor + 0x2D8, "I", other)
            run = actor.dispatch

            def dispatch(script):
                read_point = any(e[2][0] == 0x19 for e in script)
                handoff = any(not e[1] and e[4] == [0x38, 0] for e in script)
                if read_point or handoff:
                    check(self.target(self.target(actor.actor)) == self.point, "Stale rider target")
                    before = self.word(self.point + 0x2C4) & 1
                run(script)
                if read_point:
                    self.events.append([self.tick, "read", actor.move["name"]])
                if handoff:
                    after = self.word(self.point + 0x2C4) & 1
                    check((before, after) == (0, 1), "Missing point flag handoff")
                    self.events.append([self.tick, "write", actor.move["name"]])

            actor.dispatch = dispatch
        return actor


def validate(old, linked, events, side):
    check(old["entry"] == ENTRY and not old["reason"] and not linked["reason"], "Incomplete rider")
    check(events == [[128, "read", "JumpRise_Setup"], [196, "write", "JumpLand_Recovery_F"]],
          "Unexpected rider script order")
    rows = linked["rows"]
    check(len(rows) == 380 - 2 * side and rows[-1]["body"][10] == 0, "Incomplete release")
    check(runner.encode(rows[:128]) == runner.encode(old["rows"][:128]), "Changed car prefix")
    check(old["rows"][128]["1.1"][12] == 0 and rows[128]["1.1"][12] > 0, "Missing linked jump")
    check((rows[196]["body"][1], rows[197]["body"][1]) == (4, 6), "Missed point handoff")


def linked_cases(args, cases, original, sources):
    if args.reference:
        report = read(args.reference / "report.json")
        cache = json.loads(zlib.decompress((args.reference / "native.z").read_bytes()))
        check(
            report["baseline"] == original and report["sources"] == sources
            and report["original"] == runner.key(cache) and cache.keys() == cases.keys(),
            "Unrelated saved rider reference",
        )
        prior = merge.keyed(report["results"], cases, args.reference)
    else:
        from roster_fast import FastRosterReference

        scene = CarEntrance(FastRosterReference(args.exe, args.dump, args.data, args.modules), NAME)
    revised = {}
    evidence = {}
    for key, old in cases.items():
        if old["entry"] != ENTRY:
            if args.reference:
                check(cache[key] == old, "Changed non-car control")
            revised[key] = old
            continue
        _, variant, side, right = key.split(".")
        if args.reference:
            updated = cache[key]
            events = prior[key]["events"]
        else:
            updated = native.capture(scene, int(side), int(right), int(variant))
            events = scene.events
        validate(old, updated, events, int(side))
        revised[key] = dict(old, rows=updated["rows"])
        evidence[key] = dict(prefix=128, events=events, previous_ticks=len(old["rows"]))
    check(len(evidence) == 4, "Expected both sides and facings")
    return revised, evidence


def overlay(args, report):
    # Revalidate every input of the older combined report, without
    # rewriting its source directories or replacing its reference keys.
    combined = read(args.combined)
    check(Path(combined["baseline"]).resolve() == args.baseline.resolve(), "Wrong baseline")
    with TemporaryDirectory() as folder:
        staged = Path(folder) / "combined.json"
        subprocess.run([
            sys.executable, "-B", merge.__file__, "--out", staged, "--reader", args.reader,
            "--build", args.build, "--dump", args.dump, "--data", args.data,
            "--modules", args.modules, "--exe", args.exe, "--baseline", combined["baseline"],
            "--anchor", combined["anchor"], "--endings", combined["endings"],
        ], check=True)
        check(staged.read_bytes() == args.combined.read_bytes(), "Changed combined evidence")
    rows = report["results"]
    prior = combined["characters"][NAME]["intro"]
    check(prior["original"] == report["baseline"] and combined["host"] == report["host"],
          "Rider and combined report disagree")
    check(prior["checked"] == len(rows) and not prior["extended"], "Overlapping extension")
    gaps = ["Entrance selection, sound and rendering are outside these record checks."]
    if any(row["status"] != "matched" for row in rows):
        gaps.append("See the rider report for first differences.")
    prior.update(**summary(rows), extended=report["original"], gaps=gaps,
                 evidence=(args.out / "report.json").as_posix())
    total = [row for fighter in combined["characters"].values()
             for row in read(Path(fighter["intro"]["evidence"]))["results"]]
    check(len(total) == len(set(r["id"] for r in total)) == 220, "Overlapping or missing inputs")
    combined.update(summary(total), rider=runner.filia.digest(Path(__file__)),
                    prior_combined=runner.filia.digest(args.combined))
    (args.out / "combined.json").write_bytes(runner.encode(combined))
    print("Combined", summary(total))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "baseline", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--combined", type=Path, help="Revalidate an earlier combined report and add the rider")
    parser.add_argument("--reader", type=Path, help="Occupancy reader used by the combined report")
    parser.add_argument("--reference", type=Path, help="Optional prior rider output with identical native inputs")
    parser.add_argument("--dump", type=Path)
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    args = parser.parse_args()
    args.fast = True
    args.dump = args.dump or args.build / ("skullgirls-foit-dump" + runner.EXT)
    check(not args.combined or args.reader, "Merging requires the same occupancy reader")
    for path in (args.baseline, args.reference, args.combined):
        if path:
            check(path.resolve() != args.out.resolve() and path.resolve() not in args.out.resolve().parents
                  and args.out.resolve() not in path.resolve().parents, "Use a distinct rider output")
    binary = args.build / ("intro-moves-test" + runner.EXT)
    digest = runner.filia.digest(binary)
    sources = runner.dependencies(args, args.dump)
    for name in ("roster_intro_native", "roster_anchors", "roster_entities", "roster_umbrella_intro",
                 "roster_hunger", "roster_intro_points"):
        f = ROOT / "scripts" / (name + ".py")
        sources[f.name] = runner.filia.digest(f)
    comparator = runner.filia.digest(Path(merge.ordinary.__file__))
    cases, original = merge.base_bank(args.baseline / NAME, NAME, sources, digest, comparator)
    before = merge.keyed(original["results"], cases, args.baseline)
    sources.update({Path(__file__).name: runner.filia.digest(Path(__file__)), "roster_intros.py": comparator})
    linked, evidence = linked_cases(args, cases, original["original"], sources)
    normal = host(binary, args.data, NAME, linked, output=args.out)
    restored = host(binary, args.data, NAME, linked, True, args.out)
    rows = []
    for key in cases:
        row = compare(linked, key, normal[key], restored[key])
        if key in evidence:
            row.update(evidence[key])
        else:
            # The host input is unchanged. The paired scene ends once
            # both entrances finish. A shorter car can therefore move
            # the other entrance's *expected* final hidden marker.
            original_row = compare(cases, key, normal[key], restored[key])
            check(original_row == before[key], "Non-car replay changed against the original reference")
            if row != original_row:
                slug, v, side, right = key.split(".")
                partner = (int(v) + 1 - 2 * int(side)) % cases[key]["count"]
                other = f"{slug}.{partner}.{1 - int(side)}.{1 - int(right)}"
                check(other in evidence, "Unrelated control changed")
                check(set(row["fields"]) | set(original_row["fields"]) == {"scene"},
                      "Unexpected change outside the end marker")
                row.update(linked_partner=other, previous_status=original_row["status"])
        rows.append(row)
    check(digest == runner.filia.digest(binary), "Changed executable during comparison")
    report = dict(character=NAME, host=digest, baseline=original["original"], original=runner.key(linked),
                  results=rows, sources=sources)
    (args.out / "native.z").write_bytes(zlib.compress(json.dumps(linked, allow_nan=False).encode()))
    (args.out / "report.json").write_bytes(runner.encode(report))
    print(NAME, summary(rows), flush=True)
    if args.combined:
        overlay(args, report)
    return int(any(row["status"] != "matched" for row in rows))


if __name__ == "__main__":
    sys.exit(main())

