"""Verify Marie's sealed C63 fixture-only correction and original positive controls."""
import argparse
import hashlib
import json
from pathlib import Path

import marie_default_native as native

ROOT=native.ROOT
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_bytes())


def verify(base):
    raw=read(base/'raw-inputs.json');links=read(base/'link-inputs.json');norm=read(base/'normalized-inputs.json')
    changed=[n for n,h in raw['files'].items() if sha(base/n)!=h]
    if changed!=['tests/marie_moves_test.cpp']:raise ValueError('Unexpected private source changes '+str(changed))
    for name,expected in links['files'].items():
        if sha(base/name)!=expected:raise ValueError('Changed copied link input '+name)
    for name,expected in norm['sources'].items():
        if hashlib.sha256((base/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()!=expected:raise ValueError('Changed C63 runtime source '+name)
    old=(ROOT/'build/roster-c63-source/tests/marie_moves_test.cpp').read_text()
    old_start='  m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};\n  auto& f=m.practice_players[0];auto& a=*f.marie;f.practice_x=facing?700:1000;m.practice_players[1].practice_x=facing?800:900;a.facing_right=facing;'
    new_start='  m.practice_starts={facing?700.f:1000.f,facing?800.f:900.f};\n  m.reset_practice();m.practice_presentation={};m.practice_keys_held={};m.practice_keys_previous={};\n  auto& f=m.practice_players[0];auto& a=*f.marie;a.facing_right=facing;'
    if old.count(old_start)!=1 or old.replace(old_start,new_start)!=(base/'tests/marie_moves_test.cpp').read_text():raise ValueError('Fixture patch changed an assertion or another test')
    baseline=read(ROOT/'build/roster-c63/pins.json')['executables']['marie-moves-test.exe']
    if sha(ROOT/'build/roster-c63/marie-moves-test.exe')!=baseline:raise ValueError('Changed sealed baseline executable')
    if 'Marie combat damage move=166 facing=0' not in (base/'sealed-baseline-default.log').read_text():raise ValueError('Missing reproduced baseline blocker')
    if 'Marie tests passed' not in (base/'default.log').read_text():raise ValueError('Complete default did not pass')
    if 'Fourteen Marie takeoff and crouch checks passed' not in (base/'takeoff.log').read_text():raise ValueError('Takeoff checks did not pass')
    pictures=list((base/'build/marie-check/preview').glob('*.png'))
    if sorted(p.stem for p in pictures)!=sorted(map(str,(21,112,126,130,163,168,190,192,209))):raise ValueError('Missing preview assertion output')
    for p in pictures:
        if p.read_bytes()[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError('Invalid preview output')
    controls=read(base/'native-controls.json');settings=argparse.Namespace(fast=True,
        exe=ROOT.parent/'steamapps/common/Skullgirls/SkullGirls.exe',data=ROOT/'runtime/data02',modules=ROOT/'output/native-compare-deps')
    deps={**native.runner.dependencies(settings,ROOT/'build/roster-c63/skullgirls-foit-dump.exe','marie'),
          Path(native.__file__).name:sha(Path(native.__file__))}
    if deps!=controls['sources']:raise ValueError('Changed original control dependencies')
    if [(r['right'],r['move']) for r in controls['results']]!=[(r,m) for r in (True,False) for m in (166,167)]:raise ValueError('Incomplete original controls')
    for r in controls['results']:
        rows=r['rows']
        if r['status']!='confirmed' or r['reason'] or len(rows)!=620 or r['move'] not in r['selections']:raise ValueError('Original move not selected')
        if [v['tick'] for v in rows]!=list(range(620)) or rows[-1]['move']!=21 or rows[-1]['hits']!=3 or rows[-1]['p2_life']!=14540:raise ValueError('Original control lost contact/recovery')
    return pictures


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--base',type=Path,default=ROOT/'build/marie-default-c63')
    cli.add_argument('--seal',action='store_true')
    args=cli.parse_args();base=args.base;pictures=verify(base);manifest=base/'manifest.json'
    if args.seal:
        names=['raw-inputs.json','link-inputs.json','normalized-inputs.json','compile.rsp','link.rsp','marie-default.obj','marie-default.exe',
               'default.log','sealed-baseline-default.log','takeoff.log','preview.log','native-controls.json']
        paths=[base/n for n in names]+pictures
        paths += [base/n for n in read(base/'raw-inputs.json')['files']]
        paths += [base/n for n in read(base/'link-inputs.json')['files']]
        paths += [ROOT/n for n in ('patches/marie-default-starts-c63.patch','scripts/marie_default_native.py',
                                   'scripts/marie_default_verify.py','docs/marie-default-c63.md')]
        payload=dict(source_aggregate=read(base/'raw-inputs.json')['source_aggregate'],
            modified_source='tests/marie_moves_test.cpp',full_default='passed',preview_assertions=9,takeoff_checks=14,native_controls=4,native_ticks=2480,
            files={p.resolve().relative_to(ROOT).as_posix():sha(p) for p in paths})
        manifest.write_text(json.dumps(payload,indent=2)+'\n',encoding='utf-8')
    pinned=read(manifest)
    for name,expected in pinned['files'].items():
        if sha(ROOT/name)!=expected:raise ValueError('Changed sealed evidence '+name)
    print('Verified complete default, nine previews, fourteen takeoff checks, four original controls and',len(pinned['files']),'pinned files')
    print('Manifest',sha(manifest))


if __name__=='__main__':main()
