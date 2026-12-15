"""Verify both directions of each Filia reserve super and its entry trajectory."""

import argparse
import json
from pathlib import Path
import struct
import subprocess
import sys

from filia_inventory import generate_scenarios
from filia_reference import FiliaReference, _Trial
from original_sequels import original_leap

ROOT = Path(__file__).resolve().parents[1]
EXT = ".exe" if sys.platform == "win32" else ""


def select(oracle, case, masks):
    native, moves = oracle.native, oracle.fighter["moves"]
    actor = _Trial(native, oracle.tables, oracle.fighter, case["facing_right"], 1800., 780.)
    # A reserve reads team slots through opponent -> active point.
    enemy, point = actor.actor + 0x2000, actor.actor + 0x6000
    native.cpu.mem_write(point, bytes(0x600))
    native.put(enemy + 0x2D8, "I", point)
    for i, value in ((0x42, 400), (0x48, 1), (0x86, 1)):
        native.put(point + i * 4, "f", value)
    actor.set(0x1A, 1)
    actor.set(0x1B, 0)
    actor.set(0x87, 0)
    for tick, mask in enumerate(masks):
        actor.sample(mask)
        for link in moves[case["source"]]["transitions"]:
            label = moves[link["target"]]["name"]
            if label.startswith("DHC") and label[3:].isdigit() and actor.matches(link["condition"]):
                return tick, link["target"], actor, point
    raise ValueError(f"No original handoff for {case['id']}")


def check(oracle, case, masks, line):
    name, origin, meter, branch, low, high, *samples, startup, remaining = line.split()
    if name != case["id"] or len(samples) != 84:
        raise ValueError(f"Invalid leap trace for {name}")
    native, moves = oracle.native, oracle.fighter["moves"]
    tick, command, actor, point = select(oracle, case, masks)
    definition = next(m for m in moves if m["name"] == moves[command]["name"] + "_ToSuper")
    target = definition["successor"]
    # DHC has an active super flash on entry. Run the startup record
    # charging the shared meter to include the reduced Tricobezoar cost.
    actor.set(0x47, 1)
    actor.set(0x86, 2)
    cost = next(f for f in moves[target]["frames"] if
                any(e[-1] == [0x19, 0x42] for e in f["script"]))
    actor.dispatch(cost["script"])
    after, = struct.unpack("<f", native.cpu.mem_read(point + 4 * 0x42, 4))
    if after >= 400:
        raise ValueError(f"Original meter debit missing for {name}")
    correct = (tick == len(masks) - 1 and command == case["primary_target"]
               and target == int(branch) == int(startup) and float(meter) == 400 and float(remaining) == after)

    prep, loop = [next(m for m in moves if m["name"] == label)
                  for label in ("DHC_Leap_Prep", "DHC_Leap_Loop")]
    scratch = 0x5000000
    native.cpu.mem_write(scratch, bytes(0x8000))
    frames = original_leap(native.cpu, scratch, native.stack, native.stop, prep, loop,
                           oracle.fighter["initial"][0x36], float(origin), float(low), float(high),
                           case["facing_right"])
    errors = []
    for i, expected in enumerate(frames):
        actual = list(map(float, samples[4*i:4*i + 4]))
        if struct.pack("<4f", *expected) != struct.pack("<4f", *actual):
            errors.append(dict(frame=i, original=expected, recomp=actual))
    return dict(id=name, command_tick=tick, command=command, expected_move=target,
                actual_move=int(startup), native_meter=after, recomp_meter=float(remaining),
                leap_ticks=len(samples) // 4, differences=errors,
                matched=correct and not errors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--build", type=Path, default=ROOT / "build/filia-parity")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    oracle = FiliaReference(args.exe, args.build / ("skullgirls-foit-dump" + EXT), args.data, args.modules)
    oracle.native.set_floor(64)
    oracle.native.cpu.mem_map(0x5000000, 0x8000)
    cases = [c for c in generate_scenarios(oracle.fighter, True) if c["id"].startswith("dhc-")]
    if len(cases) != 6:
        raise ValueError("Expected three reserve supers in both directions")
    streams, commands = [], []
    for c in cases:
        end = max(i for i, (mask, _) in enumerate(c["frames"]) if mask)
        commands.append([a for a, _ in c["frames"][:end+1]])
        streams.append(" ".join(map(str, [c["id"], int(c["facing_right"]), end+1, *commands[-1]])))
    lines = subprocess.check_output([args.build / ("filia-trace" + EXT), args.data, "--sequels"],
                                    input="\n".join(streams) + "\n", text=True, timeout=120).splitlines()
    results = [check(oracle, *row) for row in zip(cases, commands, lines, strict=True)]
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    failed = [r for r in results if not r["matched"]]
    print(f"{len(results)} reserve super cases, {sum(r['leap_ticks'] for r in results)} leap ticks, "
          f"{len(failed)} different")
    for entry in failed:
        print(entry["id"], entry["actual_move"], entry["recomp_meter"], entry["differences"][:1])
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
