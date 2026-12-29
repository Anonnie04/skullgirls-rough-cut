"""Compare replay setup serialization with the supplied original executable.

Executes 005C01C0 at 005C0A7E..005C10B5: version, stage, clock, ordered
teams, colors, assist-header ordinals, voice directives and signed RNG words.
Formatting, buffered writes, version lookup, character-validity and resolved
voice-choice services are supplied. Offline mode is used; online name escaping,
file opening and the original setup parser are outside this comparison.
The host reads the native output then serializes its interpreted metadata.
"""
import argparse,hashlib,importlib.util,json,random,re,struct,subprocess,sys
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
    from unicorn.x86_const import UC_X86_REG_ESI
    version=0x2210000;stage=0x2220000;characters=0x2230000
    names=('Filia','Cerebella','Peacock','Parasoul','MsFortune','Painwheel','Valentine','Double','Squigly','BigBand','Fukua','Eliza','Beowulf','RoboFortune','Annie','Umbrella','BlackDahlia','Marie')
    uc.mem_write(version,b'replay-reference-version\0')
    for i,name in enumerate(names):n.set_string(characters+i*160+0x38,name)
    n.put(0xc5ec00,characters);n.put(0xc5ec04,characters+len(names)*160)
    def cstring(a):return bytes(uc.mem_read(a,4096)).split(b'\0',1)[0].decode('utf-8')
    def hook(machine,address,size,data):
        sp=uc.reg_read(n.esp)
        if address==0x5133d0:n.ret(version)
        elif address==0x44ea50:n.ret(1)
        elif address==0x57bd80:
            value=uc.mem_read(n.word(sp+4)+0x1c,1)[0];n.ret(0xffffffff if value==129 else 1 if value==1 else 0,8)
        elif address in (0x45ce50,0x46bea0):
            fmt=cstring(n.word(sp+12));offset=16;values=[]
            for kind in re.findall(r'%([sd])',fmt):
                value=n.word(sp+offset);offset+=4
                values.append(cstring(value) if kind=='s' else value-(0x100000000 if value&0x80000000 else 0))
            result=(fmt%tuple(values)).encode('utf-8');assert len(result)<n.word(sp+8)
            uc.mem_write(n.word(sp+4),result+b'\0');n.ret(len(result))
        else:native.boundary=address;uc.emu_stop()
    for a in (0x5133d0,0x44ea50,0x57bd80,0x45ce50,0x46bea0,0x5c10b5):uc.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
    rng=random.Random(0x5c01c0);cases=[]
    for character in range(18):
        for left in (1,2,3):
            for right in (1,2,3):
                for variant in range(3):
                    native.boundary=None;f=n.frame;m=n.manager;stream=f-0x394
                    uc.mem_write(f-0x10000,bytes(0x20000));uc.mem_write(m,bytes(0x5000));uc.mem_write(0xc5ec0c,bytes(6*32))
                    n.put(f-0x36c,m);n.put(m+0x2370,stage);n.put(m+0x237c,0);n.set_string(stage,('Streets','GrandCathedral','Stage_Name_Long_SSO')[variant])
                    n.put(m+0x25cc,variant+1);n.put(m+0x4c4,(-1,0,99)[variant]);n.put(m+0x174,0)
                    for side,count in enumerate((left,right)):
                        order=list(range(3));rng.shuffle(order)
                        for slot in range(3):
                            native_slot=side*3+order[slot];n.put(m+0x1b4+(side*3+slot)*4,native_slot)
                            base=0xc5ec0c+native_slot*32
                            if slot<count:
                                n.put(base,8);n.put(base+8,(character+side*7+slot)%18);n.put(base+0x10,1+(slot*17+character)%64)
                                n.put(base+0x14,(-1,0,17)[(slot+variant)%3]);uc.mem_write(base+0x1c,bytes([(1,128,129)[(slot+variant)%3]]))
                    n.put(m+0x400,(0,0x80000000,0xffffffff)[variant]);n.put(m+0x404,rng.randrange(2**32))
                    n.put(stream,1);n.put(stream+4,native.buffer);n.put(stream+8,native.buffer);n.put(stream+12,native.buffer+0x10000)
                    uc.reg_write(n.ebp,f);uc.reg_write(n.esp,f-0x2000);uc.reg_write(UC_X86_REG_ESI,m)
                    try:uc.emu_start(0x5c0a7e,0x2000000,count=1000000)
                    except Exception as e:raise RuntimeError(f'Native setup at {uc.reg_read(n.eip):08X}: {e}') from e
                    assert native.boundary==0x5c10b5,hex(uc.reg_read(n.eip))
                    text=bytes(uc.mem_read(native.buffer,n.word(stream+8)-native.buffer))
                    cases.append((dict(character=names[character],teams=[left,right],variant=variant),text))
    process=subprocess.run([str(args.test.resolve()),'--setup-protocol'],input='\n'.join(text.hex() for _,text in cases)+'\n',text=True,capture_output=True,check=True)
    output=process.stdout.splitlines();assert len(output)==len(cases)
    failures=[]
    for (fixture,expected),actual in zip(cases,output):
        actual=bytes.fromhex(actual)
        if actual!=expected:failures.append(dict(fixture=fixture,native=expected.decode(),host=actual.decode()))
    files=('src/replay_file.hpp','src/encounter.hpp','tests/original_replay_test.cpp','scripts/compare-replay-setup.py','scripts/compare-replay.py','scripts/compare-gallery.py')
    report=dict(scope=__doc__,original_sha256=native.digest,test_sha256=hashlib.sha256(args.test.read_bytes()).hexdigest(),
        cases=len(cases),mismatches=len(failures),failures=failures[:10],
        source_sha256={path:hashlib.sha256((ROOT/path).read_bytes()).hexdigest() for path in files})
    args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(len(cases),'native setup comparisons;',len(failures),'mismatches')
    if failures:raise SystemExit(1)
if __name__=='__main__':main()
