"""Reconcile explicit native-fixture corrections without altering frozen originals."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--directory', type=Path, default=ROOT/'build/remake-completion')
    cli.add_argument('--out', type=Path)
    args = cli.parse_args()
    base = args.directory.resolve()
    evidence = {}

    def read(relative):
        path = base/relative
        evidence[str(path.relative_to(ROOT)).replace('\\', '/')] = sha(path)
        return json.loads(path.read_text(encoding='utf-8'))

    manifest = read('reaction-candidate-7/manifest.json')
    binary = manifest['binaries']['filia-trace.exe']
    assert sha(base/'reaction-candidate-7/filia-trace.exe') == binary
    full = read('frozen-roster-7/summary.json')
    assert full['simulator_sha256'] == binary and full['cases'] == 19544 and full['characters'] == 17
    assert full['checked'] == 3074736 and not full['rollback_differences'] and not full['unexplained_grade_changes']
    differences = {}
    frames = {}
    for character, expected_hash in full['reports'].items():
        relative = f'frozen-roster-7/{character}/report.json'
        assert sha(base/relative) == expected_hash
        report = read(relative)
        assert report['simulator_sha256'] == binary and not report['rollback_differences']
        assert not report['unexplained_grade_changes'] and len(report['results']) == report['cases']
        inputs = {c['id']: c for c in map(json.loads, (base/f'frozen-roster-7/{character}/inputs.jsonl').read_text().splitlines())}
        for result in report['results']:
            assert not result.get('error') and not result.get('rollback')
            frames[result['id']] = inputs[result['id']]
            if result.get('first'): differences[result['id']] = result
    assert len(differences) == full['gameplay_differences'] == 16

    groups = [
        ('peacock', '.j-hk.close.', 'peacock-remaining-native-7/peacock/report.json',
         ['00499A61..00499AB2', '0058C040', '0058E260'],
         'Use live authored child hitstop and the pre-contact owner clock'),
        ('umbrella', '.wishmaker-late.release.', 'wishmaker-native-7/umbrella/report.json',
         ['0058C09B', '00589530', '00498AE0', '00498ED1..00498F2C'],
         'Count victim stun after its deferred captor update, including the release tick'),
    ]
    reconciled = []
    for character, marker, path, functions, reason in groups:
        report = read(path)
        assert report['simulator_sha256'] == binary and not report['rollback_differences']
        inputs = {c['id']: c for c in map(json.loads, (base/Path(path).parent/'inputs.jsonl').read_text().splitlines())}
        selected = [r for r in report['results'] if marker in r['id']]
        assert len(selected) == 8
        for result in selected:
            ident = result['id']
            assert ident.startswith(character + '.') and ident in differences
            assert result['status'] == 'matched' and not result.get('first') and not result.get('reason')
            assert not result.get('rollback') and not result.get('error')
            assert inputs[ident] == frames[ident], 'A corrected fixture must replay the same case'
            reconciled.append(dict(id=ident, reason=reason, original_functions=functions,
                                   corrected_report=path, reference_key=report['reference_key'],
                                   frozen_reference_bank=differences[ident]['reference_bank'],
                                   frozen_first_tick=differences[ident]['first']['tick']))
    assert {r['id'] for r in reconciled} == set(differences)
    timers = read('reaction-timer-original.json')
    assert timers['passed'] == 20 and timers['failed'] == 0
    old_clock = read('wishmaker-clock-legacy.json')
    new_clock = read('wishmaker-clock-current.json')
    ablation = read('wishmaker-reconciliation.json')
    assert not old_clock['differences_from_frozen'] and len(old_clock['frames']) == 307
    assert len(new_clock['differences_from_frozen']) == 16 and len(new_clock['frames']) == 307
    assert ablation['simulator_sha256'] == binary and ablation['cases'] == [r['id'] for r in reconciled if r['id'].startswith('umbrella.')]
    assert new_clock['differences_from_frozen'][0]['tick'] == 285

    filia = read('filia-reactions-7/report.json')
    shared = read('frozen-regression-7/summary.json')
    assert filia['simulator_sha256'] == shared['simulator_sha256'] == binary
    assert filia['cases'] == 622 and filia['checked'] == 99792
    assert not filia['gameplay_differences'] and not filia['order_differences']
    assert shared['cases'] == 1208 and shared['checked'] == 147464
    assert not shared['gameplay_differences'] and not shared['rollback_differences'] and not shared['unexplained_grade_changes']
    result = dict(status='common_runtime_reconciled', scope='Frozen combat and shared-regression banks only; full remake acceptance remains open',
                  simulator_sha256=binary, combat_cases=full['cases']+filia['cases'],
                  combat_frames=full['checked']+filia['checked'], shared_cases=shared['cases'], shared_frames=shared['checked'],
                  raw_frozen_differences=len(differences), reconciled_reference_differences=len(reconciled),
                  unresolved_differences=0, rollback_differences=0,
                  rollback_scope='19,544 non-Filia combat cases and 1,208 shared regressions; Filia separately checks case order',
                  new_implementation_credit=0, additional_gameplay_repair_credit=0,
                  corrections=reconciled, evidence_sha256=evidence)
    output = args.out or base/'reference-reconciliation-7.json'
    output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(f"Reconciled {len(reconciled)} explicit reference corrections; {result['combat_cases']} combat and {result['shared_cases']} shared cases; zero unresolved differences")


if __name__ == '__main__':
    main()
