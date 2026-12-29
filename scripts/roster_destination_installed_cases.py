"""Exercise Robo-Fortune's earned install and homing-jump follow-ups.

Only controller input is supplied. The original selector must earn the
install, hit-confirm, jump and every requested destination itself.
"""
import argparse
import json
from pathlib import Path
from roster_scenarios import _stream, _visible
from filia_inventory import mirror

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    table = json.loads((ROOT/'build/destination-audit/tables/robofortune.json').read_bytes())
    moves = table['moves']
    cases = []

    def command(target):
        return _stream(next(link['condition'] for move in moves
                            for link in move['transitions'] if link['target'] == target))

    def emit(target, keys, gap, label):
        for right in (True, False):
            frames = [[key if right else mirror(key), 0] for key in keys]
            cases.append(dict(id=f'robofortune.{label}.{target}.{len(cases)}',
                character='robofortune', opponent='robofortune', player=1,
                facing_right=right, frames=frames, gap=gap, meter=[500, 500],
                primary_target=target, expected_move=_visible(moves, target),
                category=label, intent='move', requires=''))

    install = [0]*4 + command(195) + [0]*240
    for target in (203, 204, 205, 206, 207, 208):
        for delay in (4, 10, 18, 28):
            prefix = install + ([16]+[0]*delay if target >= 206 else [])
            emit(target, prefix+command(target)+[0]*220, 95, 'earned-install')
    for target in (97, 98, 100, 102, 103):
        for jump in ([8], [4, 8]):
            for delay in (3, 12, 25):
                emit(target, install+jump+[0]*delay+command(target)+[0]*180,
                     1000, 'installed-airdash')
    for target in (116, 130, 132, 134, 136, 138, 140):
        for delay in (8, 16, 24, 36):
            prefix = [0]*4+[512]+[0]*delay+[8]+[0]*12
            emit(target, prefix+command(target)+[0]*160, 95, 'homing-followup')
    folder = args.out/'robofortune'
    folder.mkdir(parents=True, exist_ok=True)
    (folder/'inputs.jsonl').write_text(''.join(json.dumps(case)+'\n' for case in cases))
    print(len(cases), 'controller-only cases')


if __name__ == '__main__':
    main()
