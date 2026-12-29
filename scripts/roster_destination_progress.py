"""Merge bounded destination evidence without replacing the historical 290 ledger.

This is an in-progress inventory, not release acceptance. Individual reports
retain their tested binary and their prepared or from-neutral context.
"""
import hashlib,json
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build/destination-completion'
FOLDERS=(
    'final/recovery','final/combat','combat-finish/annie/combat',
    'combat-finish/blackdahlia/combat','combat-finish/marie/combat',
    'combat-finish/robofortune/combat','team-destinations','sequences-verified/combat',
    'followups-current/combat','immediate-fix/combat','painwheel-motion-fix/combat',
    'parasoul-followup-fix/combat','double-repeat-fix/combat','beowulf-stance-fix/combat',
    'roster-current-combat/combat','assist-destinations','followups-final/combat',
    'sequences-rest-verified/combat','lenient-verified/combat','fukua-age-fix/combat',
    'throw-limits-fix/combat','painwheel-limits-fix/combat','sequel-destinations',
    'beowulf-buffer-fix/combat','guard-verified/combat','kara-verified/combat','kara-expanded-verified/combat',
    'guard-dispatch-fixed/combat','capture-dispatch-fixed/combat','closure-verified/combat',
    'closure-flight/combat','closure-tears/combat','motion-corrections/combat','movement-bridge-verified/combat',
    'closure-verified-latest/combat','linked-world-fix/combat',
    'movement-bridge-robo-lifetime/combat','hype-followup-verified/combat',
    'star-earned-verified/combat','charge-resource-verified/combat','roster-motion-combat/combat',
    'charge-dash-fixed/combat','star-deactivate-verified/combat',
    'turn-command-verified/combat','star-landing-corrected/combat',
    'raging-contact-fixed/combat','assist-child-clocks','assist-original-extended',
    'robo-installed-ready/combat','earned-resources-verified/combat',
    'vampire-held-verified/combat','linked-contact-verified/combat','moai-ring-verified/combat',
    'robo-hk-verified/combat','capture-intro-verified/combat','sequel-spaced',
    'doily-vampire-verified/combat','linked-dahlia-verified/combat','held-air-verified/combat',
    'raging-complete-verified/combat','alpha-buffer-verified/combat',
    'timer-capture-verified/combat','onslaught-verified/combat','glide-release-verified/combat',
    'capture-health-verified/combat','bellring-recovery-verified/combat',
    'sekhmet-linked-verified/combat','sustained-chain-verified/combat',
    'contact-heal-verified/combat','masked-vampire-verified/combat',
    'script-rng-verified/combat','aligned-verified/combat',
    'linked-owner-verified/combat','seed-aligned-verified/combat','reserve-status-verified',
    'contact-order-knuckle/combat','contact-order-blood/combat','foundation-clocks-hand/combat',
    'foundation-integrated-validation/combat','foundation-handoff-validation/combat',
    'foundation-empty-strike-validation/combat','foundation-held-validation/combat',
    'foundation-release-contact-check/combat','foundation-release-contact-validation/combat',
    'foundation-release-regression/combat','foundation-resource-validation/combat','foundation-response-regression/combat',
    'foundation-super-grab-validation/combat','foundation-chain-validation/combat','foundation-linked-super-validation/combat',
    'foundation-helper-validation/combat','foundation-finisher-validation/combat',
    'foundation-chair-present-validation/combat','foundation-kara-validation/combat',
    'foundation-facing-validation/combat','foundation-charge-kara-validation/combat',
    'foundation-seated-validation/combat','foundation-squigly-predicate-validation/combat',
    'foundation-ground-impact-validation/combat',
    'foundation-contact-state-fixed-squigly/combat',
    'foundation-impact-live-validation/combat','foundation-branch-validation/combat',
    'foundation-native-context-validation/combat','foundation-rekka-branch-validation/combat',
    'foundation-resource-guard-validation/combat','foundation-live-prerequisite-validation/combat',
    'foundation-helper-closure-validation/combat','foundation-guard-entry-validation/combat',
    'foundation-incoming-stance-fortune/combat','foundation-cancel-window-validation/combat',
    'foundation-guard-spacing-validation/combat','foundation-freeze-mask-validation/combat',
    'foundation-regular-followup-validation','foundation-button-lock-validation')
