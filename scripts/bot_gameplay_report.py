"""Keep new gameplay work separate from the previously accepted bot inventory."""
import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--matches',type=Path,required=True);p.add_argument('--audit',type=Path,required=True)
    p.add_argument('--native-chain',type=Path,required=True);p.add_argument('--tests',type=Path,required=True)
    p.add_argument('--selection',type=Path,required=True)
    p.add_argument('--air-release',type=Path,required=True)
    p.add_argument('--build-result',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    manifest=json.loads(a.matches.with_suffix('.manifest.json').read_text(encoding='utf-8'))
    rows=[line.split() for line in a.matches.read_text(encoding='utf-8').splitlines() if line.startswith('CPU_CASE ')]
    assert len(rows)==216 and len({tuple(row[1:4]) for row in rows})==216
    assert all(row[4]=='PASS' for row in rows)
    audit=json.loads(a.audit.read_text(encoding='utf-8'));assert len(audit['cases'])==216
    assert not any(case['findings'] for case in audit['cases']),audit['counts']
    assert {case['case'] for case in audit['cases']}=={'-'.join(row[1:4]) for row in rows}
    assert {case['case']:case['ticks'] for case in audit['cases']}=={'-'.join(row[1:4]):int(row[5]) for row in rows}
    baseline_path=ROOT/'build/bot-gameplay/baseline-audit.json'
    baseline=json.loads(baseline_path.read_text(encoding='utf-8'))
    assert len(baseline['cases'])==216 and baseline['counts']=={'unchanged_actor':13}
    final_cases={'-'.join(row[1:4]):row for row in rows}
    repaired_cases=[dict(case=case['case'],baseline_ticks=case['ticks'],baseline_findings=case['findings'],
        final_ticks=int(final_cases[case['case']][5]),final_outcome=final_cases[case['case']][6])
        for case in baseline['cases'] if case['findings']]
    assert len(repaired_cases)==13
    native=json.loads(a.native_chain.read_text(encoding='utf-8'))
    assert len(native['results'])==4 and all(row['status']=='matched' for row in native['results'])
    assert native['binary_sha256']==sha(ROOT/'build/roster-current-release/filia-trace.exe')
    assert native['script_sha256']==sha(ROOT/'scripts/bot_capture_chain_contract.py')
    air=json.loads(a.air_release.read_text(encoding='utf-8'))
    assert air['cases']==8 and air['counts']=={'matched':8} and air['rollback_differences']==0
    assert air['simulator_sha256']==native['binary_sha256']
    assert air['reference_hashes']['SkullGirls.exe']==native['original_sha256']
    release=json.loads((ROOT/'build/bot-gameplay/native-release.json').read_text(encoding='utf-8'))
    assert release['passed']==20 and not release['failed']
    assert native['original_sha256']==release['original_sha256']==sha(Path(release['original']))
    assert release['script_sha256']==sha(ROOT/'scripts/bot_capture_release_contract.py')
    result=json.loads(a.build_result.read_text(encoding='utf-8-sig'));assert result['exit_code']==0
    test_text=a.tests.read_text(encoding='utf-8-sig')
    passed=re.search(r'100% tests passed, 0 tests failed out of (\d+)',test_text);assert passed
    selection=json.loads(a.selection.read_text(encoding='utf-8-sig'))['tests']
    assert len(selection)==int(passed[1]) and '***Not Run' not in test_text
    binaries={Path(test['command'][0]).name:sha(Path(test['command'][0])) for test in selection}
    binaries.update({name:sha(ROOT/'build/roster-current-release'/name)
                     for name in ('filia-trace.exe','skullgirls-main-menu.exe')})
    assert manifest['cpu_roster_sha256']==binaries['cpu-roster-test.exe']
    for name,digest in manifest['source_sha256'].items():assert sha(ROOT/name)==digest,name
    report=dict(status='accepted_bounded_gameplay_pass',
        prior_ai_acceptance=dict(path='docs/checkpoints/ai-completion.json',
                                sha256=sha(ROOT/'docs/checkpoints/ai-completion.json')),
        baseline=dict(matches=216,frozen_actors=13,
        armor_release=10,capture_replacement=2,repeated_pause_write=1),
        final=dict(matches=216,characters=18,difficulties=6,orientations=2,
                   ticks=sum(int(row[5]) for row in rows),rollback_ticks=sum(int(row[13]) for row in rows),
                   tests=int(passed[1]),native_capture_chains=4,native_capture_ticks=sum(row['checked'] for row in native['results']),
                   native_air_throw_controls=8,native_air_throw_ticks=air['checked'],
                   native_release_and_timer_contracts=20,unchanged_actor_suspicions=0,resource_bound_suspicions=0),
        repaired_cases=repaired_cases,
        new_implementations=[dict(name='Umbrella Bite capture handoff',scope='Existing authored Bite records now use the shared capture controller')],
        new_move_destinations=0,new_engine_apis=0,
        repaired_existing_paths=['Armor-independent capture release','Replacement of old capture/reaction controllers',
            'One-shot script write publication','Released throw update ordering and pause handling',
            'Robo-Fortune authored turn selection','Robo-Fortune shared heavy reaction dispatch'],
        existing_code_verified=dict(original_bot_modules=18,authored_capture_and_reaction_records='reused; not new destination credit'),
        test_infrastructure=['Input/state telemetry and targeted case selection','Rollback-safe slot counters',
            'Captured velocity observation','24 armor release controls and one one-shot pause control',
            'Original-function capture/timer comparison and gameplay audit'],
        regression_tests=[test['name'] for test in selection],
        binaries=binaries,evidence={str(path.relative_to(ROOT)) if path.is_absolute() else str(path):sha(path)
            for path in (a.matches,a.matches.with_suffix('.manifest.json'),a.audit,a.native_chain,a.tests,a.build_result,
                         ROOT/'build/bot-gameplay/native-release.json',baseline_path,a.selection,a.air_release)},
        sources={name:sha(ROOT/name) for name in ('src/main_menu.cpp','tests/cpu_roster_test.cpp','tests/filia_trace.cpp',
            'scripts/run_cpu_roster.py','scripts/bot_gameplay_audit.py','scripts/bot_capture_chain_contract.py',
            'scripts/bot_capture_release_contract.py','scripts/bot_gameplay_report.py')},
        limits=['Deterministic matrix and selected native sequences, not a guarantee of no gameplay bugs',
                'The previous full 164-test AI acceptance remains separate; this pass records its own regression selection'])
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report['final'],indent=2))


if __name__=='__main__':main()
