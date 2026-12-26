"""Recompute strict Marie acceptance grades and verify the private evidence bytes."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import marie_bunny_solo as solo
import marie_bunny_team as team


def read(path):return json.loads(path.read_bytes())


def verify(base):
    frozen=read(base/'freeze.json')
    for name,expected in frozen['raw_inputs'].items():
        if team.sha(base/name)!=expected:raise ValueError('Changed frozen raw input '+name)
    normalized={name:hashlib.sha256((base/'snapshot'/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()
                for name in frozen['normalized_sources']}
    aggregate=hashlib.sha256(''.join(f'{name}:{value}\n' for name,value in sorted(normalized.items())).encode()).hexdigest()
    if normalized!=frozen['normalized_sources'] or aggregate!=frozen['source_aggregate']:raise ValueError('Changed C61 source identity')
    team.verify_host_pins(base/'observer-pins.json',base/'marie-bunny-team-test.exe')
    team.verify_host_pins(base/'rng-observer-pins.json',base/'marie-bunny-team-rng.exe')
    native=[read(base/name/'original.json') for name in ('native-class-final','solo-class-final','contact-final')]
    settings=SimpleNamespace(fast=True,exe=team.ROOT.parent/'steamapps/common/Skullgirls/SkullGirls.exe',
        data=team.ROOT/'runtime/data02',modules=team.ROOT/'output/native-compare-deps')
    dependencies=team.runner.dependencies(settings,base/'skullgirls-foit-dump.exe')
    for panel in native:
        current=dict(dependencies)
        for name in panel['sources']:
            if name not in current:
                path=team.ROOT/'scripts'/name
                if not path.is_file():raise ValueError('Unknown original fixture dependency '+name)
                current[name]=team.sha(path)
        if current!=panel['sources']:raise ValueError('Changed original fixture executable, assets or dependency')
    team.validate(native[0],native[0]['sources'])
    solo.validate(native[1],native[1]['sources'])
    heavy=native[2]
    if [(r['player'],r['right'],r['opponent'],r['strength']) for r in heavy['results']]!=[
        (p,r,o,2) for p in (1,2) for r in (False,True) for o in ('marie','filia')]:raise ValueError('Incomplete heavy control matrix')
    if not all(r['status']=='confirmed' and r['confirmed'] and solo.positive(r) for r in heavy['results']):raise ValueError('Heavy control not confirmed')
    summary={};files=[]
    for source,kind,folder,filename in (
        (native[0],'tag','tag-class-final','comparison.json'),
        (native[0],'tag','tag-rng-final','comparison.json'),
        (native[1],'solo','solo-class-final','comparison.json'),
        (native[1],'solo','solo-rng-final','comparison.json'),
        (native[2],'solo','contact-final','marie-bunny-team-test.json'),
        (native[2],'solo','contact-final','marie-bunny-team-rng.json')):
        comparison=read(base/folder/filename)
        log=base/folder/('host.log' if filename=='comparison.json' else filename.replace('.json','.log'))
        controls={r['id']:dict(keys=team.keys(r['strength'])) for r in source['results']}
        host=team.read_host(log.read_text(),controls);results=[]
        for original in source['results']:
            actual=host[original['id']];grade=team.comparison(original,actual)
            if kind=='solo':
                final=actual['rows'][-1]
                positive=all(v['active']==0 for v in actual['rows']) and final['move']==21 and not final['count']
                grade['host_positive']=positive
                grade['status']=(original['status'] if original['status']!='confirmed' else 'different' if
                    grade['physics_differences'] or grade['animation_differences'] or actual['rollback_differences'] or not positive else 'matched')
            results.append(grade)
        if comparison['results']!=results or comparison['counts']!=Counter(v['status'] for v in results):raise ValueError('Changed stored grade '+folder+'/'+filename)
        if comparison['host_log_sha256']!=team.sha(log):raise ValueError('Changed host log '+str(log))
        original_sha=comparison.get('original_sha256',comparison.get('native_sha256'))
        if original_sha!=team.sha(base/folder/'original.json'):raise ValueError('Changed original bank identity')
        binary=base/('marie-bunny-team-rng.exe' if '-rng' in folder or '-rng' in filename else 'marie-bunny-team-test.exe')
        if comparison['host_sha256']!=team.sha(binary):raise ValueError('Changed observer identity')
        summary[folder+'/'+filename]=dict(counts=comparison['counts'],
            ordinary_ticks=sum(r['ordinary_ticks'] for r in results),restored_ticks=sum(r['restored_ticks'] for r in results),
            child_observations=sum(r['child_observations'] for r in results),
            physics_differences=sum(r['physics_differences'] for r in results),
            animation_differences=sum(r['animation_differences'] for r in results),
            rollback_differences=sum(r['rollback_differences'] for r in results))
        files += [base/folder/filename,log,base/folder/'original.json']
    return summary,files


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--base',type=Path,default=team.ROOT/'build/marie-accept-c61')
    cli.add_argument('--seal',action='store_true')
    args=cli.parse_args();summary,files=verify(args.base)
    manifest=args.base/'final-manifest.json'
    if args.seal:
        files += [args.base/name for name in ('freeze.json','observer-pins.json','rng-observer-pins.json',
            'native-class-final/original.json','coverage-final/move-coverage.json','coverage-final/acceptance-queue.jsonl',
            'contact-context-tag.json','contact-context-host.log','contact-context-host-details.log',
            'context-compile.rsp','context-link.rsp','marie-bunny-contact-context.exe','support/marie_bunny_contact_context.obj',
            'candidate-rng/snapshot/tests/marie_bunny_contact_context_test.cpp')]
        files += [team.ROOT/'scripts'/name for name in ('marie_bunny_team.py','marie_bunny_solo.py','marie_bunny_contact.py',
            'marie_bunny_contact_context.py','marie_bunny_seal.py','marie_bunny_verify.py','marie_move_coverage.py')]
        files += [team.ROOT/name for name in ('tests/marie_bunny_team_test.cpp','tests/marie_bunny_contact_context_test.cpp',
            'tests/test_marie_bunny_evidence.py','docs/marie-bunny-team.md','patches/marie-bunny-shared-rng.patch')]
        payload=dict(schema=1,source_aggregate=read(args.base/'freeze.json')['source_aggregate'],summary=summary,
                     files={p.resolve().relative_to(team.ROOT).as_posix():team.sha(p) for p in files})
        manifest.write_text(json.dumps(payload,indent=2)+'\n',encoding='utf-8')
    saved=read(manifest)
    if saved['summary']!=summary:raise ValueError('Changed final acceptance summary')
    for name,expected in saved['files'].items():
        if team.sha(team.ROOT/name)!=expected:raise ValueError('Changed final evidence '+name)
    print(json.dumps(summary,separators=(',',':')))
    print('Verified',len(saved['files']),'final evidence files; manifest',team.sha(manifest))


if __name__=='__main__':main()
