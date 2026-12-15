"""Check the paired point and summon timelines of Peacock's three supers."""

import argparse
from collections import Counter
from copy import copy
import hashlib
import importlib
import json
from pathlib import Path
import sys

from peacock_projectiles import (ROOT, EXT, BIKE_BANK, FiliaReference, PeacockCollision,
                                 PeacockPoint, Reference, Shot, UnsupportedTransition,
                                 bits, diagnostics, digest, probes, simulate)
from original_camera import OriginalCamera
from roster_fast import _Arena, _FastEngine
import roster_anchors


CHILDREN = (19, 48, 49, 50, 51, 52, 53, 54, 55, 57)


class SuperShot(Shot):
    def __init__(self, owner, spawn, ordinal, spawner=None):
        if ordinal >= 72:
            raise UnsupportedTransition("too many super children")
        super().__init__(owner, dict(spawn, script=[]), ordinal)
        if spawner is not None:
            self.native.put(self.actor + 0x2E4, "I", spawner.actor)
            self.sign = int(spawner.slot(0x38))
            self.right = self.sign > 0
            self.set(0x38, self.sign)
        self.native.put(self.actor + 0xBC, "I", OriginalCamera.hash(self.fighter["entity_name"]))
        self.dispatch(spawn["script"])
        self.hit_owner = False
        from unicorn.x86_const import UC_X86_REG_EDI, UC_X86_REG_ESI
        self.native.cpu.reg_write(UC_X86_REG_EDI, spawner.actor if spawner else owner.actor)
        self.native.cpu.reg_write(UC_X86_REG_ESI, self.actor)
        self.native.run(0x49A5CE, 0x49A60D)

    def mask_change(self, before, after):
        # Stage mask publication follows all actor updates. A summon
        # already present on the first flash tick and one spawned on a
        # later tick need not receive the same mask.
        from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_ESI
        cpu = self.native.cpu
        cpu.reg_write(UC_X86_REG_ESI, self.actor)
        if before:
            cpu.reg_write(UC_X86_REG_EAX, before << 8)
            cpu.reg_write(UC_X86_REG_ECX, int(self.slot(0x8F)))
            self.native.run(0x58C8B4, 0x58C912)
        if after:
            cpu.reg_write(UC_X86_REG_ECX, after)
            self.native.run(0x58C91C, 0x58C980)

    def clock(self):
        # 0049a7f0 rescans links on immediate records before the next
        # clock step. Argus's hit marker arms bit 2 on that same pass.
        if self.previous and self.slot(0x3A):
            for link in self.move["transitions"]:
                if self.matches(link["condition"]):
                    self.enter(link["target"])
                    self.set(3, 0)
                    break
        return super().clock()

    def enter(self, index):
        super().enter(index)
        # Child 53 inspects its spawner's category while it owns the
        # temporary meter cap. Supply tags on the active native definition.
        tags = self.move["categories"]
        start = self.definition + 0xC00
        end = start + len(tags)*4
        self.native.put(self.definition+0x20, "3I", start, end, end)
        if tags:
            self.native.put(start, f"{len(tags)}I", *tags)

    def run_record(self, record):
        super().run_record(record)
        tick = self.move.get("tick")
        if tick and any(v["hit"] and id(v["condition"]) in self.selected
                        for v in tick["frame"]["variants"]):
            self.connected = False
        for spawn in self.move["frames"][record]["spawns"]:
            if spawn["child"] in (51, 53):
                owner = copy(self.parent)
                owner.x, owner.y = self.x, self.y
                owner.bikes.append(SuperShot(owner, spawn, len(owner.bikes), self))

    def advance_bike(self, viewport):
        if self.native.cpu.mem_read(self.actor+0x340, 1)[0] and not self.native.cpu.mem_read(self.actor+0x367, 1)[0] & 8:
            return
        # 0049a5ce initializes a new child with an immediate record.
        # A release during the preceding flash has no stage motion pass.
        if self.fresh and self.parent.masked and self.slot(0x3A) and not int(self.slot(0x8F)) & 8:
            self.fresh = False
            for _ in range(64):
                self.run_record(self.clock())
                if not self.slot(0x3A):
                    return
            raise UnsupportedTransition("nonterminating initial flash records")
        self.fresh = False
        if self.child in (54, 55):
            viewport.actor(viewport.rider, self.parent.side, self.x, self.y, self.right,
                           self.fighter["camera_bounds"])
            viewport.edge(viewport.rider)
            self.set(0x0E, viewport.get(viewport.rider + 0x38, "f")[0])
        super().advance_bike(viewport)


