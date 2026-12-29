"""Compare replay control decisions with the supplied original executable.

005A39F0 executes entry-to-return. Checkpoint clearing, two HUD message
dispatches, allocation/free and cookie services are supplied. Native field
updates and service requests are compared; snapshot capture/restore, rendering
and the caller that consumes control actions are outside this component.
"""
import argparse,hashlib,importlib.util,json,random,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--exe',type=Path,required=True);p.add_argument('--test',type=Path,required=True)
    p.add_argument('--module-dir',type=Path);p.add_argument('--report',type=Path,required=True)
    args=p.parse_args()
    if args.module_dir:sys.path.insert(0,str(args.module_dir.resolve()))
    spec=importlib.util.spec_from_file_location('replay_reference',ROOT/'scripts/compare-replay.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    native=module.NativeReplay(args.exe);n=native.n;uc=n.uc
    from unicorn import UC_HOOK_CODE
    services=[]
    def hook(machine,address,size,data):
        sp=uc.reg_read(n.esp)
        if address==0x5be9f0:services.append(('clear',0));n.ret(pop=4)
        elif address==0x5d77b0:
            assert n.word(sp+4)==14;services.append(('hud',uc.mem_read(n.word(sp+8),1)[0]));n.ret(pop=8)
        else:
            assert n.word(sp+8)==14;services.append(('hud-broadcast',uc.mem_read(n.word(sp+12),1)[0]));n.ret(pop=12)
    for a in (0x5be9f0,0x5d77b0,0x5d77d0):uc.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
    byte_offsets={0:0x414,1:0x415,2:0x416,9:0x438}
    word_offsets={3:0x418,4:0x41c,5:0x420,6:0x424,7:0x430,8:0x434,10:0x43c,11:0x4bc}
    cases=[]
    def add(active,tick,present,state,direction,buttons):
        services.clear();m=native.state;uc.mem_write(m,bytes(0x5000));uc.mem_write(0,bytes(4))
        for i,offset in byte_offsets.items():uc.mem_write(m+offset,bytes([state[i]]))
        for i,offset in word_offsets.items():n.put(m+offset,state[i])
        n.put(m+0x168,4 if active else 3);n.put(m+0x3b0,7)
        packet=native.buffer;uc.mem_write(packet,bytes(28));uc.mem_write(packet,bytes([direction]));uc.mem_write(packet+3,bytes(buttons))
        native.invoke(0x5a39f0,(tick,packet if present else 0))
        observed=[0]*12
        for i,offset in byte_offsets.items():observed[i]=uc.mem_read(m+offset,1)[0]
        for i,offset in word_offsets.items():
            value=n.word(m+offset);observed[i]=value-(0x100000000 if value&0x80000000 else 0)
        hud=[v for k,v in services if k=='hud'];broadcast=[v for k,v in services if k=='hud-broadcast'];assert hud==broadcast
        observed.extend([int(('clear',0) in services),hud[0] if hud else -1])
        line='C '+' '.join(map(str,[active,tick,present,*state,direction,*buttons]));cases.append((line,observed))
    base=[0,0,0,-1,0,0,0,0,0,0,0,0]
    for active in (0,1):
        for tick in (0,1):
            for present in (0,1):
                for countdown in (-1,0,1,2,125):
                    for action in (0,1,2,3):
                        state=base.copy();state[3]=countdown;state[4]=action;add(active,tick,present,state,8,[4]*15)
    for has_takeover,ticks in ((0,0),(1,0),(1,1),(1,2232)):
        for direction in range(10):
            for slot in (0,1,2,3,4,5,14):
                for button in (0,1,3,4):
                    state=base.copy();state[8]=ticks;state[11]=has_takeover;buttons=[4]*15;buttons[slot]=button
                    add(1,1,1,state,direction,buttons)
    for hold in (0,1,53,54,55):
        for action in (0,1,2):
            state=base.copy();state[7]=hold;state[6]=action;state[11]=1;buttons=[4]*15;buttons[14]=3;add(1,0,1,state,8,buttons)
    rng=random.Random(0x5a39f0)
    for _ in range(500):
        state=[rng.randrange(2) for _ in range(3)]+[rng.randrange(-1,126),rng.randrange(4),rng.choice((0,3)),rng.randrange(3),rng.randrange(70),rng.choice((0,1,72,2232)),rng.randrange(2),rng.randrange(4),rng.randrange(2)]
        add(rng.randrange(2),rng.randrange(2),rng.randrange(2),state,rng.randrange(256),[rng.choice((0,1,3,4)) for _ in range(15)])
    output=subprocess.run([str(args.test.resolve()),'--protocol'],input='\n'.join(line for line,_ in cases)+'\n',text=True,capture_output=True,check=True).stdout.splitlines()
    assert len(output)==len(cases);failures=[]
    for (line,expected),actual in zip(cases,output):
        actual=list(map(int,actual.split()))
        if actual!=expected:failures.append(dict(input=line,expected=expected,actual=actual))
    files=('src/original_replay_controls.hpp','src/original_replay.hpp','tests/original_replay_test.cpp','scripts/compare-replay-controls.py','scripts/compare-replay.py','scripts/compare-gallery.py')
    report=dict(scope=__doc__,original_sha256=native.digest,test_sha256=hashlib.sha256(args.test.read_bytes()).hexdigest(),
        cases=len(cases),mismatches=len(failures),failures=failures[:10],source_sha256={path:hashlib.sha256((ROOT/path).read_bytes()).hexdigest() for path in files})
    args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(len(cases),'native replay control comparisons;',len(failures),'mismatches')
    if failures:raise SystemExit(1)
if __name__=='__main__':main()
