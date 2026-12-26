"""Observe original owner/head record and flag phases around Cat Call release."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import struct

import msfortune_head_cycle as cycle


def probe(oracle, case):
    scene = oracle.collision
    create, extra = scene.participants, scene.extra_fields
    rows, events = [], []

    def participants(*args):
        pair = create(*args)
        owner = pair[case["player"]-1]
        manager = owner.spawn_objects

        def state(actor):
            cpu = actor.native.cpu
            address = actor.actor+0x2c4
            words = struct.unpack("<3I", cpu.mem_read(address, 12))
            return dict(move=actor.current, timer=actor.slot(0xa8), marker=actor.slot(0x3a),
                        flags=list(words), flag_address=address, x=actor.x, pose=actor.pose,
                        vx=actor.slot(0x9e), bit21=bool(words[0] & 1 << 21))

        def snapshot():
            head = next((child for child in manager.live if child.child == 0 and not child.dead), None)
            return dict(owner=state(owner), head=state(head) if head else None)

        def install(actor, label):
            for name in ("select", "apply_record", "dispatch"):
                ordinary = getattr(actor, name)

                def observe(*args, ordinary=ordinary, name=name, **kwargs):
                    watching = 200 <= len(rows) <= 240
                    before = snapshot() if watching else None
                    value = ordinary(*args, **kwargs)
                    if watching:
                        events.append(dict(tick=len(rows), actor=label, phase=name, before=before,
                                           after=snapshot(), record=args[0] if name == "apply_record" else None))
                    return value

                setattr(actor, name, observe)

        spawn = manager.spawn

        def birth(*args):
            head = spawn(*args)
            if head.child == 0:
                install(head, "head")
            return head

        manager.spawn = birth
        install(owner, "owner")
        return pair

    def observe(first, second):
        point = (first, second)[case["player"]-1]
        head, = [child for child in point.spawn_objects.live if child.child == 0 and not child.dead]
        rows.append(dict(tick=len(rows), active_slot=0, owner_move=point.current,
                         headless=point.slot(0x8b), signal=point.slot(0xb0), heads=1,
                         head_move=head.current, head_pose=head.pose, head_x=head.x, head_y=head.y,
                         head_right=int(head.right), head_scale=head.slot(0xa4), head_opacity=head.slot(0xa6),
                         meter=cycle.stage_meter(point.native, point.actor, observe=True),
                         life=first.slot(0x40), p2_life=second.slot(0x40)))
        return extra(first, second)

    scene.participants, scene.extra_fields = participants, observe
    try:
        frames = list(oracle.run_case(case))
    finally:
        scene.participants, scene.extra_fields = create, extra
    cycle.check(len(frames) == len(rows) == len(case["frames"]), "Incomplete original head phase")
    return dict(id=case["id"], events=events, rows=rows)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--build", type=Path, default=cycle.ROOT / "build/roster-w57")
    cli.add_argument("--data", type=Path, default=cycle.ROOT / "runtime/data02")
    cli.add_argument("--exe", type=Path, default=cycle.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules", type=Path, default=cycle.ROOT / "output/native-compare-deps")
    cli.add_argument("--references", type=Path, required=True)
    args = cli.parse_args(); args.fast = True
    cycle.roster_native.install()
    runner = cycle.runner
    dump = args.build / "skullgirls-foit-dump.exe"
    sources = runner.dependencies(args, dump, "msfortune")
    for path in (Path(__file__), Path(cycle.__file__)):
        sources[path.name] = runner.filia.digest(path)
    runner.init_oracle(args.exe, dump, args.data, args.modules, True)
    cases = [case for case in cycle.cases() if case["player"] == 1 and case["right"]
             and case["opponent"] == "filia" and case["recall_tick"] == 182]
    results = [probe(runner.oracle, case) for case in cases]
    references = {row["id"]: row for row in json.loads(args.references.read_bytes())["results"]}
    for result in results:
        reference = references[result["id"]]
        path = Path(reference["reference_file"])
        cycle.check(runner.filia.digest(path) == reference["reference_sha256"], "Changed original bank")
        cycle.check(cycle.difference(cycle.packed(path)["witness"], result["rows"]) is None,
                    "Phase instrumentation changed an original head-cycle field")
        result["reference_sha256"] = reference["reference_sha256"]
        result["reference_file"] = reference["reference_file"]
    runner.save(args.out, runner.encode(dict(reference_hashes=sources, inputs=cases, results=results)))
    for result in results:
        for event in result["events"]:
            if event["tick"] == 203:
                print(result["id"], json.dumps(event), flush=True)


if __name__ == "__main__":
    main()
