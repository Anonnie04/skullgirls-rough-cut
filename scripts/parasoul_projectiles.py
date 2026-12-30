"""Replay seeded Napalm Tosses and Motor Brigade against the pinned offline executable."""

import argparse
from collections import Counter
from copy import copy
from dataclasses import dataclass, astuple
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys

from filia_reference import FiliaReference, UnsupportedTransition, _Projectile, _Viewport
from original_flights import Flight
from roster_reference import RosterReference, _RosterPoint, _RosterCollision
from original_floor import bits
from original_toss import Launcher, Tear, spawn_at

ROOT = Path(__file__).resolve().parents[1]
EXT = ".exe" if sys.platform == "win32" else ""
POINT = "move record pose x y vx vy target_x target_y target_right center boundary zoom bottom left right hits blocks stop reaction target_vx target_vy meter".split()
EFFECT = "child move record x y vx vy offset gravity timer exit entity damage resolved".split()


@dataclass(frozen=True)
class Probe:
    foe: str
    side: int
    right: int
    x: float
    gap: int
    move: int
    vx: float
    vy: float
    release: int
    ticks: int

    @property
    def name(self):
        return "-".join(map(str, astuple(self)))

    @property
    def target(self):
        return self.x + (self.gap if self.right else -self.gap)


def probes():
    for foe, side, right in itertools.product(("filia", "parasoul"), range(2), range(2)):
        for move in (186, 187, 188, 198, 199, 200):
            for release in (1, 23, 80):
                for x, vx, vy in ((1600, 0, 0), (1600.25, 12, 16 if move >= 198 else 0),
                                  (151.25, 0, 0)):
                    yield Probe(foe, side, right, x if right else 3750-x, 400, move, vx, vy, release, 90)
        for x, gap in ((1600, 400), (1200, 1260), (3100, 400), (150, 1100)):
            yield Probe(foe, side, right, x if right else 3750-x, gap, 224, 0, 0, 1, 210)


def simulate(binary, data, cases):
    lines = "".join(c.name+" "+" ".join(map(str, astuple(c)))+"\n" for c in cases)
    raw = subprocess.check_output([binary, data, "--projectiles"], input=lines, text=True, timeout=120)
    result = {c.name: [] for c in cases}
    for line in raw.splitlines():
        kind, name, t, *fields = line.split()
        trace = result[name]
        if kind == "P" and int(t) == len(trace):
            trace.append((dict(zip(POINT, map(float, fields), strict=True)), []))
        elif kind == "E" and int(t) == len(trace)-1:
            trace[-1][1].append(dict(zip(EFFECT, map(float, fields), strict=True)))
        else:
            raise ValueError(f"Invalid row {line}")
    for case in cases:
        if len(result[case.name]) != case.ticks:
            raise ValueError(f"Incomplete probe {case.name}")
    return result


class Camera(_Viewport):
    def __init__(self, reference, case):
        super().__init__(reference)
        self.put(0xC5EA4C, "I", self.base)
        sentinel = self.base + 0xE000
        self.put(0xC60314, "I", sentinel)
        self.put(sentinel, "IIIxB", sentinel, sentinel, sentinel, 1)
        self.case = case
        self.bounds = (reference.parasoul["camera_bounds"], getattr(reference, case.foe)["camera_bounds"])
        self.step(case.x, 0, case.target, 0, not case.right, True)
        # Neutral warmup followed by down and down-diagonal.
        for _ in range(8):
            self.step(case.x, 0, case.target, 0, not case.right)

    def step(self, x, y, target_x, target_y, target_right, snap=False):
        side = self.case.side
        self.actor(self.bodies[side], side, x, y, self.case.right, self.bounds[0])
        self.actor(self.bodies[1-side], 1-side, target_x, target_y, target_right, self.bounds[1])
        return dict(zip(("center", "boundary", "zoom", "bottom", "left", "right"), self.update(snap)[:6]))


class Motion:
    def __init__(self, native):
        self.engine = native

    def __getattr__(self, key):
        return getattr(self.engine, key)


class PointMotion(Motion):
    """Use the real camera bounds and pass scripted offsets as pending motion."""

    def __init__(self, native, table, x):
        super().__init__(native)
        self.bounds = table["camera_bounds"]
        self.x = x

    def step(self, x, *args):
        result = self.engine.step(self.x, *args, displacement=(x-self.x, 0), bounds=self.bounds)
        self.x = result[0]
        return result


