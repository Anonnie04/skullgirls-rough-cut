"""Compare replay input selection and takeover with the supplied original.

005BF6C0 executes entry-to-return, including 005BEEC0 and packet cleanup.
The diagnostic-state string producer and display are supplied; allocator/free
and cookie helpers are supplied by the common fixture. Native output packets,
RNG states, cursor, takeover clock and diagnostic requests are compared.
Simulation, checkpoint capture/restore and the menu remain outside this check.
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
    diagnostics=[]
    def hook(machine,address,size,data):
        if address==0x53ade0:
            dest=uc.reg_read(n.ecx);n.set_string(dest,'replay-check');n.ret(dest)
        else:diagnostics.append(1);n.ret()
    for a in (0x53ade0,0x531690):uc.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
    rng=random.Random(0x5bf6c0);cases=[];vector=0x2220000;outputs=(0x2240000,0x2241000);live_at=0x2242000
    def put_packet(base,packet):
        native.invoke(0x57b1f0);uc.mem_write(base,bytes(uc.mem_read(native.state,28)))
        uc.mem_write(base,bytes([packet[0]]));uc.mem_write(base+3,bytes(packet[1:]))
    def get_packet(base):return [uc.mem_read(base,1)[0],*uc.mem_read(base+3,15)]
    def add(enabled,offline,simulation_frame,cursor,has_takeover,ticks,side,count):
        packets=[[rng.randrange(10),*[rng.choice((0,1,3,4)) for _ in range(15)]] for _ in range(2*count+1)]
        seeds=[rng.randrange(2**32) for _ in range(2*count+2)]
        # Initialize packet constructors before the manager: the common helper
        # uses native.state as its constructor scratch object.
        for base in outputs:put_packet(base,[9,*([4]*15)])
        put_packet(live_at,packets[-1])
        records=[]
        for index in range(count):
            for player in range(2):put_packet(vector+index*84+player*28,packets[index*2+player])
            n.put(vector+index*84+76,seeds[index*2]);n.put(vector+index*84+80,seeds[index*2+1])
            records.extend([*packets[index*2],*packets[index*2+1],*seeds[index*2:index*2+2]])
        m=native.state;uc.mem_write(m,bytes(0x5000));uc.mem_write(0,bytes(4));diagnostics.clear()
        uc.mem_write(0xc5ea3f,bytes([enabled]));n.put(0x844fb8,1);n.put(m+0x174,0 if offline else 1)
        n.put(m+0x408,cursor);n.put(m+0x3bc,simulation_frame);n.put(m+0x4bc,has_takeover);n.put(m+0x434,ticks);uc.mem_write(m+0x438,bytes([side]))
        n.put(m+0x4cc,vector);n.put(m+0x4d0,vector+count*84);n.put(0xc5efe4,seeds[-2]);n.put(0xc5ef08,seeds[-1])
        native.invoke(0x5bf6c0,(*outputs,live_at))
        signed=lambda x:x-(0x100000000 if x&0x80000000 else 0)
        expected=[uc.reg_read(n.eax)&255,signed(n.word(m+0x408)),signed(n.word(m+0x434)),n.word(0xc5efe4),n.word(0xc5ef08),len(diagnostics),*get_packet(outputs[0]),*get_packet(outputs[1])]
        line='T '+' '.join(map(str,[enabled,offline,simulation_frame,cursor,has_takeover,ticks,side,*seeds[-2:],count,*packets[-1],*records]));cases.append((line,expected))
    for enabled in (0,1):
        for offline in (0,1):
            for cursor in (-1,0,1,3):
                for simulation_frame in (1,2,4):
                    for count in (0,1,3):add(enabled,offline,simulation_frame,cursor,0,0,0,count)
    for offline in (0,1):
        for has_takeover in (0,1):
            for ticks in (-1,0,1,2,2159,2160,2161,2162,2231,2232):
                for side in (0,1):
                    for cursor in (0,1,3):add(1,offline,2,cursor,has_takeover,ticks,side,3)
    output=subprocess.run([str(args.test.resolve()),'--protocol'],input='\n'.join(line for line,_ in cases)+'\n',text=True,capture_output=True,check=True).stdout.splitlines()
    assert len(output)==len(cases);failures=[]
    for (line,expected),actual in zip(cases,output):
        actual=list(map(int,actual.split()))
        if actual!=expected:failures.append(dict(input=line,expected=expected,actual=actual))
    files=('src/original_replay_playback.hpp','src/original_replay_controls.hpp','src/original_replay.hpp','tests/original_replay_test.cpp','scripts/compare-replay-playback.py','scripts/compare-replay.py','scripts/compare-gallery.py')
    report=dict(scope=__doc__,original_sha256=native.digest,test_sha256=hashlib.sha256(args.test.read_bytes()).hexdigest(),cases=len(cases),mismatches=len(failures),failures=failures[:10],source_sha256={path:hashlib.sha256((ROOT/path).read_bytes()).hexdigest() for path in files})
    args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(len(cases),'native replay playback comparisons;',len(failures),'mismatches')
    if failures:raise SystemExit(1)
if __name__=='__main__':main()
