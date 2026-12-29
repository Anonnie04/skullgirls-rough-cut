"""Compare replay chooser navigation and presentation skipping with the original.

00593AD0 executes 00593BAA..00593CAA (or 00594A02 on no movement), after
initial preview setup and before any file lookup. This covers direction latch,
repeat count, acceleration and requested delta; discovery/preview/accept/cancel
are checked separately in the host UI test, not claimed native here.
005A53B0 runs entry-to-return in ordinary active replay context, including
005BEEC0. Other modes of that function are outside this comparison.
"""
import argparse,hashlib,importlib.util,json,subprocess,sys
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
    boundary=None
    def stop(machine,address,size,data):
        nonlocal boundary
        boundary=address;uc.emu_stop()
    for address in (0x593caa,0x594a02):uc.hook_add(UC_HOOK_CODE,stop,begin=address,end=address)
    signed=lambda x:x-(0x100000000 if x&0x80000000 else 0)
    cases=[]
    for previous in range(10):
        for held in (-1,0,1,24,25,26,27,118,119,120,121,124,125,2147483647):
            for direction in range(10):
                boundary=None;m=native.state;f=n.frame
                uc.mem_write(f-0x1000,bytes(0x2000));uc.mem_write(m,bytes(0x5000))
                uc.mem_write(native.buffer,bytes([direction]));n.put(f+12,native.buffer);n.put(f-0x49c,m)
                n.put(0xc6de68,previous);n.put(0xc6de6c,held);uc.mem_write(0xc6de1d,b'\0');uc.mem_write(m+0x522,bytes([previous!=8]));n.put(m+0x2a7c,-1)
                uc.reg_write(n.ebp,f);uc.reg_write(n.esp,f-0x2000)
                uc.emu_start(0x593baa,0x2000000,count=10000)
                assert boundary in (0x593caa,0x594a02),hex(uc.reg_read(n.eip))
                delta=signed(n.word(f-0x4ac)) if boundary==0x593caa else 0
                cases.append((f'S {previous} {held} {direction}',[n.word(0xc6de68),signed(n.word(0xc6de6c)),delta]))
    selection_cases=len(cases)
    for speed in range(5):
        for frame in range(132):
            m=native.state;uc.mem_write(m,bytes(0x5000));n.put(m+0x168,4)
            n.put(m+0x25c0,native.buffer);n.put(m+0x25c4,native.buffer+4);n.put(native.buffer,100)
            n.put(m+0x43c,speed);n.put(m+0x3bc,frame);n.put(m+0x408,0)
            uc.mem_write(0xc5ea3f,b'\1');n.put(0x844fb8,1)
            native.invoke(0x5a53b0)
            cases.append((f'F {speed} {frame}',[uc.reg_read(n.eax)&255]))
    output=subprocess.run([str(args.test.resolve()),'--protocol'],input='\n'.join(line for line,_ in cases)+'\n',text=True,capture_output=True,check=True).stdout.splitlines()
    assert len(output)==len(cases);failures=[]
    for (line,expected),actual in zip(cases,output):
        actual=list(map(int,actual.split()))
        if actual!=expected:failures.append(dict(input=line,expected=expected,actual=actual))
    sources=('src/original_replay_selection.hpp','src/replay_menu.inc','tests/original_replay_test.cpp','scripts/compare-replay-ui.py','scripts/compare-replay.py','scripts/compare-gallery.py')
    report=dict(scope=__doc__,original_sha256=native.digest,test_sha256=hashlib.sha256(args.test.read_bytes()).hexdigest(),cases=len(cases),groups={'selection':selection_cases,'presentation_skip':len(cases)-selection_cases},mismatches=len(failures),failures=failures[:10],source_sha256={path:hashlib.sha256((ROOT/path).read_bytes()).hexdigest() for path in sources})
    args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(len(cases),'native replay UI component comparisons;',len(failures),'mismatches')
    if failures:raise SystemExit(1)
if __name__=='__main__':main()
