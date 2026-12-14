"""Compare fighter motion and flat-floor collisions with the original Windows executable.

Read the installed FOIT movement profiles and run the x86 movement block
and floor routine with the same inputs as the reconstruction.
"""
import argparse
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import random
import struct
import subprocess
import sys

from original_floor import OriginalFloor, compare_floor, compare_jumps
from original_toss import compare_tosses
from original_ignition import compare_ignition
from original_rebound import compare_wall
from original_flights import compare_flights
from original_camera import compare_camera
from original_throw import compare_throw
from original_double import compare_legion, compare_moai
from original_attacker_motion import compare_feedback, compare_reads
from original_bigband import compare_level_five
from original_marie import compare_bunnies, compare_bunny_actions

EXPECTED_SHA256 = "c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509"


def bits(value):
    return struct.unpack("<I", struct.pack("<f", value))[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--runner", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--module-dir", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--floor-trace", type=Path)
    parser.add_argument("--toss-trace", type=Path)
    parser.add_argument("--flights-trace", type=Path)
    parser.add_argument("--camera-trace", type=Path)
    parser.add_argument("--fukua-throw-trace", type=Path)
    parser.add_argument("--legion-trace", type=Path)
    parser.add_argument("--moai-trace", type=Path)
    parser.add_argument("--attacker-motion-trace", type=Path)
    parser.add_argument("--level-five-trace", type=Path)
    parser.add_argument("--dust-bunny-trace", type=Path)
    parser.add_argument("--bunny-actions-trace", type=Path)
    parser.add_argument("--ignition-trace", type=Path)
    parser.add_argument("--rebound-trace", type=Path)
    parser.add_argument("--dump", type=Path)
    args = parser.parse_args()
    if args.module_dir:
        sys.path.insert(0, str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
    from unicorn.x86_const import (UC_X86_REG_ESI, UC_X86_REG_EBP,
        UC_X86_REG_ESP, UC_X86_REG_EIP, UC_X86_REG_XMM4, UC_X86_REG_MXCSR)

    data = args.exe.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        parser.error("Executable SHA-256 differs from the verified build")
    pe = pefile.PE(data=data)
    entity, stack = 0x2000000, 0x201f000
    base = pe.OPTIONAL_HEADER.ImageBase
    image = pe.get_memory_mapped_image()

    def machine():
        cpu = Uc(UC_ARCH_X86, UC_MODE_32)
        cpu.mem_map(base, (pe.OPTIONAL_HEADER.SizeOfImage + 4095) & ~4095)
        cpu.mem_write(base, image)
        cpu.mem_map(entity, 0x20000)
        cpu.reg_write(UC_X86_REG_MXCSR, 0x1F80)
        return cpu

    emulator = machine()
    runner = str(args.runner.resolve())
    profiles = subprocess.run([runner, str(args.data.resolve()), "--profiles"],
        text=True, capture_output=True, check=True, timeout=120).stdout.splitlines()
    rng = random.Random(0x49A7F0)
    cases = []
    roster = []
    for line in profiles:
        name, gravity, friction, jumps, dashes, lockout, timer, timer2 = line.split()
        roster.append({"name": name, "gravity_bits": int(gravity), "friction_bits": int(friction),
            "extra_jumps": int(jumps), "air_dashes": int(dashes), "lockout": int(lockout)})
        for g, f in ((int(gravity), int(friction)), (bits(0.875), bits(0.625)),
                     (bits(0), bits(0)), (bits(2.5), bits(-0.5))):
            for mode in range(5):
                for facing in (1, -1):
                    for vx in (-20, -1.5, -0.5, -0.0, 0, 0.5, 1.5, 20,
                               *[rng.uniform(-40, 40) for _ in range(4)]):
                        for vy in (-20, 0, 32):
                            case = [g, f, bits(mode), bits(facing), bits(vx), bits(vy),
                                    bits(1000), bits(1000)]
                            cases.append((name, case))
    if len(roster) != 18 or len({entry["name"] for entry in roster}) != 18:
        raise RuntimeError("Expected 18 distinct original character profiles")
    result = subprocess.run([runner, "--integrate"], text=True, capture_output=True,
        input="".join(" ".join(map(str, case)) + "\n" for _, case in cases),
        check=True, timeout=120)
    results = [list(map(int, line.split())) for line in result.stdout.splitlines()]
    if len(results) != len(cases):
        raise RuntimeError("Runner returned the wrong physics result count")
    mismatches = []
    for (name, case), actual in zip(cases, results):
        emulator.mem_write(entity, bytes(0x400))
        for offset, value in zip((0xd8, 0xdc, 0xec, 0xe0, 0x278, 0x27c, 0x328, 0x32c), case):
            emulator.mem_write(entity + offset, struct.pack("<I", value))
        emulator.reg_write(UC_X86_REG_ESI, entity)
        emulator.reg_write(UC_X86_REG_EBP, stack)
        emulator.reg_write(UC_X86_REG_ESP, stack - 0x400)
        emulator.reg_write(UC_X86_REG_XMM4, 0)
        emulator.reg_write(UC_X86_REG_MXCSR, 0x1f80)
        emulator.emu_start(0x49ba6c, 0x49bb7d, count=1000)
        if emulator.reg_read(UC_X86_REG_EIP) != 0x49bb7d:
            raise RuntimeError("Native physics block did not reach its expected end")
        native = [struct.unpack("<I", emulator.mem_read(entity + offset, 4))[0]
                  for offset in (0x328, 0x32c, 0x278, 0x27c)]
        if native != actual:
            mismatches.append({"character": name, "case": case, "native": native,
                "reconstruction": actual})
    floor = OriginalFloor(emulator, entity, stack)
    errors = len(mismatches)
    floor_cases, floor_errors = compare_floor(floor, runner, roster, mismatches)
    jumps, tosses, flights, camera, throws, legion, moai, feedback = {}, {}, {}, {}, {}, {}, {}, {}
    level_five, bunnies, actions, incoming, ignition, rebound = {}, {}, {}, {}, {}, {}
    if any((args.floor_trace, args.toss_trace, args.flights_trace, args.camera_trace,
            args.fukua_throw_trace, args.legion_trace, args.moai_trace, args.attacker_motion_trace,
            args.level_five_trace, args.dust_bunny_trace, args.bunny_actions_trace, args.ignition_trace, args.rebound_trace)):
        dump = args.dump or args.runner.with_name("skullgirls-foit-dump" + args.runner.suffix)

        # All groups read the same archive. Keep one decoded table per
        # fighter for this comparison process, without a persistent cache.
        @lru_cache(maxsize=18)
        def load(name):
            return json.loads(subprocess.check_output([str(dump.resolve()), str(args.data.resolve()), name],
                                                      timeout=60))

        if args.floor_trace:
            jumps = compare_jumps(floor, args.floor_trace, load, mismatches)
        if args.toss_trace:
            tosses = compare_tosses(floor, args.toss_trace, load, mismatches)
        if args.flights_trace:
            flights = compare_flights(floor, args.flights_trace, load, mismatches)
        if args.camera_trace:
            # The camera uses the entire first 64 KiB for its match
            # object and a separate stage. Keep the floor rectangle and
            # globals used for subsequent trajectories intact.
            camera_scene = OriginalFloor(machine(), entity, stack)
            camera = compare_camera(camera_scene, args.camera_trace, roster, load, mismatches)
        if args.fukua_throw_trace:
            throws = compare_throw(floor, args.fukua_throw_trace, roster, load, mismatches)
        if args.legion_trace:
            legion = compare_legion(floor, args.legion_trace, roster, load, mismatches)
        if args.moai_trace:
            moai = compare_moai(floor, args.moai_trace, load, mismatches)
        if args.level_five_trace:
            level_five = compare_level_five(floor, args.level_five_trace, load, mismatches)
        if args.rebound_trace:
            rebound = compare_wall(OriginalFloor(machine(), entity, stack), args.rebound_trace, load, mismatches)
        if args.ignition_trace:
            ignition = compare_ignition(OriginalFloor(machine(), entity, stack), args.ignition_trace, load, mismatches)
        if args.bunny_actions_trace:
            actions = compare_bunny_actions(OriginalFloor(machine(), entity, stack),
                                             args.bunny_actions_trace, load, mismatches)
        if args.dust_bunny_trace:
            # Dust Bunny builds a move category table for the prior state.
            bunnies = compare_bunnies(OriginalFloor(machine(), entity, stack), args.dust_bunny_trace, load, mismatches)
        if args.attacker_motion_trace:
            rows = [line.split() for line in args.attacker_motion_trace.read_text(encoding="utf-8-sig").splitlines()]
            names = {row["name"] for row in roster}
            feedback = compare_feedback(floor, [r for r in rows if r[0] != "V"], names, load, mismatches)
            incoming = compare_reads(floor, [r for r in rows if r[0] == "V"], names, load, mismatches)
    report = {"executable_sha256": digest, "profiles": roster, "cases": len(cases),
        "floor_cases": floor_cases, "floor_errors": floor_errors, "jumps": jumps, "tosses": tosses,
        "flights": flights, "camera": camera, "fukua_throw": throws,
        "legion": legion, "moai": moai, "attacker_motion": feedback,
        "level_five": level_five, "dust_bunny": bunnies, "bunny_actions": actions, "victim_motion": incoming,
        "ignition": ignition, "rebound": rebound,
        "mismatch_count": errors + floor_errors + sum(group.get("errors", 0) for group in
            (jumps, tosses, flights, camera, throws, legion, moai, feedback, level_five, bunnies, actions, incoming, ignition, rebound)),
        "mismatches": mismatches[:20],
        "scope": "Physics modes 0..4 and flat-floor contact. Jump traces start from the observed attack input. "
                 "Tear throws use the observed boundary center. Set tears use observed owner poses and contacts. "
                 "Shots use the observed emission, view "
                 "and target positions. The ordinary camera uses the observed fighter positions and "
                 "Egret carry poses. The throw uses the first active contact, observed attachment "
                 "and post-separation positions. Nightmare Legion uses the recorded contacts and "
                 "target positions. Moai uses recorded button presses, view edges and hit pauses. "
                 "Big Band uses the recorded entry state, contact counts and hit pauses. "
                 "Dust Bunny uses the observed idle choice, owner pose, target X and contacts. "
                 "Victim motion uses the observed local push boxes and scripted source inputs. "
                 "Gregor uses observed pre-step positions and camera limits. Horizontal motion is "
                 "checked after the turn. Fenrir link outcomes are local regressions. "
                 "Excludes cut-ins, camera overrides, slopes, "
                 "body contact and full-match parity."}
    print(json.dumps(report, indent=2))
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return int(bool(mismatches))


if __name__ == "__main__":
    raise SystemExit(main())