class SuperPoint(PeacockPoint):
    masked = False

    def apply_frame(self, frame, *, variant=False):
        if self.tables.arguments[2] == "peacock" and frame["spawns"]:
            remaining = []
            for spawn in frame["spawns"]:
                if spawn["child"] in CHILDREN:
                    self.bikes.append(SuperShot(self, spawn, len(self.bikes)))
                else:
                    remaining.append(spawn)
            frame = dict(frame, spawns=remaining)
        super().apply_frame(frame, variant=variant)

    def advance(self, keys):
        self.masked = self.native.cpu.mem_read(self.actor+0x33F, 1)[0]
        holding = self.holding
        result = super().advance(keys)
        if holding and keys is not None:
            self.tick_children()
        next_mask = self.native.cpu.mem_read(self.actor+0x33F, 1)[0]
        if next_mask != self.masked:
            for child in self.bikes:
                if child.alive:
                    child.mask_change(self.masked, next_mask)
        return result


class SuperCollision(PeacockCollision):
    def participants(self, reference, right, x, gap):
        self.native.put(0xC5EFE4, "I", self.seed)
        other = copy(self.native)
        other.entity += 0x40000
        first = SuperPoint(self.native, self.sides[0], right, x, gap, self.meter[0])
        second = SuperPoint(other, self.sides[1], not right, first.enemy_x, gap, self.meter[1])
        for side, actor in enumerate((first, second)):
            actor.bikes = []
            actor.side = side
        self.hits = 0
        return first, second

    def extra_fields(self, first, second):
        source = second if self.side else first
        for bomb in source.bikes:
            if bomb.child == 52 and bomb.alive and bomb.hit and not bomb.hit_owner:
                contact = self.native_contact(bomb, source)
                if contact is not None:
                    if contact:
                        raise UnsupportedTransition("unexpected block of Lenny")
                    bomb.hit_owner = True
        row = super().extra_fields(first, second)
        point, _ = row["pair"]
        scratch = source.slot(0x63)
        source.dispatch([[1, False, [32, bits(20)], [0, 0], [1, 0x63]]])
        point["bomb"] = source.slot(0x63)
        source.set(0x63, scratch)
        return row


class SuperReference(Reference):
    def __init__(self, exe, dump, data, modules):
        FiliaReference.__init__(self, exe, dump, data, modules)
        self.dump, self.data = dump, data
        self.native.cpu.mem_map(BIKE_BANK, 72 * 0x20000)
        self.collision = SuperCollision(self)
        self.roster = {}
        arena = _Arena(self.native.cpu)
        self.native = self.tables.native = self.collision.native = _FastEngine(self.native, arena)
        self.collision.cpu = arena
        roster_anchors.configure(self)
        # Same Lenny name initialization as compare-projectile-clashes.
        from unicorn.x86_const import UC_X86_REG_ESP
        self.native.cpu.reg_write(UC_X86_REG_ESP, self.native.stack)
        self.native.run(0x41DE70, 0x41DE84)

    def trial(self, case):
        self.collision.side = case.side
        self.collision.seed = case.seed
        trial = dict(character="peacock", opponent=case.foe, player=case.side+1,
                     facing_right=bool(case.right) != bool(case.side), gap=case.gap,
                     x=case.x if not case.side else 3750-case.x, meter=(300,300), frames=case.frames)
        for row in self.run_case(trial):
            point, effects = row["pair"]
            point["hits"] += row["p2_hits" if case.side else "hits"]
            yield point, effects


def trials():
    for c in probes():
        if c.label not in ("lenny", "argus", "goodfellas"):
            continue
        if c.label == "lenny":
            # The original bomb survives the 600-tick diagnostic stream.
            c.frames.extend([(0, 0)]*120)
        yield c


def compare(case, expected, actual, rollback):
    result = diagnostics(case, actual, rollback)
    if isinstance(expected, str):
        result["reason"] = expected
        return result
    if not expected or len(expected) != len(case.frames):
        raise ValueError("truncated original super")
    hits = expected[-1][0]["hits"]
    active = {e["child"] for _, effects in expected for e in effects if e["resolved"]}
    if (hits < case.contacts or expected[-1][1] or case.child not in active
            or not any(p["move"] == case.target for p, _ in expected)
            or (case.label == "argus" and 51 not in active)
            or (case.label == "lenny" and not any(p["move"] == 252 for p, _ in expected))):
        result["reason"] = "incomplete original super, contact or removal"
        return result
    first, differences, samples = None, Counter(), 0
    for tick, ((point, children), (host, entries)) in enumerate(zip(expected, actual, strict=True)):
        effects = [e for e in entries if e["child"] in CHILDREN]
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
    cli.add_argument("--group", choices=("argus", "lenny", "goodfellas"))
    cli.add_argument("--fresh", action="store_true")
    cli.add_argument("--check-order", action="store_true")
    args = cli.parse_args()
    folder = args.out or args.build/"peacock-supers"
    folder.mkdir(exist_ok=True, parents=True)
    out = folder/((args.group or "report")+".json")
    out.unlink(missing_ok=True)
    dump = args.build/("skullgirls-foit-dump"+EXT)
    binary = args.build/("peacock-moves-test"+EXT)
    cases = [c for c in trials() if not args.group or args.group == c.label]
    args.fast = True
    deps = importlib.import_module("compare-roster").dependencies(args, dump, "peacock")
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
                oracle = SuperReference(args.exe, dump, args.data, args.modules)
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
        raise ValueError("order-dependent super simulation")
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