def toss(ref, case):
    native, root, right = ref.native, ref.parasoul, case.right
    camera = Camera(ref, case)
    air = case.move >= 198
    button = case.move - (198 if air else 186) + 3
    parent = Launcher(PointMotion(native, root, case.x), root, right, button, case.x,
                      450.5 if air else 0, case.vx * (1 if right else -1), case.vy)
    parent.set(5, int(not air))
    parent.enter(case.move)
    launch = None
    frames = []
    owner_ticks = 43 if air else 37
    for t in range(case.ticks):
        point = dict(hits=0, blocks=0)
        # The child can outlast the initial action. Once recovery starts,
        # stand/fall/landing are outside the owner comparison.
        if t < owner_ticks:
            x, y, vy, _, contact = parent.advance(t)
            parent.set(5, contact)
            point.update(move=parent.current, record=parent.previous, pose=parent.pose,
                         x=x, y=y, vx=parent.slot(0x9E), vy=vy)
            if parent.released and launch is None:
                launch = t
        if t < owner_ticks or not air:
            point.update(camera.step(x, y, case.target, 0, not right))
        frames.append((point, []))
    if launch is None:
        raise ValueError(f"No original toss for {case.name}")

    x, y = spawn_at(native, right, *parent.released)
    tear = Tear(native, root["children"][33], right, button, x, y, 0, 0)
    tear.release = case.release
    tear.enter(0)
    tear.apply(parent.released[0]["script"])
    for t in range(launch, case.ticks):
        tear.tick = t
        if t > launch:
            if "boundary" not in frames[t-1][0]:
                raise ValueError(f"Original tear requires later camera samples at {t}")
            tear.set(0x0D, tear.outside(int(frames[t-1][0]["boundary"])))
            for link in tear.move["transitions"]:
                if link["target"] in (4, 2) and tear.matches(link["condition"]):
                    tear.enter(link["target"])
                    break
        x, y, vy, offset, contact = tear.advance(t-launch)
        tear.set(5, contact)
        if tear.current in (2, 5):
            settled, = tear.move["frames"][0]["spawns"]
            sx, sy = spawn_at(native, right, settled, x, y, tear.slot(0xA4), tear.slot(0xA5))
            frames[t][1].append(dict(child=settled["child"], move=0, record=2, x=sx, y=sy, vx=0, vy=0))
            return frames[:max(t+1, owner_ticks)]
        frames[t][1].append(dict(child=33, move=tear.current, record=tear.previous, x=x, y=y,
                                 vx=tear.slot(0x9E), vy=vy, offset=offset, gravity=tear.slot(0x36),
                                 timer=tear.slot(0xAF), exit=tear.slot(0x0D)))
    raise ValueError(f"Original tear never set for {case.name}")


class BikeMotion(Motion):
    def step(self, *args):
        return self.engine.step(*args, collide=False)

    def run(self, start, end):
        if start == 0x4984B0:
            # Use the point runner's complete function boundary for this
            # shared emulator. Unicorn caches the longer block.
            from unicorn.x86_const import UC_X86_REG_ESP
            self.put(self.stack, "I", self.stop)
            self.cpu.reg_write(UC_X86_REG_ESP, self.stack)
            end = self.stop
        self.engine.run(start, end)


class Bike(_Projectile):
    """One independent child 60 with its own clock, scripts and hit descriptor."""

    kind = 60

    def __init__(self, owner, spawn, ordinal):
        # _Projectile normally reserves one bank per point. Brigade has six
        # independent children alive concurrently, each on a private page.
        parent = copy(owner)
        parent.native = copy(owner.native)
        parent.native.entity = BIKE_BANK + 0x20000 * (ordinal - 1)
        super().__init__(parent, spawn)
        self.native = BikeMotion(self.native)
        self.opponent = self.actor + 0x2000
        self.alive = True

    def run_record(self, record):
        super().run_record(record)
        frame = self.move["frames"][record]
        for variant in frame["variants"]:
            if variant["hit"] and self.matches(variant["condition"]):
                self.hit = variant["hit"]
        tick = self.move.get("tick")
        if tick:
            for variant in tick["frame"]["variants"]:
                if variant["destroy"] and self.matches(variant["condition"]):
                    self.alive = False

    def advance_bike(self, viewport):
        viewport.actor(viewport.rider, self.parent.side, self.x, self.y, self.right,
                       self.fighter["camera_bounds"])
        self.set(0x0D, viewport.edge(viewport.rider))
        left, right = viewport.get(viewport.base + 0x23C, "ff")
        # Native contact writes world Y, while Flight.fly accepts height.
        self.set(0xA0, self.x)
        self.set(0xA1, self.y)
        self.x, self.y, *_ = Flight.fly(self, left, right, self.parent.enemy_x)

    def observe(self):
        return dict(child=self.child, move=self.current, record=self.previous, x=self.x, y=self.y,
                    vx=self.slot(0x9E), vy=self.slot(0x9F), exit=self.slot(0x0D),
                    damage=self.hit["damage"] if self.hit else 0, resolved=int(self.connected))


