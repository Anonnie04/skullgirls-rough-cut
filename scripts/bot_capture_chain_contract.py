"""Compare a bot-discovered capture chain with the original x86 functions.

The input-only fixture enters s.HK, lands, and buffers Bite before Stand.
The adapter below supplies only the existing native actor queue for Bite;
the original contact, catch selector, scripts, attachment and release run.
"""
import argparse
import hashlib
import importlib
import json
from pathlib import Path
import roster_native
import roster_mixed_opponents
from filia_reference import _Throw
from roster_special_capture import _pointer
from roster_fast import FastRosterReference
from original_ai_contract import EXE, SHA

ROOT=Path(__file__).resolve().parents[1]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--binary',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();a.binary=a.binary.resolve();a.out.mkdir(parents=True,exist_ok=True)
    assert hashlib.sha256(EXE.read_bytes()).hexdigest()==SHA
    roster_native.install();r=importlib.import_module('compare-roster')
    oracle=FastRosterReference(EXE,ROOT/'build/roster-current-release/skullgirls-foit-dump.exe',
                              ROOT/'runtime/data02',ROOT/'output/native-compare-deps')
    r.configure(oracle);r.extensions.configure(oracle);r.spawns.configure(oracle)
    for adapter in r.SCENE_FIXES:adapter.configure(oracle)
    roster_mixed_opponents.configure(oracle)
    ordinary=oracle.collision.capture;captures=[]

    def capture(source,target,hits,side):
        before=source.current
        if source.tables.arguments[2]=='umbrella' and source.current==226:
            assert not source.holding and not target.holding
            assert _pointer(source,0x338)==target.actor and _pointer(target,0x334)==source.actor
            _Throw(oracle.collision,source,target,hits,side)
            assert source.current==227 and target.current==target.tables.throw_stun
        else:ordinary(source,target,hits,side)
        captures.append(dict(side=side,source=before,successor=source.current))

    oracle.collision.capture=capture
    cases=[];original={};capture_log={}
    for player in (1,2):
        for right in (False,True):
            side=player-1;owner_right=right if player==1 else not right
            frames=[[0,0] for _ in range(360)];frames[6][side]=512
            for tick,keys in enumerate((4,6 if owner_right else 5,18 if owner_right else 17),97):frames[tick][side]=keys
            case=dict(id=f'umbrella.recovery-bite.p{player}.{int(right)}',character='umbrella',opponent='robofortune',
                      player=player,facing_right=right,x=1500 if right else 2250,gap=180,meter=[500,500],
                      frames=frames,expected_move=227,intent='move',category='close')
            captures.clear();rows=list(oracle.run_case(case))
            assert [c['source'] for c in captures]==[143,226],captures
            original[case['id']]=rows;capture_log[case['id']]=captures.copy();cases.append(case)
    host=r.host(a.binary,ROOT/'runtime/data02',cases,False)
    restored=r.host(a.binary,ROOT/'runtime/data02',cases,True)
    (a.out/'inputs.jsonl').write_text(''.join(json.dumps(c)+'\n' for c in cases),encoding='utf-8')
    (a.out/'original.json').write_text(json.dumps(original),encoding='utf-8')
    (a.out/'host.json').write_text(json.dumps(host),encoding='utf-8')
    # Compare every published gameplay field using the existing comparator's
    # numerical tolerances, and retain any difference rather than grading a
    # terminal recovery alone as native parity.
    results=[]
    for c in cases:
        result=r.compare(c,host[c['id']],restored[c['id']],original[c['id']],None)
        results.append(result);print(c['id'],result.get('status'),result.get('reason'),flush=True)
    report=dict(original_sha256=SHA,binary=str(a.binary),binary_sha256=hashlib.sha256(a.binary.read_bytes()).hexdigest(),
                script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                functions=['004A0F82','004977B0','004985C0','00499980','004978C0','00497850'],
                captures=capture_log,results=results)
    (a.out/'report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    return int(any(row['status']!='matched' for row in results))


if __name__=='__main__':raise SystemExit(main())
