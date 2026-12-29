"""Peacock attack-child coverage, original projectile replay and rollback checks."""

import argparse
from collections import Counter
from copy import copy
from dataclasses import dataclass
import itertools
import hashlib
import sys
import importlib
import json
from pathlib import Path
import struct
import subprocess

from filia_reference import FiliaReference, UnsupportedTransition
from original_floor import AirRecords, bits
from parasoul_projectiles import (ROOT, EXT, POINT, EFFECT, BIKE_BANK, Bike, BikeMotion,
                                  BrigadeCollision, BrigadePoint, BrigadeReference, digest)
from roster_reference import _RosterPoint
from roster_fast import _Arena, _FastEngine

POINT_FIELDS = [*POINT, "bomb", "shadow", "george", "kart", "plane", "taunt"]
CHILD_FIELDS = [*EFFECT, "pose", "right", "spawner", "stop"]
NATIVE = (8, 9, 17, 22, 26, 28, 29, 30, 32, 33)


@dataclass
class Probe:
    label: str
    side: int
    right: int
    foe: str
    gap: int
    target: int
    child: int
    frames: list
    contacts: int = 1
    seed: int = 0

    @property
    def name(self):
        return f"{self.label}-{self.foe}-p{self.side+1}-{'r' if self.right else 'l'}-{self.gap}-seed{self.seed}"

    @property
    def x(self):
        return 1875-self.gap//2 if self.right else 1875+self.gap//2

    def line(self):
        values = [self.name, self.foe, self.side, self.right, self.x, self.gap, len(self.frames), self.seed]
        return " ".join(map(str, [*values, *(k for pair in self.frames for k in pair)]))+"\n"


def probes():
    for foe, side, right in itertools.product(("filia", "peacock"), range(2), range(2)):
        d = 2 if right else 1
        b = 3-d

        def add(name, move, child, keys, count, gap=510, contacts=1, seed=0):
            masks = [0]*6 + keys
            masks += [0]*(count-len(masks))
            frames = [(0, key) if side else (key, 0) for key in masks]
            return Probe(name, side, right, foe, gap, move, child, frames, contacts, seed)

        for gap in (510, 1000):
            for label, move, child, button in (("bang",167,22,64), ("george",190,28,128),
                    ("kart",194,29,256), ("plane",198,30,512)):
                yield add(label, move, child, [4,4|d,d|button], 240, gap)
            yield add("cannon",125,9,[64],160,gap)
        for seed in (0,12,19):
            yield add("bang-chain",167,22,[4,4|d,d|64]+[64 if t%6==0 else 0 for t in range(1,58)],
                      180,510,3,seed)
        yield add("air-mk",140,8,[8]*12+[256],180,210,1)
        yield add("air-hk",142,17,[8]*12+[512],200,260,2 if foe == "filia" else 1)
        yield add("teleport",186,26,[4,4|b,b|512]+[16]*10,160,490)
        for duration in (1, 90, 180):
            for strength in range(3):
                button = 16 << strength
                yield add(f"item-{strength}-{duration}",178,33,[4,4|b,b|button]+[button]*(duration-1),
                          duration+210,510,int(strength == 1 or (strength == 0 and duration == 180)))
        yield add("weight",178,39,[128,512,32,0,32,8]+[0]*125+[4,4|b,b|32]+[32]*238,720,490)
        yield add("argus",201,49,[4,4|d,d|48],380,510,6)
        yield add("lenny",207,52,[4,4|d,d|384],600,380)
        yield add("goodfellas",208,57,[144]+[0]*10+([4,4|b,b|48,0,0]*14),620,118)


