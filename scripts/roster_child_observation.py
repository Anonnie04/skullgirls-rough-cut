"""Record original child clocks for a saved controller case (diagnostic only)."""
import argparse
import importlib
import json
import struct
from pathlib import Path
from roster_entry_reference import EntryReference
from roster_fast import FastRosterReference
import roster_native

ROOT = Path(__file__).resolve().parents[1]
SLOTS = (0x36, 0x37, 0x3b, 0x7a, 0x7c, 0x7d, 0x7e, 0x9e, 0x9f, 0xad, 0xae, 0xaf, 0xb0)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--inputs', type=Path, required=True)
    cli.add_argument('--case', required=True)
    cli.add_argument('--out', type=Path, required=True)
    cli.add_argument('--capture-release', action='store_true')
    cli.add_argument('--destination-helpers', action='store_true')
    args = cli.parse_args()
    case, = [json.loads(line) for line in args.inputs.read_bytes().splitlines()
             if json.loads(line)['id'] == args.case]
    roster_native.install()
    runner = importlib.import_module('compare-roster')
    oracle = FastRosterReference(ROOT.parent/'steamapps/common/Skullgirls/SkullGirls.exe',
        ROOT/'build/roster-c64-firstpass/skullgirls-foit-dump.exe', ROOT/'runtime/data02',
        module_dir=ROOT/'output/native-compare-deps')
    entry = EntryReference(oracle)
    runner.configure(oracle)
    runner.extensions.configure(oracle)
    runner.spawns.configure(oracle)
    for adapter in runner.SCENE_FIXES:
        adapter.configure(oracle)
    for name in ('roster_child_lifetime', 'roster_resource_children', 'roster_destination_capture_context'):
        importlib.import_module(name).configure(oracle)
    if args.capture_release:
        importlib.import_module('roster_capture_release').configure(oracle)
    if args.destination_helpers:
        importlib.import_module('roster_destination_helpers').configure(oracle)
    scene = oracle.collision
    create, replay = scene.participants, scene.replay
    actors, observations = [], []

    def participants(*args, **kwargs):
        pair = create(*args, **kwargs)
        actors[:] = pair
        return pair

    def measured(*args, **kwargs):
        for row in replay(*args, **kwargs):
            children = []
            for side, actor in enumerate(actors):
                manager = getattr(actor, 'spawn_objects', None)
                paired = getattr(actor, 'paired_children', None)
                live = list(manager.live if manager else ()) + list(paired.children if paired else ())
                for child in live:
                    children.append(dict(side=side, child=getattr(child, 'child', getattr(child, 'index', None)),
                        move=child.current, record=struct.unpack('<i', child.native.cpu.mem_read(child.actor+0x3a4,4))[0],
                        ticks=struct.unpack('<i', child.native.cpu.mem_read(child.actor+0x3a8,4))[0], x=child.x, y=child.y,
                        slots={str(i): child.slot(i) for i in SLOTS}))
            observations.append(dict(tick=row['tick'], children=children,
                flags=[int.from_bytes(actor.native.cpu.mem_read(actor.actor+0x2c4,12),'little')
                    for actor in actors],
                support=[dict(cached=actor.support, native=struct.unpack('<H',
                    actor.native.cpu.mem_read(actor.actor+0x346,2))[0]) for actor in actors],
                points=[[actor.slot(i) for i in range(177)] for actor in actors]))
            yield row

    scene.participants, scene.replay = participants, measured
    frames, reason, entries = entry.run(case)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(dict(case=case, reason=reason, entries=entries,
        frames=frames, observations=observations), allow_nan=False))
    print(len(frames), reason)


if __name__ == '__main__':
    main()
