"""Compare replay name escaping with the supplied original executable.

005C01C0 calls 0057ACE0 with '#' -> byte 7; 00593AD0 uses byte 7 -> '#'.
Execute 0057ACE0 entry-to-return for those two one-byte replacement profiles.
The existing fixture supplies allocation/free and stack-cookie services;
native search, replacement and string operations execute. This is the replay
name component, not a port or acceptance of the generic string function.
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
    spec=importlib.util.spec_from_file_location('reference',ROOT/'scripts/compare-replay.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    native=module.NativeReplay(args.exe);n=native.n
    assert bytes(n.uc.mem_read(0x7e6174,1))==b'#' and bytes(n.uc.mem_read(0x7fa240,1))==b'\7'
    rng=random.Random(0x57ace0);cases=[];seen=set()
    for writing in (False,True):
        for size in (*range(33),63,64,127,128,255,512):
            samples=['#'*size,'\7'*size,('#x'*size)[:size]]
            samples += [''.join(rng.choice('AZ09#\7 _.+') for _ in range(size)) for _ in range(5)]
            for value in samples:
                if (writing,value) in seen:continue
                seen.add((writing,value));n.heap=0x3000000
                n.set_string(native.state,value);n.set_string(n.stack+4,'#' if writing else '\7');n.set_string(n.stack+28,'\7' if writing else '#')
                native.invoke(0x57ace0);expected=n.string(native.state).encode()
                line=f'N {int(writing)} {len(value)} '+' '.join(str(v) for v in value.encode())
                cases.append((line,list(expected)))
    lines=subprocess.run([str(args.test.resolve()),'--protocol'],input='\n'.join(line for line,_ in cases)+'\n',text=True,capture_output=True,check=True).stdout.splitlines()
    assert len(lines)==len(cases);failures=[]
    for (line,expected),actual in zip(cases,lines):
        actual=list(map(int,actual.split()))
        if actual!=expected:failures.append(dict(input=line,expected=expected,actual=actual))
    files=('src/replay_file.hpp','tests/original_replay_test.cpp','scripts/compare-replay-names.py','scripts/compare-replay.py','scripts/compare-gallery.py')
    report=dict(scope=__doc__,original_sha256=native.digest,test_sha256=hashlib.sha256(args.test.read_bytes()).hexdigest(),cases=len(cases),mismatches=len(failures),failures=failures[:10],source_sha256={f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in files})
    args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(len(cases),'native replay name comparisons;',len(failures),'mismatches')
    if failures:raise SystemExit(1)
if __name__=='__main__':main()
