"""Diagnose the retained Wish Maker reference by isolating capture clock ordering.

The legacy mode substitutes the recorded earlier fixture in this process only.
It does not change source files, cached originals or the simulator.
"""
import argparse
import hashlib
import importlib
import json
from pathlib import Path
import struct
import subprocess
import types

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--legacy', action='store_true')
    cli.add_argument('--out', type=Path, required=True)
    args = cli.parse_args()
    import roster_native
    import roster_spawn_captures
    if args.legacy:
        legacy = subprocess.check_output(['git', 'show', 'HEAD:scripts/roster_spawn_captures.py'], cwd=ROOT)
        module = types.ModuleType('legacy_capture_clock')
        exec(compile(legacy, 'HEAD:scripts/roster_spawn_captures.py', 'exec'), module.__dict__)
        roster_spawn_captures.capture = module.capture
    else:
        legacy = None
    roster_native.install()
    runner = importlib.import_module('compare-roster')
    runner.init_oracle(ROOT.parent/'steamapps/common/Skullgirls/SkullGirls.exe',
        ROOT/'build/remake-completion/reaction-candidate-7/skullgirls-foit-dump.exe',
        ROOT/'runtime/data02', ROOT/'output/native-compare-deps', True)
    scene = runner.oracle.collision
    create = scene.participants
    actors, events = [], []
    tick = 0

    def participants(*args, **kwargs):
        pair = create(*args, **kwargs)
        actors[:] = pair
        return pair

    scene.participants = participants
    from unicorn import UC_HOOK_CODE
    from unicorn.x86_const import UC_X86_REG_ESI
    cpu = scene.native.cpu
    cpu = getattr(cpu, 'cpu', cpu)

    def observe(machine, address, size, data):
        actor = machine.reg_read(UC_X86_REG_ESI)
        side = next((i for i, point in enumerate(actors) if point.actor == actor), None)
        if side is None: return
        point = actors[side]
        events.append(dict(tick=tick, side=side, address=f'{address:08X}',
                           move=point.current, stop=point.slot(0x34), stun=point.slot(0x35),
                           owner=struct.unpack('<I', machine.mem_read(actor + 0x334, 4))[0]))

    for address in (0x498ed1, 0x498f2c):
        cpu.hook_add(UC_HOOK_CODE, observe, begin=address, end=address)
    inputs = ROOT/'build/roster-full64/umbrella/inputs.jsonl'
    case = next(json.loads(line) for line in inputs.read_text().splitlines()
                if json.loads(line)['id'] == 'umbrella.vs-umbrella.p1.wishmaker-late.release.r')
    frames = []
    for row in runner.oracle.run_case(case):
        frames.append(row)
        tick += 1
    old_report = json.loads((inputs.parent/'report.json').read_text())
    old = next(r for r in old_report['results'] if r['id'] == case['id'])
    cache = ROOT/'build/.roster-reference'/old['reference_bank']/(runner.key(case)+'.z')
    frozen, reason = runner.read_trace(cache)
    assert reason is None
    differences = [dict(tick=i, fields={k:[a[k], b[k]] for k in a if a[k] != b[k]})
                   for i, (a, b) in enumerate(zip(frozen, frames)) if a != b]
    report = dict(case=case['id'], mode='legacy' if args.legacy else 'current',
                  legacy_fixture_sha256=hashlib.sha256(legacy).hexdigest() if legacy else None,
                  current_fixture_sha256=sha(Path(roster_spawn_captures.__file__)),
                  frozen_reference_sha256=sha(cache), frames=frames, clock_events=events,
                  differences_from_frozen=differences)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(report['mode'], len(frames), 'frames;', len(differences), 'different from frozen', flush=True)


if __name__ == '__main__':
    main()
