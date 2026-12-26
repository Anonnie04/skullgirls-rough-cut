"""Bind each fighter's finite authored input queue to a common replay build.

Reuse the detailed Eliza audit. Displayed moves and matching old inputs are
evidence for those observations; ordered input links remain separate work.
"""
import argparse
import json
from pathlib import Path

import eliza_move_coverage as coverage
import roster_command_review as review
import roster_inventory as inventory
import roster_scenarios as scenarios


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--character', choices=inventory.CHARACTERS, action='append')
    cli.add_argument('--build', type=Path, required=True)
    cli.add_argument('--reports', type=Path, required=True)
    cli.add_argument('--review', type=Path, default=inventory.ROOT/'build/roster-first53/review')
    cli.add_argument('--out', type=Path, required=True)
    args = cli.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    dump = args.build/'skullgirls-foit-dump.exe'
    data = inventory.DEFAULT_DATA
    pins = json.loads((args.build/'pins.json').read_bytes())
    dependencies = [Path(__file__), Path(coverage.__file__), Path(review.__file__),
                    Path(inventory.__file__), Path(scenarios.__file__), dump,
                    data/'characters-foits.gfs', args.build/'pins.json']
    sources = {str(p): coverage.sha(p) for p in dependencies}
    entries = {}
    for name in args.character or inventory.CHARACTERS:
        inputs = args.reports/name/'inputs.jsonl'
        report_path = args.reports/name/'report.json'
        cases = [json.loads(line) for line in inputs.read_bytes().splitlines()]
        report = json.loads(report_path.read_bytes())
        if report['simulator_sha256'] != pins['executables']['filia-trace.exe']:
            raise ValueError('Replay does not belong to selected build: '+name)
        paths = [inputs, report_path, args.review/name/'inventory.json', args.review/name/'queue.jsonl']
        bound = {str(p): coverage.sha(p) for p in paths}
        table = inventory.load_table(name, dump, data)
        residual = {r['target']: r for r in review.classify(args.review, name)}
        result = coverage.audit(table, cases, report, residual)
        result.update(character=name, source_aggregate=pins['source_aggregate'],
                      simulator_sha256=report['simulator_sha256'], sources={**sources, **bound},
                      full_character_acceptance=False)
        if bound != {str(p): coverage.sha(p) for p in paths}:
            raise ValueError('Audit inputs changed: '+name)
        output = args.out/(name+'.json')
        output.write_text(json.dumps(result, separators=(',', ':'))+'\n', encoding='utf-8')
        entries[name] = dict(counts=result['counts'], output=output.as_posix(), sha256=coverage.sha(output))
        print(name, result['counts'], flush=True)
    if sources != {str(p): coverage.sha(p) for p in dependencies}:
        raise ValueError('Audit dependencies changed')
    summary = dict(source_aggregate=pins['source_aggregate'], sources=sources, fighters=entries,
                   full_character_acceptance=False,
                   limit='This inventory does not prove unmeasured links or grant action credit to equal misses.')
    (args.out/'summary.json').write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
