"""Replay the frozen Filia reference bank and independently check case order."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import importlib
import json
from pathlib import Path

filia = importlib.import_module('compare-filia')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--baseline', type=Path, default=Path('build/filia-parity/roster-c64'))
    p.add_argument('--binary', type=Path, required=True)
    p.add_argument('--manifest', type=Path, required=True)
    p.add_argument('--data', type=Path, default=Path('runtime/data02'))
    p.add_argument('--out', type=Path, required=True)
    args = p.parse_args()
    binary_hash = sha(args.binary)
    manifest_hash = sha(args.manifest)
    assert json.loads(args.manifest.read_text())['binaries']['filia-trace.exe'] == binary_hash
    source = args.baseline/'inputs.jsonl'
    prior = json.loads((args.baseline/'report.json').read_text())
    references = json.loads((args.baseline/'reference.json').read_text())
    cases = [json.loads(line) for line in source.read_text().splitlines()]
    filia.validate(cases)
    assert len(cases) == prior['cases'] == len(prior['results']) == len(references['cases'])
    assert prior['reference_key'] == references['key']
    assert all(r['status'] == 'matched' and not r.get('first') for r in prior['results'])
    assert {c['id'] for c in cases} == set(references['cases'])
    reverse = list(reversed(cases))
    with ThreadPoolExecutor(max_workers=2) as pool:
        normal = pool.submit(filia.run_game, args.binary, args.data, cases)
        reversed_run = pool.submit(filia.run_game, args.binary, args.data, reverse)
        actual = filia.parse(normal.result(), cases)
        repeated = filia.parse(reversed_run.result(), reverse)
    results = []
    for case in cases:
        expected, reason = references['cases'][case['id']]
        assert not reason and len(expected) == len(case['frames'])
        result = filia.compare(case, actual[case['id']], expected, reason)
        if actual[case['id']] != repeated[case['id']]:
            result['order_difference'] = True
        results.append(result)
    assert sha(args.binary) == binary_hash and sha(args.manifest) == manifest_hash
    report = dict(scope='Frozen Filia timelines and case-order independence; not a rollback test',
        cases=len(cases), checked=sum(r['checked'] for r in results),
        counts=dict(Counter(r['status'] for r in results)),
        gameplay_differences=sum(bool(r.get('first')) for r in results),
        order_differences=sum(bool(r.get('order_difference')) for r in results),
        simulator_sha256=binary_hash, manifest_sha256=manifest_hash,
        frozen_files_sha256={n:sha(args.baseline/n) for n in ('inputs.jsonl', 'report.json', 'reference.json')},
        comparator_sha256={Path(n).name:sha(Path(n)) for n in (__file__, filia.__file__)}, results=results)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out/'report.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k != 'results'}, indent=2), flush=True)
    return int(bool(report['gameplay_differences'] or report['order_differences']))


if __name__ == '__main__':
    raise SystemExit(main())
