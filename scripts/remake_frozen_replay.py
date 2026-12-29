"""Replay an accepted roster bank without regenerating or regrading its originals."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import importlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
runner = importlib.import_module('compare-roster')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    runner.save(path, json.dumps(value, indent=2, allow_nan=False).encode('utf-8'))


def replay(args, folder):
    source = folder/'inputs.jsonl'
    prior_path = folder/'report.json'
    prior = json.loads(prior_path.read_text(encoding='utf-8'))
    cases = [json.loads(line) for line in source.read_text(encoding='utf-8').splitlines()]
    assert len(cases) == prior['cases'] == len(prior['results']), folder
    assert sha(source) == prior['inputs_sha256'], folder
    old = {row['id']: row for row in prior['results']}
    assert len(old) == len(cases) and set(old) == {c['id'] for c in cases}
    assert not any(row.get('first') or row.get('rollback') or row.get('error') for row in old.values())
    output = args.out/folder.name
    output.mkdir(parents=True, exist_ok=True)
    runner.save(output/'inputs.jsonl', source.read_bytes())
    results = []
    references = []
    with ThreadPoolExecutor(max_workers=2) as hosts:
        for start in range(0, len(cases), args.batch):
            batch = cases[start:start+args.batch]
            normal = hosts.submit(runner.host, args.binary, args.data, batch, False)
            restored = hosts.submit(runner.host, args.binary, args.data, batch, True)
            actual, repeated = normal.result(), restored.result()
            for case in batch:
                previous = old[case['id']]
                path = args.cache/previous['reference_bank']/(runner.key(case)+'.z')
                original, reason = runner.read_trace(path)
                assert not reason and len(original) == previous['checked'] == len(case['frames']), case['id']
                result = runner.compare(case, actual[case['id']], repeated[case['id']], original, reason)
                result['reference_bank'] = previous['reference_bank']
                result['previous_status'] = previous['status']
                references.append((case['id'], sha(path)))
                results.append(result)
            save(output/'progress.json', dict(cases=len(cases), checked_cases=len(results),
                simulator_sha256=args.binary_sha256, results=results))
            print(folder.name, len(results), '/', len(cases), dict(Counter(r['status'] for r in results)), flush=True)
    runner.check_controls(cases, results)
    changed_grades = [r['id'] for r in results if not r.get('first') and not r.get('rollback')
                      and r['status'] != old[r['id']]['status']]
    assert sha(args.binary) == args.binary_sha256, 'Pinned simulator changed'
    report = dict(character=folder.name, cases=len(cases), checked=sum(r['checked'] for r in results),
        counts=dict(Counter(r['status'] for r in results)),
        gameplay_differences=sum(bool(r.get('first')) for r in results),
        rollback_differences=sum('rollback' in r for r in results),
        unexplained_grade_changes=changed_grades,
        simulator_sha256=args.binary_sha256, source_checkpoint_sha256=args.checkpoint_sha256,
        frozen_report_sha256=sha(prior_path), inputs_sha256=sha(source),
        frozen_reference_hashes=prior['reference_hashes'], reference_files_sha256=runner.key(references),
        comparator_sha256=runner.key({Path(p).name:sha(Path(p)) for p in
            (runner.__file__, runner.filia.__file__, __file__)}), results=results)
    save(output/'report.json', report)
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--baseline', type=Path, default=ROOT/'build/roster-full64')
    p.add_argument('--cache', type=Path, default=ROOT/'build/.roster-reference')
    p.add_argument('--data', type=Path, default=ROOT/'runtime/data02')
    p.add_argument('--binary', type=Path, required=True)
    p.add_argument('--checkpoint', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--character', action='append')
    p.add_argument('--jobs', type=int, default=2)
    p.add_argument('--batch', type=int, default=128)
    args = p.parse_args()
    assert 1 <= args.jobs <= 4 and args.batch > 0
    args.binary = args.binary.resolve()
    args.binary_sha256 = sha(args.binary)
    args.checkpoint_sha256 = sha(args.checkpoint)
    checkpoint = json.loads(args.checkpoint.read_text(encoding='utf-8'))
    assert checkpoint['binaries']['filia-trace.exe'] == args.binary_sha256
    folders = sorted(path.parent for path in args.baseline.glob('*/report.json')
                     if not args.character or path.parent.name in args.character)
    assert folders and (not args.character or {f.name for f in folders} == set(args.character))
    args.out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=args.jobs) as workers:
        reports = list(workers.map(lambda folder: replay(args, folder), folders))
    summary = dict(scope='Frozen original roster timelines; full remake acceptance remains open',
        simulator_sha256=args.binary_sha256, source_checkpoint_sha256=args.checkpoint_sha256,
        characters=len(reports), cases=sum(r['cases'] for r in reports),
        checked=sum(r['checked'] for r in reports),
        gameplay_differences=sum(r['gameplay_differences'] for r in reports),
        rollback_differences=sum(r['rollback_differences'] for r in reports),
        unexplained_grade_changes=sum(len(r['unexplained_grade_changes']) for r in reports),
        reports={r['character']:sha(args.out/r['character']/'report.json') for r in reports})
    save(args.out/'summary.json', summary)
    print(json.dumps(summary, indent=2), flush=True)
    return int(any(summary[k] for k in ('gameplay_differences','rollback_differences','unexplained_grade_changes')))


if __name__ == '__main__':
    raise SystemExit(main())
