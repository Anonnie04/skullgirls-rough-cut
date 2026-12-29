"""Earn resource-dependent commands through their authored input sequences."""
import argparse
import json
from pathlib import Path
from filia_inventory import mirror, _reads_input
from roster_scenarios import _stream, _visible

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    for name in ('eliza', 'blackdahlia', 'double', 'beowulf', 'umbrella'):
        table = json.loads((ROOT/'build/destination-audit/tables'/f'{name}.json').read_bytes())
        moves = table['moves']
        cases = []

        def command(target):
            return _stream(next(link['condition'] for move in moves
                for link in move['transitions'] if link['target'] == target
                and _reads_input(link['condition'])))

        def emit(target, keys, gap=1000, label='earned-resource'):
            for right in (True, False):
                cases.append(dict(id=f'{name}.{label}.{target}.{len(cases)}',
                    character=name, opponent=name, player=1, facing_right=right,
                    frames=[[k if right else mirror(k), 0] for k in [0]*4+keys],
                    gap=gap, meter=[500, 500], primary_target=target,
                    expected_move=_visible(moves, target), category=label,
                    intent='move', requires=''))

        if name == 'eliza':
            # Taunt's final record sets bit 23, which gates the Eliza form
            # of the vampire super. No resource bit is injected by a test.
            for gap in (95, 1000):
                emit(203, command(189)+[0]*260+command(203)+[0]*500, gap)
                for delay in (30, 60, 100):
                    emit(255, command(206)+[0]*delay+command(255)+[0]*500, gap)
        if name == 'blackdahlia':
            for deploy, target in ((178, 172), (179, 173), (180, 174)):
                for delay in (80, 150, 240):
                    emit(target, command(deploy)+[0]*delay+command(target)+[0]*220)
            for delay in (100, 180, 260):
                brigade=command(239)+[0]*delay
                emit(240, brigade+command(240)+[0]*350)
                emit(241, brigade+command(185)+command(241)+[0]*350)
        if name == 'double':
            for target in (223, 224, 225):
                for delay in (30, 60, 120, 180):
                    emit(target, command(218)+[0]*delay+command(target)+[0]*350)
        if name == 'beowulf':
            # Held LP builds the authored three Hype levels. Chair toss
            # and movement must establish proximity for a legal pickup.
            hype=[16]*184+[0]*80
            for toss in (191, 194, 195):
                for walk in (0, 40, 80):
                    prefix=hype+command(toss)+[0]*140+[2]*walk+[0]*2
                    emit(185, prefix+command(185)+[0]*250)
                    emit(187, prefix+command(187)+[0]*350)
                    emit(184, prefix+[68]+[0]*20+command(184)+[0]*250)
        if name == 'umbrella':
            for motion in ([1,5,4,6,2,10,8,9], [2,6,4,5,1,9,8,10]):
                for count in (1,2):
                    for end in (144,16,128):
                        emit(253, motion*count+[end]+[0]*280)
                        opener=next(m['index'] for m in moves if m['name']=='s.CutiePtooie')
                        emit(254, motion*count+command(opener)+[8|end]+[0]*280)
        folder=args.out/name
        folder.mkdir(parents=True,exist_ok=True)
        (folder/'inputs.jsonl').write_text(''.join(json.dumps(case)+'\n' for case in cases))
        print(name,len(cases))


if __name__ == '__main__':
    main()
