"""Check Umbrella's passive Hunger manager against its original x86 scripts."""

import argparse
from copy import copy
import importlib
import json
from pathlib import Path
import struct
import subprocess
import sys
import zlib

from original_floor import AirRecords
from roster_reference import RosterReference, _RosterPoint

compare = importlib.import_module("compare-roster")
ROOT, EXT = compare.ROOT, compare.EXT
FIELDS = ("owner_move", "facing", "gauge", "tier", "teeth", "rate",
          "manager_move", "record", "ticks_left", "timer80", "timer81")


class Manager(AirRecords):
    def __init__(self, oracle, side, right, gauge, teeth):
        root = oracle.table("umbrella")
        native = oracle.native
        native.set_floor(64)
        x = 1500 if right else 2250
        p = self.owner = _RosterPoint(native, root, right, x, 780, 500)
        other = copy(native)
        other.entity += 0x40000
        q = self.opponent = _RosterPoint(other, root, not right, p.enemy_x, 780, 500)
        for actor, enemy, num in ((p, q, side), (q, p, 1-side)):
            native.put(actor.actor + 0x2D8, "I", enemy.actor)
            actor.set(0x19, num + 1)
            actor.set(0x40, 15500)
            actor.set(0x41, 15500)
            # Undo the post-setup tier seed. Exercise first-time selection.
            actor.set(0x68, root.fighter["initial"][0x68])
        p.set(0x6A, gauge)
        p.set(0x64, teeth)
        child = copy(native)
        child.entity += 0x20000
        super().__init__(child, root.fighter["children"][0], right, 0, x, 0, 0, 0)
        self.set(0x19, side + 1)
        child.put(self.actor + 0x2D4, "II", p.actor, q.actor)
        child.put(self.actor + 0x2E4, "I", p.actor)
        self.enter(0)
        if self.move["name"] != "Hunger_Manager_Loop" or self.move["transitions"]:
            raise ValueError("Unexpected Hunger manager entry")
        child.put(self.actor + 0x2EC, "I", self.definition)
        spawn, = (z for f in root.moves[20]["frames"] for v in [f, *f["variants"]]
                  for z in v["spawns"] if z["child"] == 0)
        self.dispatch(spawn["script"])

    def apply(self, script):
        # AirRecords normally filters assignments to other entities.
        # The manager must execute its writes directly on the owner.
        self.dispatch(script)

    def advance_tick(self):
        from unicorn.x86_const import UC_X86_REG_ESI, UC_X86_REG_XMM4
        for _ in range(5):
            record = self.clock()
            self.run_record(record)
            if not self.slot(0x3A):
                break
        else:
            raise RuntimeError("Nonterminating manager marker loop")
        cpu = self.native.cpu
        cpu.reg_write(UC_X86_REG_ESI, self.actor)
        cpu.reg_write(UC_X86_REG_XMM4, 0)
        self.native.run(0x49B931, 0x49BA07)
        p = self.owner
        left, = struct.unpack("<i", cpu.mem_read(self.actor + 0x3A8, 4))
        return [p.current, int(p.right), p.slot(0x6A), p.slot(0x68), p.slot(0x64), p.slot(0x65),
                self.current, record, left - 1, self.slot(0x80), self.slot(0x81)]


def trials():
    for side in (0, 1):
        for right in (0, 1):
            label = f"p{side+1}.{'r' if right else 'l'}"
            for teeth in range(4):
                middle = 777 - 111 * teeth
                for gauge in (0, 222, 223, middle - 1, middle, 999, 1000):
                    yield f"{label}.{teeth}.{gauge}", side, right, gauge, teeth, 16
            yield f"{label}.default", side, right, 444, 0, 180


def generate(oracle, rows):
    result = {}
    for key, side, right, gauge, teeth, count in rows:
        manager = Manager(oracle, side, right, gauge, teeth)
        result[key] = [manager.advance_tick() for _ in range(count)]
    return result


def run(argv, description, source, flag, rows, generator, check):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--build", type=Path, default=ROOT / "build/roster-fast")
    parser.add_argument("--dump", type=Path)
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--out", type=Path, default=ROOT / "build/roster-results" / Path(source).stem)
    parser.add_argument("--fresh", action="store_true")
    args = parser.parse_args(argv)
    args.fast = False
    args.out.mkdir(parents=True, exist_ok=True)
    binary = args.build / ("umbrella-moves-test" + EXT)
    dump = args.dump or args.build / ("skullgirls-foit-dump" + EXT)

    def dependencies():
        sources = compare.dependencies(args, dump)
        for path in {Path(__file__), Path(source)}:
            sources[path.name] = compare.filia.digest(path)
        return sources

    sources = dependencies()
    digest = compare.key([sources, rows])
    cache = args.out / (digest + ".z")
    reused = cache.is_file() and not args.fresh
    if reused:
        expected = json.loads(zlib.decompress(cache.read_bytes()))
    else:
        oracle = RosterReference(args.exe, dump, args.data, args.modules)
        expected = generator(oracle, rows)
        compare.save(cache, zlib.compress(compare.encode(expected)))
    simulator = compare.filia.digest(binary)
    inputs = "".join(" ".join(map(str, item)) + "\n" for item in rows)
    compare.save(args.out / "inputs.txt", inputs.encode())
    raw = subprocess.check_output([binary, args.data, flag], input=inputs.encode(), timeout=180)
    compare.save(args.out / "host.txt", raw)
    if simulator != compare.filia.digest(binary) or dependencies() != sources:
        raise RuntimeError("Dependencies changed during replay")
    stream = iter(raw.decode("ascii").splitlines())
    results = []
    for item in rows:
        name, count = item[0], item[5]
        if len(expected[name]) != count:
            raise ValueError(f"Incomplete original trace for {name}")
        host = []
        for tick in range(count):
            label, index, *values = next(stream).split()
            if label != name or int(index) != tick:
                raise ValueError(f"Invalid frame at {name} tick {tick}")
            host.append(list(map(float, values)))
        result = check(item, expected[name], host)
        results.append(dict(id=name, frames=count, **result))
    if next(stream, None) is not None:
        raise ValueError("Extra host frames")
    matched = sum(not r["first"] for r in results)
    report = dict(cases=len(results), matched=matched, failed=len(results)-matched,
                  frames=sum(r["frames"] for r in results), cached=reused,
                  simulator_sha256=simulator, reference_key=digest, reference_hashes=sources,
                  results=results)
    compare.save(args.out / "report.json", (json.dumps(report, indent=2, allow_nan=False)+"\n").encode())
    print(f"{matched}/{len(results)} matched, {report['frames']} ticks compared, cached={reused}")
    for r in [r for r in results if r["first"]][:4]:
        print(r["id"], r["first"])
    return int(matched != len(results))


def check(item, expected, host):
    first = None
    tiers = []
    for tick, (row, actual) in enumerate(zip(expected, host, strict=True)):
        if not tiers or tiers[-1][1] != row[3]:
            tiers.append([tick, int(row[3])])
        diff = {k: [e, a] for k, e, a in zip(FIELDS, row, actual, strict=True) if not compare.filia.equal(e, a)}
        if diff and first is None:
            first = dict(tick=tick, differences=diff)
    _, _, _, gauge, teeth, _ = item
    if tiers[0][1] not in (1, 2, 3, 4):
        raise ValueError("Manager did not publish a tier")
    if gauge in (222, 776 - teeth * 111, 999) and len(tiers) < 2:
        raise ValueError(f"Missing intended tier transition for {item[0]}")
    return dict(first=first, tiers=tiers)


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:], __doc__, __file__, "--hunger-trace", list(trials()), generate, check))