BIKE_BANK = 0x5500000


class BrigadePoint(_RosterPoint):
    def apply_frame(self, frame, *, variant=False):
        if self.current == 224 and self.tables.arguments[2] == "parasoul" and frame["spawns"]:
            for spawn in frame["spawns"]:
                if spawn["child"] != 60 or len(self.bikes) >= 6:
                    raise UnsupportedTransition("unexpected Brigade child")
                self.bikes.append(Bike(self, spawn, len(self.bikes)))
            frame = dict(frame, spawns=[])
        super().apply_frame(frame, variant=variant)

    def tick_children(self):
        super().tick_children()
        for bike in self.bikes:
            if bike.alive:
                bike.advance_bike(self.viewport)


class BrigadeCollision(_RosterCollision):
    def participants(self, reference, right, x, gap):
        other = copy(self.native)
        other.entity += 0x40000
        first = BrigadePoint(self.native, self.sides[0], right, x, gap, self.meter[0])
        second = BrigadePoint(other, self.sides[1], not right, first.enemy_x, gap, self.meter[1])
        for side, actor in enumerate((first, second)):
            actor.bikes = []
            actor.side = side
        self.hits = 0
        return first, second

    def extra_fields(self, first, second):
        source, target = (second, first) if self.side else (first, second)
        for bike in source.bikes:
            if not bike.alive or not bike.hit or bike.connected:
                continue
            blocked = self.native_contact(bike, target)
            if blocked is None:
                continue
            if blocked:
                raise UnsupportedTransition("unexpected guard or capture during Brigade")
            self.hits += 1
            bike.connected = True
            # 0058E29C exits the source scan after the first accepted hit
            # on this target. Later projectiles stay armed for the next tick.
            break
        owner = source.snapshot()
        point = dict(move=source.current, record=owner["record"]+1, pose=source.pose,
                     x=source.x, y=source.y, vx=source.slot(0x9E), vy=source.slot(0x9F),
                     hits=self.hits, blocks=0, target_x=target.x, target_y=target.y, meter=source.slot(0x42),
                     target_right=int(target.right), stop=target.slot(0x34))
        return dict(pair=(point, [b.observe() for b in source.bikes if b.alive]))


class BrigadeReference(RosterReference):
    def __init__(self, exe, dump, data, modules):
        FiliaReference.__init__(self, exe, dump, data, modules)
        self.dump, self.data = dump, data
        self.native.cpu.mem_map(BIKE_BANK, 0xC0000)
        self.collision = BrigadeCollision(self)
        self.roster = {}


def brigade(ref, case):
    side = case.side
    ref.collision.side = side
    d = 2 if case.right else 1
    mask = [0]*6 + [4, 4|d, 384|d] + [0]*(case.ticks-1)
    trial = dict(character="parasoul", opponent=case.foe, player=side+1,
                 facing_right=bool(case.right) != bool(side), gap=case.gap,
                 x=case.target if side else case.x, meter=(100, 100),
                 frames=[(0, key) if side else (key, 0) for key in mask])
    for row in ref.run_case(trial):
        if row["tick"] >= 8:
            yield row["pair"]


def reference(oracle, case):
    if case.move != 224:
        return toss(oracle, case)
    frames = list(brigade(oracle, case))
    camera = Camera(oracle, case)
    for point, _ in frames:
        point.update(camera.step(point["x"], point["y"], point["target_x"],
                                 point["target_y"], point["target_right"]))
    return frames


