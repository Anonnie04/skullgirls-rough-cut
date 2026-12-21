"""Independent replay of Peacock's taunted weight and its eight secondary balls."""

import argparse
from collections import Counter
from copy import copy
import hashlib
import importlib
import json
from pathlib import Path
import sys

from peacock_projectiles import (ROOT, EXT, BIKE_BANK, AirRecords, FiliaReference,
                                 PeacockCollision, PeacockPoint, Reference, Shot,
                                 UnsupportedTransition, bits, diagnostics, digest,
                                 probes, simulate)
from roster_fast import _Arena, _FastEngine


class WeightShot(Shot):
    def __init__(self, owner, spawn, ordinal, spawner=None):
        # These spawn scripts read 91:AE, 91:AF or B0:20 through the
        # immediate spawner. Install the relation before dispatch.
        super().__init__(owner, dict(spawn, script=[]), ordinal)
        if spawner is not None:
            self.native.put(self.actor + 0x2E4, "I", spawner.actor)
            self.sign = int(spawner.slot(0x38))
            self.right = self.sign > 0
            self.set(0x38, self.sign)
        self.dispatch(spawn["script"])

    def run_record(self, record):
        frame = self.move["frames"][record]
        if self.child == 33 and self.move["name"] == "LeiLeiWeight_Land" and frame["spawns"]:
            # 0049ADBA dispatches this spawn before 0049AE9A executes
            # the record that flips AE and adds seven to the delay in AF.
            if (record != 4 or frame["ticks"] != 8 or frame["variants"] or
                    [s["child"] for s in frame["spawns"]] != [39]):
                raise UnsupportedTransition("unexpected weight volley")
            self.emit(frame["spawns"][0])
            super().run_record(record)
            return
        if self.child == 32 and any(spawn["child"] == 33 for spawn in frame["spawns"]):
            # The only spawn on Triggered is an immediate, unconditional
            # item marker. Use the same record clock but extend its tree.
            if (self.move["name"] != "Triggered" or frame["variants"] or self.move["tick"]
                    or frame["destroy"] or frame["hit"] or frame["clear_hit"]):
                raise UnsupportedTransition("unexpected weight trigger")
            self.selected = set()
            AirRecords.run_record(self, record)
        else:
            super().run_record(record)
        for spawn in frame["spawns"]:
            if spawn["child"] == 39:
                raise UnsupportedTransition("spike ball outside the weight volley")
            if spawn["child"] == 33:
                self.emit(spawn)

    def emit(self, spawn):
        owner = copy(self.parent)
        owner.x, owner.y = self.x, self.y
        if len(owner.bikes) >= 10:
            raise UnsupportedTransition("unexpected extra weight projectile")
        owner.bikes.append(WeightShot(owner, spawn, len(owner.bikes), self))

    def advance_bike(self, viewport):
        if self.child == 33 and self.move["name"] == "LeiLeiWeight_Retract":
            # 0049bc5c also publishes the vertical exit category, which
            # the retract record uses to release the owner's bit 30.
            viewport.actor(viewport.rider, self.parent.side, self.x, self.y, self.right,
                           self.fighter["camera_bounds"])
            viewport.edge(viewport.rider)
            self.set(0x0E, viewport.get(viewport.rider + 0x38, "f")[0])
        super().advance_bike(viewport)


class WeightPoint(PeacockPoint):
    def apply_frame(self, frame, *, variant=False):
        if self.tables.arguments[2] == "peacock" and frame["spawns"]:
            keep = []
            for spawn in frame["spawns"]:
                if spawn["child"] == 32:
                    if self.bikes:
                        raise UnsupportedTransition("multiple weight shadows")
                    self.bikes.append(WeightShot(self, spawn, 0))
                else:
                    keep.append(spawn)
            frame = dict(frame, spawns=keep)
        super().apply_frame(frame, variant=variant)


class WeightCollision(PeacockCollision):
    def participants(self, reference, right, x, gap):
        self.native.put(0xC5EFE4, "I", self.seed)
        other = copy(self.native)
        other.entity += 0x40000
        first = WeightPoint(self.native, self.sides[0], right, x, gap, self.meter[0])
        second = WeightPoint(other, self.sides[1], not right, first.enemy_x, gap, self.meter[1])
        for side, actor in enumerate((first, second)):
            actor.bikes = []
            actor.side = side
        self.hits = 0
        return first, second

    def extra_fields(self, first, second):
        row = super().extra_fields(first, second)
        point, _ = row["pair"]
        point["taunt"] = (second if self.side else first).slot(0x63)
        return row


class WeightReference(Reference):
    def __init__(self, exe, dump, data, modules):
        FiliaReference.__init__(self, exe, dump, data, modules)
        self.dump, self.data = dump, data
        self.native.cpu.mem_map(BIKE_BANK, 10 * 0x20000)
        self.collision = WeightCollision(self)
        self.roster = {}
        arena = _Arena(self.native.cpu)
        self.native = self.tables.native = self.collision.native = _FastEngine(self.native, arena)
        self.collision.cpu = arena