NEW_PATHS={'Normals','FlyingNormals','AlphaCounter','Possibly_Called_A1_SameTime',
           'Possibly_Called_A2_SameTime','Possibly_Called_Kara','c.BlockStunStart','s.RagingDragon',
           'Intro_Messatsu','Intro_Q','s.HeadRecall_BetweenDowns'}
VERIFIED_DISPOSITIONS=('historical_verified','new_destination_path','existing_destination_verified')
# Explicitly reviewed and approved as inactive in the supplied original. An
# unreached trial or a prepared body alone must never produce this disposition.
INACTIVE_ORIGINAL={('parasoul',66),('parasoul',206),('parasoul',207),('parasoul',208),
    ('painwheel',68),('painwheel',233),('painwheel',535),('eliza',69),('eliza',241),
    ('eliza',242),('beowulf',69),('annie',68),('annie',130),('marie',218)}


def classify_inactive_original(rows):
    for row in rows:
        if (row['character'],row['target']) not in INACTIVE_ORIGINAL:continue
        if row['disposition']!='unverified':continue
        entry=row.get('entry_prerequisite_evidence',{})
        if not row.get('prepared_body_evidence') or entry.get('legal_entry_credit') is not False:continue
        if not entry.get('report') or not entry.get('finding'):continue
        row['disposition']='inactive_original'
        row['inactive_scope']='Supplied original data and reviewed engine entry/writer functions'
        row['implementation_missing']=False


def summarize(rows):
    counts=Counter(row['disposition'] for row in rows)
    confirmed=sum(counts[k] for k in VERIFIED_DISPOSITIONS)
    inactive=counts['inactive_original']
    unresolved=counts['unverified']
    assert confirmed+inactive+unresolved==len(rows)
    return dict(counts=dict(counts),total=len(rows),confirmed=confirmed,
        active_total=len(rows)-inactive,inactive_original=inactive,unresolved=unresolved,
        accounted=confirmed+inactive)


