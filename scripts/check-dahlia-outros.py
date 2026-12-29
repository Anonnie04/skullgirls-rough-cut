"""Replay Dahlia's installed outro tables through original x86 and the host scene."""
import argparse
import collections
import importlib
import hashlib
import json
from pathlib import Path
import subprocess

from roster_reference import RosterReference
from roster_intro_points import PointEntrance
from roster_intro_native import FIELDS
equal = importlib.import_module('compare-filia').equal


def sha256(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source, 'sha256').hexdigest()


class ResultScene(PointEntrance):
    def actor(self, slot, table, side, right):
        actor = super().actor(slot, table, side, right)
        if slot:
            # 004981D0 publishes the camera edges for every helper too.
            # These are the host's stationary 1280-wide result viewport.
            advance = actor.advance
            def step(keys):
                actor.set(0x0f, 1250 if self.result_right else 1220)
                actor.set(0x10, 2530 if self.result_right else 2500)
                advance(keys)
            actor.advance = step
        return actor


def host(binary, data, trials, restore):
    stream = ''.join(f'{key} {side} {right} {choice} 360 {120 if restore else -1}\n'
                     for key, side, right, choice in trials)
    raw = subprocess.check_output([binary, data, '--trace'], input=stream.encode(), timeout=180)
    rows = {key: [] for key, *_ in trials}
    for line in raw.decode().splitlines():
        key, tick, *values = line.split()
        assert int(tick) == len(rows[key])
        values = list(map(float, values)); n = len(FIELDS)
        row = {'body': values[:n]}
        assert (len(values)-n) % (n+3) == 0
        for offset in range(n, len(values), n+3):
            cid, entity, parent = map(int, values[offset:offset+3])
            row[f'{cid}.{entity}'] = values[offset+3:offset+3+n]
        rows[key].append(row)
    assert all(len(v) == 360 for v in rows.values())
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('build', 'data', 'exe', 'modules', 'out'):
        p.add_argument('--'+name, type=Path, required=True)
    p.add_argument('--reference', type=Path)
    args = p.parse_args(); args.out.mkdir(parents=True, exist_ok=True)
    inputs = {'original': sha256(args.exe),
              'foit': hashlib.sha256(subprocess.check_output(
                  [args.build/'skullgirls-foit-dump.exe', args.data, 'blackdahlia'], timeout=120)).hexdigest()}
    trials = [(f'{side}.{right}.{choice}', side, right, choice)
              for side in range(2) for right in range(2) for choice in range(7)]
    if args.reference:
        receipt = json.loads(args.reference.with_name('provenance.json').read_text(encoding='utf-8'))
        assert receipt['inputs'] == inputs, 'Cached native trace uses different executable or move data'
        assert receipt['native_sha256'] == sha256(args.reference), 'Cached native trace changed'
        expected = json.loads(args.reference.read_text(encoding='utf-8'))
        assert set(expected) == {t[0] for t in trials} and all(len(rows)==360 for rows in expected.values())
    else:
        oracle = RosterReference(args.exe.resolve(), (args.build/'skullgirls-foit-dump.exe').resolve(),
                                args.data.resolve(), args.modules.resolve())
        scene = ResultScene(oracle, 'blackdahlia')
        expected = {}
        for key, side, right, choice in trials:
            scene.result_right = right
            scene.clips = [scene.table.moves[564 if choice == 6 else 563]]
            actor = scene.actor(0, scene.table, side, right)
            actor.set(0xa8, choice % 6); actor.set(0xa9, 1)
            actor.set(0x0f, 600); actor.set(0x10, 3100)
            rows = list(scene.turns(actor, side, 0, 360, outro=True))[1:]
            assert len(rows) == 360
            expected[key] = rows
            print('native', key, sorted(set(int(r['body'][0]) for r in rows)), flush=True)
    (args.out/'native.json').write_text(json.dumps(expected), encoding='utf-8')
    binary = (args.build/'dahlia_presentation-moves-test.exe').resolve()
    actual = host(binary, args.data.resolve(), trials, False)
    restored = host(binary, args.data.resolve(), trials, True)
    (args.out/'host.json').write_text(json.dumps(actual), encoding='utf-8')
    results = []
    for key, *_ in trials:
        first = None; differences = collections.Counter()
        for tick, (wanted, got) in enumerate(zip(expected[key], actual[key], strict=True)):
            def groups(row):
                result = collections.defaultdict(list)
                for name, values in row.items(): result[name.split('.')[0]].append(values[:len(FIELDS)])
                return result
            a, b = groups(wanted), groups(got)
            for group in a.keys() | b.keys():
                if len(a[group]) != len(b[group]):
                    differences[group+'.count'] += 1
                    if first is None: first = [tick, group+'.count', len(a[group]), len(b[group])]
                for x, y in zip(a[group], b[group]):
                    for field, u, v in zip(FIELDS, x, y):
                        if not equal(u, v):
                            differences[group+'.'+field] += 1
                            if first is None: first = [tick, group+'.'+field, u, v]
        rollback = actual[key] == restored[key]
        results.append(dict(key=key, first=first, differences=dict(differences), rollback=rollback))
    report = dict(cases=len(results), frames=sum(map(len, expected.values())), results=results,
                  passed=sum(not r['differences'] and r['rollback'] for r in results))
    (args.out/'report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    (args.out/'provenance.json').write_text(json.dumps(dict(
        inputs=inputs, data=str(args.data.resolve()),
        reference=str(args.reference.resolve()) if args.reference else None,
        native_sha256=sha256(args.out/'native.json'), host_sha256=sha256(binary),
        script_sha256=sha256(Path(__file__))), indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))
    return int(report['passed'] != report['cases'])


if __name__ == '__main__':
    raise SystemExit(main())