def compare(case, expected, actual):
    differences = Counter()
    first = None
    samples = 0
    settled = False
    brigade_case = case.move == 224
    if not expected or len(expected) > case.ticks or (brigade_case and len(expected) != case.ticks):
        raise ValueError(f"Incomplete or invalid reference for {case.name}")
    for t, ((point, children), (host, effects)) in enumerate(zip(expected, actual)):
        diff = {}

        def compare_values(tag, before, after):
            for key, value in before.items():
                if value != after[key] and bits(value) != bits(after[key]):
                    diff[tag+key] = [value, after[key]]

        compare_values("", point, host)
        if not settled:
            if len(children) != len(effects):
                diff["children"] = [len(children), len(effects)]
            for i, (child, effect) in enumerate(zip(children, effects)):
                compare_values(f"child{i}.", child, effect)
                samples += 1
            if children and children[0]["child"] == 34:
                settled = True
        if diff:
            differences.update(diff.keys())
            if first is None:
                first = dict(tick=t, differences=diff, native=point, host=host)
    # Require a launch and actual contact with all six children or the
    # selected kick and its transition to a set tear. Verify the same
    # target on the host through the per-frame comparisons above.
    clip = 224 if brigade_case else 201 if case.move >= 198 else 189
    if not any(p.get("move") == clip for p, _ in expected):
        raise ValueError(f"Original did not enter {clip} in {case.name}")
    if brigade_case:
        if expected[-1][0]["hits"] != 6 or expected[-1][1]:
            raise ValueError(f"Original did not complete six hits in {case.name}")
    elif not settled or not any(e and e[0]["child"] == 33 for _, e in expected):
        raise ValueError(f"Incomplete toss in {case.name}")
    return dict(id=case.name, family="brigade" if brigade_case else "toss",
                status="different" if differences else "matched", checked=len(expected),
                child_samples=samples, first=first, differences=differences)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, default=ROOT/"build/parity-release")
    cli.add_argument("--exe", type=Path, default=ROOT.parent/"steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules", type=Path, default=ROOT/"output/native-compare-deps")
    cli.add_argument("--data", type=Path, default=ROOT/"runtime/data02")
    cli.add_argument("--out", type=Path)
    cli.add_argument("--group", choices=("toss", "brigade"))
    cli.add_argument("--fresh", action="store_true")
    cli.add_argument("--check-order", action="store_true")
    args = cli.parse_args()
    folder = args.out or args.build/"parasoul-projectiles"
    folder.mkdir(exist_ok=True, parents=True)
    filename = folder/((args.group or "report")+".json")
    filename.unlink(missing_ok=True)
    dump = args.build/("skullgirls-foit-dump"+EXT)
    binary = args.build/("parasoul-moves-test"+EXT)
    simulator = digest(binary)
    cases = [c for c in probes() if not args.group or (c.move == 224) == (args.group == "brigade")]
    actual = simulate(binary, args.data, cases)
    if args.check_order and simulate(binary, args.data, list(reversed(cases))) != actual:
        raise ValueError("Order-dependent simulation")
    if digest(binary) != simulator:
        raise ValueError("Simulator changed during replay")
    sys.path.insert(0, str(args.modules))
    import pefile
    import unicorn
    dependencies = {p.name:digest(p) for p in (args.exe, dump, args.data/"characters-foits.gfs",
                    Path(__file__), ROOT/"scripts/filia_reference.py", ROOT/"scripts/roster_reference.py",
                    *sorted(ROOT.glob("scripts/original_*.py")))}
    dependencies.update(pefile=pefile.__version__, unicorn=unicorn.__version__)
    key = hashlib.sha256(json.dumps(dependencies,sort_keys=True).encode()).hexdigest()
    bank = folder/".reference"/key
    bank.mkdir(exist_ok=True, parents=True)
    oracles = {}
    results = []
    reused = 0
    for case in cases:
        path = bank/(case.name+".json")
        if path.exists() and not args.fresh:
            expected = json.loads(path.read_text(encoding="utf-8"))
            reused += 1
        else:
            oracle_type = BrigadeReference if case.move == 224 else FiliaReference
            if oracle_type not in oracles:
                oracle = oracle_type(args.exe,dump,args.data,args.modules)
                oracle.native.set_floor(64)
                oracle.filia = oracle.fighter
                oracle.parasoul = json.loads(subprocess.check_output([dump, args.data, "parasoul"], timeout=120))
                oracles[oracle_type] = oracle
            expected = reference(oracles[oracle_type], case)
            temp = path.with_suffix(".tmp")
            temp.write_text(json.dumps(expected,allow_nan=False,separators=(",",":")),encoding="utf-8")
            temp.replace(path)
        results.append(compare(case, expected, actual[case.name]))
    counts = Counter(r["status"] for r in results)
    report = dict(cases=len(results),counts=counts,checked=sum(r["checked"] for r in results),
                  child_samples=sum(r["child_samples"] for r in results),reference_hashes=dependencies,
                  reference_key=key,simulator_sha256=simulator,reused=reused,order_checked=args.check_order,
                  results=results)
    filename.write_text(json.dumps(report,allow_nan=False,indent=2)+"\n",encoding="utf-8")
    print(f"{counts['matched']}/{len(results)} cases, {report['checked']} ticks, {report['child_samples']} child samples, {reused} cached")
    for item in [r for r in results if r["first"]][:8]:
        first = item["first"]
        print(item["id"], first["tick"], first["differences"])
    print(filename)
    return int(counts["matched"] != len(results))


if __name__ == "__main__":
    sys.exit(main())