def simulate(binary, data, cases):
    lines = "".join(c.line() for c in cases)
    raw = subprocess.check_output([binary, data, "--projectiles"], input=lines, text=True, timeout=600)
    result = {c.name: [] for c in cases}
    rollback = {}
    for line in raw.splitlines():
        kind, name, t, *fields = line.split()
        trace = result[name]
        if kind == "P" and int(t) == len(trace):
            trace.append((dict(zip(POINT_FIELDS, map(float, fields), strict=True)), []))
        elif kind == "E" and int(t) == len(trace)-1:
            trace[-1][1].append(dict(zip(CHILD_FIELDS, map(float, fields), strict=True)))
        elif kind == "R" and name not in rollback and int(t)+int(fields[0]) == len(trace):
            rollback[name] = int(fields[0])
        else:
            raise ValueError(f"Invalid row {line}")
    if any(len(result[c.name]) != len(c.frames) for c in cases):
        raise ValueError("Incomplete Peacock replay")
    return result, rollback


class ShotMotion(BikeMotion):
    def step(self, *args):
        return self.engine.step(*args)


class Shot(Bike):
    def __init__(self, owner, spawn, ordinal):
        super().__init__(owner,spawn,ordinal)
        self.native = ShotMotion(self.native.engine)
        self.history = owner.history
        self.pause = 0
        self.set(5, int(self.y <= 0))
        self.set(0x1B, 0)

    def apply(self, script):
        # 0048be70 draws from the scene stream, including the shot that
        # chooses the bounce velocity and gravity after a successful hit.
        self.dispatch(script)

    def observe(self):
        result = super().observe()
        if self.child in (22, 33):
            result.update(pose=self.pose,gravity=self.slot(0x36))
        if self.child == 33:
            result["right"] = int(self.slot(0x38) > 0)
        if self.child in (17, 26, 33):
            result["stop"] = self.pause
        return result

    def enter(self, index):
        super().enter(index)
        for slot in (0xA4, 0xA5):
            self.set(slot, self.fighter["initial"][slot])

    def matches(self, condition, **options):
        # Evaluate the hit variant before its own script clears the
        # latch it just tested. Rechecking afterwards loses the hit.
        selected = super().matches(condition, **options)
        if selected:
            self.selected.add(id(condition))
        return selected

    def clock(self):
        # Which_Size and Choose_* branch at clip expiry, even in an
        # immediate sequence. Use the original condition evaluator before
        # handing the selected clip back to the native record clock.
        if self.child == 33:
            record, left = struct.unpack("<ii", self.native.cpu.mem_read(self.actor+0x3A4, 8))
            if left <= 1 and record+1 == len(self.move["frames"]):
                nxt = self.move["successor"]
                for link in self.move["transitions"]:
                    if self.matches(link["condition"]):
                        nxt = link["target"]
                        break
                self.enter(nxt)
        return super().clock()

    def run_record(self, record):
        self.selected = set()
        AirRecords.run_record(self,record)
        frame = self.move["frames"][record]
        if frame["sprites"][1] == 1:
            self.pose = 1
        parts = [frame,*frame["variants"]]
        tick = self.move.get("tick")
        if tick:
            if id(tick["condition"]) in self.selected:
                parts.append(tick["frame"])
            parts.extend(tick["frame"]["variants"])
        for part in parts:
            if "condition" in part and id(part["condition"]) not in self.selected:
                continue
            if part["clear_hit"]:
                self.hit = None
            if part["hit"]:
                # A new j.HK attack marker can hit again after hitstop.
                if self.hit is not part["hit"] or (tick and part is tick["frame"]):
                    self.connected = False
                self.hit = part["hit"]
            if part["destroy"]:
                self.alive = False
            for spawn in part["spawns"]:
                if self.child != 32 or spawn["child"] != 33:
                    continue
                # Triggered temporarily publishes the charge via the
                # point's B0. Spawn immediately before the next marker
                # restores that value. The shadow supplies the position.
                owner = copy(self.parent)
                owner.x, owner.y = self.x, self.y
                if len(owner.bikes) >= 6:
                    raise UnsupportedTransition("too many nested projectiles")
                obj = Shot(owner, spawn, len(owner.bikes))
                self.native.put(obj.actor + 0x2E4, "I", self.actor)
                owner.bikes.append(obj)

    def advance_bike(self, viewport):
        # 00499980 reads the live slot, including writes from a tick override
        # (Avery copies its owner's pause). A separate contact-only counter
        # silently ignored those authored requests in the old fixture.
        self.pause = max(0, int(self.slot(0x34)))
        if self.pause:
            from unicorn.x86_const import (UC_X86_REG_ECX, UC_X86_REG_ESI,
                UC_X86_REG_EDI, UC_X86_REG_EBP, UC_X86_REG_ESP,
                UC_X86_REG_XMM1, UC_X86_REG_XMM2)
            native = self.native
            native.cpu.reg_write(UC_X86_REG_ESI, self.actor)
            native.cpu.reg_write(UC_X86_REG_EDI, self.actor)
            native.cpu.reg_write(UC_X86_REG_ECX, 1)
            native.cpu.reg_write(UC_X86_REG_EBP, native.stack)
            native.cpu.reg_write(UC_X86_REG_ESP, native.stack - 0x800)
            native.cpu.reg_write(UC_X86_REG_XMM1, 0)
            native.cpu.reg_write(UC_X86_REG_XMM2, bits(1.0))
            native.run(0x499a61, 0x499ab2)
            self.pause = max(0, int(self.slot(0x34)))
            return
        self.selected = set()
        low, high = viewport.get(viewport.base + 0x244, "2f")
        self.set(0x11, high)
        self.set(0x12, low)
        viewport.actor(viewport.rider, self.parent.side, self.x, self.y, self.right,
                       self.fighter["camera_bounds"])
        self.set(0x0D, viewport.edge(viewport.rider))
        for link in self.move["transitions"]:
            if self.matches(link["condition"]):
                self.enter(link["target"])
                self.set(3,0)
                break
        super().advance_bike(viewport)


