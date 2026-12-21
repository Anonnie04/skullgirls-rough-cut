"""Check paired Beowulf entrances with the scene seed and camera used by the host input."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import zlib

from filia_reference import _Viewport
import roster_intro_merge as merge
import roster_intro_rider as rider
from roster_intro_points import PointEntrance
from roster_intros import ROOT, compare, host, native, runner
from roster_move_camera import _bounds


NAME = "beowulf"
SEED = 1


class Mirror(PointEntrance):
    def __init__(self, oracle):
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import UC_X86_REG_ECX

        super().__init__(oracle, NAME)
        cpu = getattr(self.native.cpu, "cpu", self.native.cpu)

        def observe(machine, pc, size, unused):
            self.draws.append([self.tick, self.side, machine.reg_read(UC_X86_REG_ECX),
                               int.from_bytes(machine.mem_read(0xC5EFE4, 4), "little")])

        cpu.hook_add(UC_HOOK_CODE, observe, begin=0x48BE70, end=0x48BE70)

    def actor(self, slot, table, side, right):
        # Split this fixture's arena into nonoverlapping slots for the
        # two mirror entrants, including their independent prop clocks.
        merge.check(slot < 32, "Too many paired entrance actors")
        actor = super().actor(slot + 32 * side, table, side, right)
        if slot:
            self.native.put(actor.actor + 0x2D8, "I", self.bodies[1 - side].actor)
        if slot and table.moves[0]["name"] == "Camera_Flash":
            # 004981D0 normally publishes the view before the first
            # record. The flash computes its position only on that pass.
            saved = self.native.cpu.mem_read(0xC5EA4C, 4)
            self.native.put(0xC5EA4C, "I", self.view.base)
            try:
                _bounds(actor)
                merge.check([actor.slot(k) for k in range(15, 19)] == self.edges,
                            "Native viewport and marker bounds differ")
            finally:
                self.native.cpu.mem_write(0xC5EA4C, bytes(saved))
        return actor

    def play(self, side, right, variant, limit):
        self.tick, self.side, self.draws = -1, -1, []
        selected = self.actor(0, self.table, side, right)
        opponent = self.actor(0, self.table, 1 - side, not right)
        opponent.x, opponent.enemy_x = selected.enemy_x, selected.x
        self.bodies = [opponent, selected] if side else [selected, opponent]
        self.view = _Viewport(selected)
        for i, point in enumerate(self.bodies):
            self.native.put(point.actor + 0x2D8, "I", self.bodies[1 - i].actor)
            self.view.actor(self.view.bodies[i], i, point.x, 0, point.right,
                            self.table.fighter["camera_bounds"])
        viewport = self.view.update(True)
        self.edges = [viewport[4], viewport[5], viewport[6] + 64, viewport[7] + 64]
        partner = (variant + 1 - 2 * side) % len(self.clips)
        actors = [self.turns(point, i, variant if i == side else partner, limit)
                  for i, point in enumerate(self.bodies)]
        for turns in actors:
            next(turns)
        merge.check(not self.draws, "An earlier draw occurred during marker setup")
        self.native.put(0xC5EFE4, "I", SEED)
        for t in range(limit):
            self.tick = t
            rows = []
            for i, turns in enumerate(actors):
                self.side = i
                rows.append(next(turns, None))
            row = rows[side]
            if row is None:
                return
            yield row
            if not row["body"][10]:
                return


def verify(key, old, current, draws):
    _, variant, slot, right = key.split(".")
    side = int(slot)
    merge.check(not old["reason"] and not current["reason"], "Incomplete entrance")
    frames = current["rows"]
    merge.check(len(frames) == len(old["rows"]) and frames[-1]["body"][10] == 0,
                "Changed completion boundary")
    first = next((i for i, (a, b) in enumerate(zip(old["rows"], frames)) if a != b), None)
    merge.check(first == (None, 30, 110)[int(variant)], "Unexpected first changed sample")
    prefix = len(frames) if first is None else first
    merge.check(runner.encode(frames[:prefix]) == runner.encode(old["rows"][:prefix]),
                "Changed native prefix")
    seed = SEED
    for tick, actor, bound, state in draws:
        merge.check(0 <= tick < len(frames) and actor in (0, 1) and bound in (12, 100, 300, 1000)
                    and seed == state, "Unexpected scene random draw")
        seed = (seed * 0x41C64E6D + 0x3039) & 0xFFFFFFFF
    if variant == "1":
        if not side:
            merge.check(draws[0] == [0, 1, 1000, SEED], "Missing second player's Wall draw")
        merge.check(next(row for row in draws if row[1] == side)[:3] == [29, side, 12],
                    "Missing first timer draw")
        first_flash = next(i for i, frame in enumerate(frames) if "28.0" in frame)
        merge.check(first_flash == (32, 36)[side], "Unexpected first held-frame flash")
    if variant == "2":
        merge.check(draws[0] == [0, side, 1000, SEED], "Missing Wall draw")
    return prefix


def combined(args, report):
    # The rider validator checks every earlier row and the host digest.
    # Its intermediate result retains the two original companion endings.
    folder = args.out / "rider"
    subprocess.run([
        sys.executable, "-B", rider.__file__, "--reference", args.rider_reference,
        "--combined", args.combined, "--reader", args.reader, "--out", folder,
        "--baseline", args.baseline, "--build", args.build, "--dump", args.dump,
        "--exe", args.exe, "--data", args.data, "--modules", args.modules,
    ], check=True)
    base = merge.read(folder / "combined.json")
    before = base["characters"][NAME]["intro"]
    merge.check(before["original"] == report["baseline"] and base["host"] == report["host"]
                and not before["extended"], "Prior Beowulf replay disagrees")
    gaps = ["Selected mirror entries and seed 1 only. Audio, rendering and automatic selection are outside this check."]
    if any(row["status"] != "matched" for row in report["results"]):
        gaps.append("See the paired report for first differences.")
    before.update(**merge.summary(report["results"]), extended=report["original"], gaps=gaps,
                  evidence=(args.out / "report.json").as_posix())
    rows = [row for item in base["characters"].values()
            for row in merge.read(Path(item["intro"]["evidence"]))["results"]]
    merge.check(len(rows) == len(set(x["id"] for x in rows)) == 220, "Missing or duplicate inputs")
    base.update(merge.summary(rows), paired=runner.filia.digest(Path(__file__)),
                prior_linked=runner.filia.digest(folder / "combined.json"))
    (args.out / "combined.json").write_bytes(runner.encode(base))
    print("Combined", merge.summary(rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "baseline", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--combined", type=Path, help="Validated ordinary plus endings report, before rider")
    parser.add_argument("--rider-reference", type=Path)
    parser.add_argument("--reader", type=Path)
    parser.add_argument("--dump", type=Path)
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    args = parser.parse_args()
    args.fast = True
    args.dump = args.dump or args.build / ("skullgirls-foit-dump" + runner.EXT)
    merge.check(not args.combined or (args.reader and args.rider_reference),
                "Combining requires the occupancy reader and paired rider reference")
    for path in (args.baseline, args.rider_reference, args.combined):
        if path:
            merge.check(path.resolve() != args.out.resolve() and path.resolve() not in args.out.resolve().parents
                        and args.out.resolve() not in path.resolve().parents, "Use a separate output directory")
    binary = args.build / ("intro-moves-test" + runner.EXT)
    digest = runner.filia.digest(binary)
    sources = runner.dependencies(args, args.dump)
    for name in ("roster_intro_native", "roster_anchors", "roster_entities", "roster_umbrella_intro",
                 "roster_hunger", "roster_intro_points"):
        path = ROOT / "scripts" / (name + ".py")
        sources[path.name] = runner.filia.digest(path)
    comparator = runner.filia.digest(Path(merge.ordinary.__file__))
    bank, prior = merge.base_bank(args.baseline / NAME, NAME, sources, digest, comparator)
    for path in (Path(__file__), ROOT / "scripts/roster_move_camera.py",
                 Path(merge.ordinary.__file__), ROOT / "tests/roster_intro_trace.inc"):
        sources[path.name] = runner.filia.digest(path)
    from roster_fast import FastRosterReference

    scene = Mirror(FastRosterReference(args.exe, args.dump, args.data, args.modules))
    cases = {}
    evidence = {}
    for key, old in bank.items():
        _, variant, side, right = key.split(".")
        info = native.capture(scene, int(side), int(right), int(variant))
        count = verify(key, old, info, scene.draws)
        evidence[key] = dict(prefix=count, draws=scene.draws, camera=scene.edges)
        cases[key] = dict(old, **info)
    normal = host(binary, args.data, NAME, cases, output=args.out)
    restored = host(binary, args.data, NAME, cases, True, args.out)
    rows = [dict(compare(cases, key, normal[key], restored[key]), **evidence[key]) for key in cases]
    report = dict(character=NAME, seed=SEED, results=rows, sources=sources, host=digest,
                  original=runner.key(cases), baseline=prior["original"])
    merge.check(runner.filia.digest(binary) == digest, "Host changed during replay")
    (args.out / "native.z").write_bytes(zlib.compress(json.dumps(cases, allow_nan=False).encode()))
    (args.out / "report.json").write_bytes(runner.encode(report))
    print(NAME, merge.summary(rows), flush=True)
    if args.combined:
        combined(args, report)
    return int(any(row["status"] != "matched" for row in rows))


if __name__ == "__main__":
    sys.exit(main())