def main():
    baseline=ROOT/'build/destination-implementation/implementation-ledger.json'
    rows=json.loads(baseline.read_bytes())['destinations']
    ledger={(r['character'],r['target']):dict(character=r['character'],target=r['target'],
        name=r['name'],route=r['route'],baseline_verified=r['status']!='not_yet_verified',
        disposition='historical_verified' if r['status']!='not_yet_verified' else 'unverified',
        evidence=[]) for r in rows}
    pins={str(baseline.relative_to(ROOT)):hashlib.sha256(baseline.read_bytes()).hexdigest()}
    def credit(name,target,path,context,evidence):
        row=ledger.get((name,int(target)))
        if row is None or row['baseline_verified']:return
        row['disposition']='new_destination_path' if row['name'] in NEW_PATHS else 'existing_destination_verified'
        row['evidence'].append(dict(report=path.relative_to(ROOT).as_posix(),context=context,cases=evidence))
    for folder in FOLDERS:
        for path in (OUT/folder).glob('*/report.json'):
            report=json.loads(path.read_bytes())
            pins[path.relative_to(ROOT).as_posix()]=hashlib.sha256(path.read_bytes()).hexdigest()
            for target,evidence in report['verified'].items():
                credit(report['character'],target,path,report.get('context','see report'),evidence)
    intro=list((OUT/'final/intro-choices').glob('*/report.json'))
    intro.extend((OUT/'intro-chords').glob('*/report.json'))
    intro.extend((OUT/'intro-chords-fixed').glob('*/report.json'))
    intro.append(OUT/'final/peacock-intro-buttons/report.json')
    for path in intro:
        if not path.exists():continue
        report=json.loads(path.read_bytes())
        pins[path.relative_to(ROOT).as_posix()]=hashlib.sha256(path.read_bytes()).hexdigest()
        for result in report['results']:
            if result['status']=='matched' and result['original_command_seen'] and not result['first'] and not result['rollback']:
                credit(report['character'],result['command'],path,'held round-intro choice',
                       [dict(case=result['id'],checked=result['checked'])])
    # Explicitly prepared inactive bodies remain outside gameplay credit.
    audit_path=OUT/'original-producer-audit.json'
    diagnostic_count=0
    if audit_path.exists():
        audit=json.loads(audit_path.read_bytes())
        audited={(r['character'],t) for r in audit['records'] for t in r['targets']}
        pins[audit_path.relative_to(ROOT).as_posix()]=hashlib.sha256(audit_path.read_bytes()).hexdigest()
        diagnostics=((OUT/'foundation-inactive-body-team/report.json',False),
                     (OUT/'foundation-inactive-dhc-typed/report.json',True),
                     (OUT/'final-inactive-bodies/report.json',False),
                     (OUT/'final-inactive-dhc/report.json',True))
        for path,is_dhc in diagnostics:
            if not path.exists():continue
            diagnostic=json.loads(path.read_bytes());grouped={}
            by_id={c['id']:c for c in diagnostic.get('cases',[]) if isinstance(c,dict)}
            for result in diagnostic['results']:
                if not is_dhc:
                    accepted=result['body_matches'];key=(result['character'],result['target'])
                else:
                    case=by_id[result['id']];key=(case['character'],case['target'])
                    accepted=result['status']=='matched' and result.get('original',{}).get('selection',{}).get('command')==case['target']
                if accepted and key in audited:grouped.setdefault(key,[]).append(result['id'])
            pins[path.relative_to(ROOT).as_posix()]=hashlib.sha256(path.read_bytes()).hexdigest()
            for key,cases in grouped.items():
                if len(cases)<(4 if is_dhc else 2):continue
                row=ledger[key]
                if row['disposition']!='unverified':continue
                row.setdefault('prepared_body_evidence',[]).append(dict(report=path.relative_to(ROOT).as_posix(),
                    cases=cases,scope='Explicit prepared state; no legal-entry or new-implementation credit'))
        diagnostic_count=sum(bool(r.get('prepared_body_evidence')) for r in ledger.values())
    entry_audit=OUT/'final-entry-proof/report.json'
    blocker_count=0
    if entry_audit.exists():
        proof=json.loads(entry_audit.read_bytes())
        assert proof['legal_positive_entries']==proof['new_implementations']==0
        pins[entry_audit.relative_to(ROOT).as_posix()]=hashlib.sha256(entry_audit.read_bytes()).hexdigest()
        for group in proof['groups']:
            for target in group['targets']:
                row=ledger[(group['character'],target)]
                if row['disposition']!='unverified':continue
                row['entry_prerequisite_evidence']=dict(report=entry_audit.relative_to(ROOT).as_posix(),
                    kind=group['kind'],finding=group['conclusion'],legal_entry_credit=False)
        blocker_count=sum('entry_prerequisite_evidence' in row for row in ledger.values())
    classify_inactive_original(ledger.values())
    summary=summarize(list(ledger.values()))
    counts=Counter(summary['counts'])
    remaining=[r for r in ledger.values() if r['disposition']=='unverified']
    report=dict(updated=datetime.now(timezone.utc).isoformat(),
        phase='destination inventory accounted; full-character acceptance open' if not remaining else 'implementation in progress',
        scope='Bounded destination evidence; not proof of every incoming link or full-character acceptance',
        **summary,
        newly_implemented_since_290=counts['new_destination_path'],
        existing_verified_since_290=counts['existing_destination_verified'],
        prepared_bodies_with_separate_evidence=diagnostic_count,
        audited_original_entry_blockers=blocker_count,
        remaining_with_prepared_body_evidence=sum(bool(r.get('prepared_body_evidence')) for r in remaining),
        remaining_without_prepared_body_evidence=sum(not r.get('prepared_body_evidence') for r in remaining),
        remaining_with_audited_original_entry_blockers=sum('entry_prerequisite_evidence' in r for r in remaining),
        inactive_classification='Fourteen original-inactive entries are excluded from missing work and from qualifying gameplay/new-implementation credit. Prepared bodies match; original prerequisites block legal entry.',
        classification='New paths are actual normal-dispatch, crouching-block dispatcher, retained-reserve selector entries, the newly enabled Raging Dragon capture chain, the two aggregate-button intro branches, and Fortune\'s stage-button-lock recall exception. Other existing destinations may include correctness fixes; they are not claimed as newly written moves.',
        remaining_by_route=dict(Counter(r['route'] for r in remaining)),
        by_character={name:summarize([r for r in ledger.values() if r['character']==name])
                      for name in sorted({r['character'] for r in ledger.values()})},
        reports_sha256=pins,destinations=list(ledger.values()))
    path=OUT/'progress-ledger.json';path.write_text(json.dumps(report,indent=2)+'\n')
    checkpoint={k:v for k,v in report.items() if k!='destinations'}
    checkpoint['ledger']=path.relative_to(ROOT).as_posix()
    checkpoint['ledger_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    (ROOT/'docs/checkpoints/destination-completion-progress.json').write_text(json.dumps(checkpoint,indent=2)+'\n')
    (ROOT/'docs/roster-destination-completion-progress.md').write_text(
        '# Destination implementation progress\n\n'
        f'**{report["accounted"]} of {len(ledger)} residual destinations are accounted for**: '
        f'**{report["confirmed"]} active destinations have qualifying evidence**, '
        f'**{counts["inactive_original"]} are inactive in the supplied original**, and '
        f'**{counts["unverified"]} remain unresolved/missing in this inventory**. '
        f'The historical checkpoint remains 290; this pass adds **{counts["new_destination_path"]} newly implemented destination paths** '
        f'and verifies **{counts["existing_destination_verified"]} additional existing destinations**. '
        'Full-character acceptance remains open.\n\n'
        f'The separate inactive category contains **{diagnostic_count} matching prepared-body diagnostics** and '
        f'**{blocker_count} audited original entry blockers**. '
        'These explicit injections are separate from legal gameplay evidence and add zero to the new-implementation count. '
        '[Original prerequisite audit](original-inactive-destinations.md).\n\n'
        'New paths are the authored normal dispatchers, crouching-block dispatchers, retained-reserve selection branches, Raging Dragon capture chain, two aggregate-button intro branches and Fortune\'s stage-button-lock recall exception. '
        'Other existing destinations include fixes to immediate rescans, held variants, collision eligibility, '
        'and move-entry state; these are not counted as newly written moves.\n\n'
        'Combat traces start from neutral. Recovery, team selectors, grounded assists, and round-intro choices '
        'use their separately recorded prepared contexts. Reports pin the binary actually checked; the '
        'combined ledger is a working inventory across those reports. It is not final acceptance of the latest build.\n\n'
        '[Per-destination evidence](../build/destination-completion/progress-ledger.json) · '
        '[Checkpoint and report hashes](checkpoints/destination-completion-progress.json) · '
        '[Historical 290 checkpoint](roster-destination-implementation.md)\n\n'
        'The fourteen are explicitly classified `inactive_original`, not missing implementations or newly verified legal routes. '
        '[Current remaining character work](character-completion-audit.md) separates the closed destination inventory from wider acceptance. Latest build, integration and rollback '
        'results are recorded separately in the [linked test repair report](linked-test-failures.md); '
        'passing those checks does not add destination implementation credit.\n',encoding='utf-8')
    print({k:v for k,v in checkpoint.items() if k not in ('reports_sha256','classification','scope','by_character')})


if __name__=='__main__':main()