class PeacockPoint(BrigadePoint):
    def apply_frame(self, frame, *, variant=False):
        if self.tables.arguments[2] == "peacock" and frame["spawns"]:
            remaining = []
            for spawn in frame["spawns"]:
                if spawn["child"] not in NATIVE:
                    remaining.append(spawn)
                    continue
                if len(self.bikes)>=6:
                    raise UnsupportedTransition("too many Peacock projectiles")
                self.bikes.append(Shot(self,spawn,len(self.bikes)))
            frame = dict(frame, spawns=remaining)
        _RosterPoint.apply_frame(self, frame, variant=variant)


class PeacockCollision(BrigadeCollision):
    def native_contact(self, attacker, defender):
        outcome = super().native_contact(attacker, defender)
        if outcome is not None and isinstance(attacker, Shot):
            # The x86 hit routine has already written the attacker's
            # pause and armed its contact flags, including bit 1.
            attacker.pause = int(attacker.slot(0x34))
        return outcome

    def extra_fields(self, first, second):
        row = super().extra_fields(first, second)
        actor = second if self.side else first
        # Read owner bits through the x86 operand resolver. Restore the
        # scratch slot immediately so the observation cannot affect play.
        scratch = [actor.slot(0x63+i) for i in range(4)]
        actor.dispatch([[1, False, [32, bits(index)], [0, 0], [1, 0x63+i]]
                        for i, index in enumerate((25,26,27,23))])
        point, _ = row["pair"]
        for i, key in enumerate(("george", "kart", "plane", "shadow")):
            point[key] = actor.slot(0x63+i)
            actor.set(0x63+i, scratch[i])
        return row

    def participants(self, reference, right, x, gap):
        self.native.put(0xC5EFE4, "I", self.seed)
        other = copy(self.native)
        other.entity += 0x40000
        first = PeacockPoint(self.native, self.sides[0], right, x, gap, self.meter[0])
        second = PeacockPoint(other, self.sides[1], not right, first.enemy_x, gap, self.meter[1])
        for side, actor in enumerate((first, second)):
            actor.bikes = []
            actor.side = side
        self.hits = 0
        return first, second