def compare(case, expected, actual, rollback):
    result = diagnostics(case, actual, rollback)
    if isinstance(expected, str):
        result["reason"] = expected
        return result
    if not expected or len(expected) != len(case.frames):
        raise ValueError("truncated weight reference")
    if (expected[-1][1] or not any(p["move"] == 178 for p, _ in expected)
            or not any(p["taunt"] == 1 for p, _ in expected) or expected[-1][0]["taunt"]
            or not any(e["child"] == 33 and e["move"] == 54 and e["resolved"]
                       for _, children in expected for e in children)
            or max(sum(e["child"] == 39 for e in children) for _, children in expected) != 8):
        result["reason"] = "incomplete original weight, eight-ball volley or removal"
        return result
    hits = expected[-1][0]["hits"]
    if hits < 2:
        result["reason"] = "no original secondary hit"
        return result
    differences, first, samples = Counter(), None, 0
    for tick, ((point, children), (host, all_children)) in enumerate(zip(expected, actual, strict=True)):
        effects = [e for e in all_children if e["child"] in (32, 33, 39)]
        samples += len(children)
        diff = {}
        if len(children) != len(effects):
            diff["children"] = [len(children), len(effects)]
        for index, (before, after) in enumerate([(point, host), *zip(children, effects)]):
            for key, value in before.items():
                if value != after[key] and bits(value) != bits(after[key]):
                    diff[(f"child{index-1}." if index else "") + key] = [value, after[key]]
        if diff:
            differences.update(diff.keys())
            if first is None:
                first = dict(tick=tick, differences=diff, original=point, host=host)
    if not result["host_target_observed"] or not rollback:
        differences["target or rollback"] += 1
    result.update(status="different" if differences else "matched", checked=len(expected),
                  original_hits=hits, child_samples=samples, first=first, differences=differences, reason=None)
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, default=ROOT/"build/parity-release")
    cli.add_argument("--exe", type=Path, default=ROOT.parent/"steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules", type=Path, default=ROOT/"output/native-compare-deps")
    cli.add_argument("--data", type=Path, default=ROOT/"runtime/data02")
    cli.add_argument("--out", type=Path)
    cli.add_argument("--fresh", action="store_true")
    cli.add_argument("--check-order", action="store_true")
    args = cli.parse_args()
    folder = args.out or args.build/"peacock-weight"
    folder.mkdir(exist_ok=True, parents=True)
    out = folder/"report.json"
    out.unlink(missing_ok=True)
    dump = args.build/("skullgirls-foit-dump"+EXT)
    binary = args.build/("peacock-moves-test"+EXT)
    cases = [case for case in probes() if case.label == "weight"]
    args.fast = True
    deps = importlib.import_module("compare-roster").dependencies(args, dump)
    for path in (Path(__file__), ROOT/"scripts/peacock_projectiles.py", ROOT/"scripts/parasoul_projectiles.py"):
        deps[path.name] = digest(path)
    key = hashlib.sha256(json.dumps(deps, sort_keys=True).encode()).hexdigest()
    bank = folder/".reference"/key
    bank.mkdir(exist_ok=True, parents=True)
    oracle, refs, reused = None, {}, 0
    for case in cases:
        path = bank/(hashlib.sha256(case.line().encode()).hexdigest()+".json")
        if path.exists() and not args.fresh:
            expected = json.loads(path.read_text(encoding="utf-8"))
            reused += 1
        else:
            if oracle is None:
                oracle = WeightReference(args.exe, dump, args.data, args.modules)
            try:
                expected = list(oracle.trial(case))
            except UnsupportedTransition as err:
                expected = str(err)
            temp = path.with_suffix(".tmp")
            temp.write_text(json.dumps(expected, allow_nan=False), encoding="utf-8")
            temp.replace(path)
        refs[case.name] = expected
    simulator = digest(binary)
    actual, rollback = simulate(binary, args.data, cases)
    if args.check_order and simulate(binary, args.data, list(reversed(cases))) != (actual, rollback):
        raise ValueError("order-dependent weight simulation")
    if digest(binary) != simulator:
        raise ValueError("simulation binary changed during replay")
    results = [compare(c, refs[c.name], actual[c.name], rollback.get(c.name, 0)) for c in cases]
    counts = Counter(r["status"] for r in results)
    report = dict(cases=len(cases), counts=counts, checked=sum(r["checked"] for r in results),
                  child_samples=sum(r.get("child_samples", 0) for r in results), reference_hashes=deps,
                  reference_key=key, simulator_sha256=simulator, reused=reused, order_checked=args.check_order,
                  rollback_ticks=sum(rollback.values()), results=results)
    out.write_text(json.dumps(report, allow_nan=False, indent=2)+"\n", encoding="utf-8")
    print(dict(counts), report["checked"], "ticks", out)
    for r in results:
        if r.get("first"):
            print(r["id"], r["first"]["tick"], r["first"]["differences"])
        if r.get("reason"):
            print(r["id"], r["reason"])
    return 1 if counts["different"] else 2 if counts["unsupported"] else 0


if __name__ == "__main__":
    sys.exit(main())
