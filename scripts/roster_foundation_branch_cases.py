"""Legal controller probes for shared guard, stance and linked-move branches.

These streams supply inputs only. Resources, contact flags, child ownership and
move entry are produced by the original simulation, never seeded by this file.
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--out', type=Path, required=True)
    args = cli.parse_args()
    cases = defaultdict(list)

    def emit(name, target, keys, *, gap=1000, enemy=None, tail=180, note=''):
        frames = [[key, 0] for key in keys] + [[0, 0] for _ in range(tail)]
        for tick, key in (enemy or {}).items():
            if tick < len(frames):
                frames[tick][1] = key
        rows = cases[name]
        rows.append(dict(id=f'{name}.foundation-branch.{target}.{len(rows)}',
            character=name, opponent=name, player=1, facing_right=True,
            primary_target=target, expected_move=target, gap=gap, meter=[500, 500],
            intent='move', requires='', category='original-branch-prerequisites',
            input_basis=note, frames=frames))

    # s.HK's original homing link needs a confirmed hit on an airborne
    # opponent. Continue holding up through the contact and its hitstop.
    for gap in (95, 150):
        for tick in (32, 44, 56):
            prefix = [0]*4 + [512] + [8]*(tick-5)
            emit('robofortune', 116, prefix+[8]*25, gap=gap)
            for target, button in ((130,16),(132,128),(134,32),(136,256),(138,64),(140,512)):
                emit('robofortune', target, prefix+[button], gap=gap)

    # Observe preblock before contact, including threats that whiff.
    for gap in (180, 240):
        for attack in (64, 512):
            for target, guard in ((408,1),(413,5),(414,5)):
                emit('bigband', target, [guard]*55, gap=gap, enemy={8:attack})
            keys = [0]*4+[8]*4+[1]*48
            emit('bigband', 417, keys, gap=gap, enemy={8:attack})

    # Summon Sekhmet through the authored QCB punch route, then exercise
    # the air, dash-jump and crossing branches while the stance is live.
    for button in (16, 64):
        for delay in (30, 55, 80):
            prefix = [0]*4+[4,5,1|button]+[0]*delay
            emit('eliza', 228, prefix+[8]*4+[0]*8+[32], gap=1000)
            emit('eliza', 286, prefix+[2,0,2,10]*2+[0]*4, gap=1000)
            enemy = {i:9 for i in range(len(prefix),len(prefix)+35)}
            emit('eliza', 264, prefix+[4]*65, gap=95, enemy=enemy)

    # Doily Toss publishes its selected kind plus one in slot 64. The
    # original heavy counter requires that value to exceed three.
    for toss in (128,256,512):
        prefix = [0]*4+[4,5,1|toss]+[0]*100
        emit('blackdahlia', 163, prefix+[2,4,6|512], gap=1000)
    # Reload -> Bell Ring uses the child contact flag, not a seeded bit.
    for delay in (1,2,8,20,35):
        emit('blackdahlia', 241, [0]*4+[4,5,17]+[0]*delay+[4,5,49], gap=1000)
    for delay in (45,75,110):
        prefix=[0]*4+[4,6,50]+[0]*delay
        emit('blackdahlia',235,prefix+[4,6,50]+[0]*35+[16],gap=1000)

    # Head detachment is earned with Head Bowl. Headless commands and
    # Rekka follow-ups retain the live head's original owner relationship.
    for delay in (70,110):
        prefix=[0]*4+[4,5,17]+[0]*delay
        for target, command in ((159,[4,5,17]),(162,[4,5,17]),
                (188,[4,6,18]),(191,[1,5,4,6,130]),
                (192,[4,6,130]),(195,[4,5,129])):
            emit('msfortune',target,prefix+command,gap=1000)
    for delay in (15,25,35):
        for second in (12,22):
            emit('msfortune',158,[0]*4+[4,6,18]+[0]*delay+[16]+[0]*second+[4,5,17],gap=95)

    # Flight cancellation, refly and normals share the flight timer and
    # held-button rules. Give each command a fresh release edge.
    for delay in (12,24,36):
        prefix=[0]*4+[8]*4+[0]*5+[4,5,129]+[0]*delay
        emit('painwheel',207,prefix+[48]+[0]*18+[4,5,129],gap=1000)
        for button in (16,32,128):
            emit('painwheel',209,prefix+[button]+[0]*8+[48],gap=1000)
    for delay in (12,20,28):
        emit('painwheel',204,[0]*4+[4,6,130]+[0]*delay+[4,5,129],gap=95)

    for name, rows in cases.items():
        directory=args.out/name
        directory.mkdir(parents=True,exist_ok=True)
        (directory/'inputs.jsonl').write_text(''.join(json.dumps(row)+'\n' for row in rows))
        print(name,len(rows))


if __name__ == '__main__':
    main()