class Reference(BrigadeReference):
    def __init__(self, exe, dump, data, modules):
        FiliaReference.__init__(self, exe, dump, data, modules)
        self.dump, self.data = dump, data
        self.native.cpu.mem_map(BIKE_BANK, 0xC0000)
        self.collision = PeacockCollision(self)
        self.roster = {}
        arena = _Arena(self.native.cpu)
        self.native = self.tables.native = self.collision.native = _FastEngine(self.native, arena)
        self.collision.cpu = arena

    def trial(self, case):
        self.collision.side = case.side
        self.collision.seed = case.seed
        trial = dict(character="peacock", opponent=case.foe, player=case.side+1,
                     facing_right=bool(case.right) != bool(case.side), gap=case.gap,
                     x=case.x if not case.side else 3750-case.x, meter=(300,300), frames=case.frames)
        for row in self.run_case(trial):
            yield row["pair"]


def attack_children(table):
    children = {}
    for i, child in enumerate(table["children"]):
        descriptors = set()
        for move in child["moves"]:
            frames = list(move["frames"])
            if move["tick"]:
                frames.append(move["tick"]["frame"])
            for frame in frames:
                for part in [frame, *frame["variants"]]:
                    if part["hit"]:
                        descriptors.add((move["index"], move["name"], part["hit"]["damage"]))
        if descriptors:
            children[i] = sorted(descriptors)
    return children


def diagnostics(case, trace, rollback):
    spawns = {}
    contacts = set()
    for tick, (_, effects) in enumerate(trace):
        for e in effects:
            child, entity = int(e["child"]), int(e["entity"])
            if entity not in spawns:
                spawns[entity] = dict(child=child, first=tick, x=e["x"], y=e["y"])
            event = spawns[entity]
            event["last"] = tick
            if e["resolved"]:
                contacts.add(child)
                event.setdefault("contact",tick)
    children = Counter(r["child"] for r in spawns.values())
    hits = trace[-1][0]["hits"]
    observed = (children[case.child] > 0 and any(p["move"] == case.target for p, _ in trace)
                and hits >= case.contacts and (case.contacts == 0 or case.child in contacts))
    if case.label == "argus":
        observed &= children[48] == 7 and children[51] == 30
    if case.label == "weight":
        observed &= children[39] == 8 and any(p["taunt"] == 1 for p, _ in trace)
    if case.label == "bang-chain":
        observed &= children[22] == 3
    if case.child == 33:
        observed &= children[32] == children[33] == 1 and hits == case.contacts
        observed &= any(e["child"] == 33 and e["damage"] > 0
                        and spawns.get(int(e["spawner"]), {}).get("child") == 32
                        for _, effects in trace for e in effects)
    return dict(id=case.name, expected_move=case.target, expected_child=case.child,
                host_target_observed=bool(observed), host_hits=int(hits), host_children=children,
                host_objects=list(spawns.values()), rollback_ticks=rollback,
                checked=0, status="unsupported", reason="No independent full child replay")


def compare(case, expected, actual, result):
    if len(expected) != len(actual) or not expected:
        raise ValueError(f"Truncated reference in {case.name}")
    objects = sum(len(children) for _, children in expected)
    selected = [e for _, children in expected for e in children if e["child"] == case.child]
    if (not objects or expected[-1][1] or expected[-1][0]["hits"] != case.contacts
            or not any(p["move"] == case.target for p,_ in expected)
            or not any(e["damage"] > 0 for e in selected)
            or any(e["resolved"] for e in selected) != bool(case.contacts)):
        result["reason"] = "Original did not complete the requested armed projectile, contact count and removal"
        return
    differences = Counter()
    first = None
    for t, ((point, children), (host, entries)) in enumerate(zip(expected, actual, strict=True)):
        effects = [e for e in entries if e["child"] in NATIVE]
        diff = {}

        def fields(label, before, after):
            for k,v in before.items():
                if v != after[k] and bits(v) != bits(after[k]):
                    diff[label+k] = [v, after[k]]

        fields("",point,host)
        if len(children) != len(effects):
            diff["children"] = [len(children),len(effects)]
        for i,(child,effect) in enumerate(zip(children,effects)):
            fields(f"child{i}.", child, effect)
        if diff:
            differences.update(diff.keys())
            if first is None:
                first = dict(tick=t, differences=diff, original=point, host=host)
    if not result["host_target_observed"] or not result["rollback_ticks"]:
        differences["target or rollback"] += 1
    result.update(status="different" if differences else "matched", checked=len(expected),
                  child_samples=objects, first=first, differences=differences, reason=None)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, default=ROOT/"build/parity-release")
    cli.add_argument("--exe", type=Path, default=ROOT.parent/"steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules", type=Path, default=ROOT/"output/native-compare-deps")
    cli.add_argument("--data", type=Path, default=ROOT/"runtime/data02")
    cli.add_argument("--out", type=Path)
    cli.add_argument("--runner", type=Path)
    cli.add_argument("--fresh", action="store_true")
    cli.add_argument("--check-order", action="store_true")
    args = cli.parse_args()
    folder = args.out or args.build/"peacock-projectiles"
    folder.mkdir(exist_ok=True, parents=True)
    output = folder/"report.json"
    output.unlink(missing_ok=True)
    dump = args.build/("skullgirls-foit-dump"+EXT)
    binary = args.runner or args.build/("peacock-moves-test"+EXT)
    cases = list(probes())
    table = json.loads(subprocess.check_output([dump, args.data, "peacock"], timeout=120))
    inventory = attack_children(table)
    args.fast = True
    dependencies = importlib.import_module("compare-roster").dependencies(args,dump)
    for path in (Path(__file__), ROOT/"scripts/parasoul_projectiles.py"):
        dependencies[path.name] = digest(path)
    key = hashlib.sha256(json.dumps(dependencies,sort_keys=True).encode()).hexdigest()
    bank = folder/".reference"/key
    bank.mkdir(exist_ok=True, parents=True)
    refs = {}
    oracle = None
    reused = 0
    for case in cases:
        if case.child not in NATIVE:
            continue
        path = bank/(hashlib.sha256(case.line().encode()).hexdigest()+".json")
        if path.exists() and not args.fresh:
            expected = json.loads(path.read_text(encoding="utf-8"))
            reused += 1
        else:
            if oracle is None:
                oracle = Reference(args.exe,dump,args.data,args.modules)
            try:
                expected = list(oracle.trial(case))
            except UnsupportedTransition as e:
                expected = str(e)
            temp = path.with_suffix(".tmp")
            temp.write_text(json.dumps(expected,allow_nan=False,separators=(",",":")),encoding="utf-8")
            temp.replace(path)
        refs[case.name] = expected
    simulator = digest(binary)
    actual, rollback = simulate(binary,args.data,cases)
    if args.check_order and simulate(binary,args.data,list(reversed(cases))) != (actual,rollback):
        raise ValueError("Order-dependent Peacock simulation")
    if digest(binary) != simulator:
        raise ValueError("Simulation binary changed during replay")
    results = []
    for case in cases:
        r = diagnostics(case,actual[case.name],rollback.get(case.name,0))
        if case.name in refs:
            if isinstance(refs[case.name],str):
                r["reason"] = refs[case.name]
            else:
                compare(case,refs[case.name],actual[case.name],r)
        results.append(r)
    observed = {c for r in results for c in r["host_children"]}
    counts = Counter(r["status"] for r in results)
    report = dict(cases=len(results), counts=counts, checked=sum(r["checked"] for r in results),
                  attack_children=inventory, missing_children=sorted(set(inventory)-observed),
                  child_samples=sum(r.get("child_samples",0) for r in results), reference_hashes=dependencies,
                  reference_key=key, simulator_sha256=simulator, reused=reused, order_checked=args.check_order,
                  rollback_ticks=sum(rollback.values()), results=results)
    output.write_text(json.dumps(report,allow_nan=False,indent=2)+"\n",encoding="utf-8")
    print(f"{len(results)} cases {dict(counts)}, {report['checked']} ticks, {report['child_samples']} child samples")
    print("Missing attack children:",report["missing_children"])
    print("Missing host outcomes:",[r["id"] for r in results if not r["host_target_observed"]][:8])
    for item in [r for r in results if r.get("first")][:8]:
        first = item["first"]
        print(item["id"], first["tick"], first["differences"])
    print(output)
    return 1 if counts["different"] else 2 if counts["unsupported"] else 0


if __name__ == "__main__":
    sys.exit(main())
