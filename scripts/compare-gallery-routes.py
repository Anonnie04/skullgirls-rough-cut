#!/usr/bin/env python3
"""Compare the Troll Gallery-unlock writer with 005AFB60's original branch.

Executes 005B1D27..005B2443. Save lookup/write, formatting, allocation/free,
cookie and achievement services are supplied. Native branches, exact string
tests, character iteration and notification-slot selection execute unchanged.
This compares a component, not the complete manager or notification renderer.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,itertools,json,shlex,subprocess,sys

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--exe',type=Path,required=True);ap.add_argument('--test',type=Path,required=True)
    ap.add_argument('--module-dir',type=Path);ap.add_argument('--report',type=Path,required=True)
    args=ap.parse_args()
    if args.module_dir:sys.path.insert(0,str(args.module_dir))
    spec=importlib.util.spec_from_file_location('compare_gallery',Path(__file__).with_name('compare-gallery.py'))
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    from unicorn import UC_HOOK_CODE
    native=mod.NativeGallery(args.exe);uc=native.uc;writes={};done=False
    def write(machine,address,size,data):
        sp=uc.reg_read(native.esp);key=native.string(native.word(sp+4));value=native.string(native.word(sp+8))
        writes[key]=value;native.records[key]=value;native.ret(pop=8)
    def boundary(machine,address,size,data):
        nonlocal done
        done=True;uc.emu_stop()
    def lookup(machine,address,size,data):
        sp=uc.reg_read(native.esp);dest=native.word(sp+4);key=native.string(native.word(sp+8));node=0x2180000
        if key in native.records:
            node=native.allocate(0x50);native.set_string(node+0x10,key);native.set_string(node+0x28,native.records[key])
        native.put(dest,node);native.put(dest+4,0);native.put(dest+8,node);native.ret(dest,8)
    uc.hook_add(UC_HOOK_CODE,write,begin=0x45da50,end=0x45da50)
    uc.hook_add(UC_HOOK_CODE,lookup,begin=0x45f870,end=0x45f870)
    uc.hook_add(UC_HOOK_CODE,boundary,begin=0x5b2443,end=0x5b2443)
    expected=[];inputs=[];labels=[]
    for available,story,gallery,occupied,count,existing in itertools.product((0,1),('','C','c','I'),('','C','I'),(0,1),(0,1,14,18),('','C','I')):
        characters=mod.CHARACTERS[:count]
        records={f'Gallery{c}{suffix}':existing for c in characters for suffix in ('_Arcade','_Story')}
        records.update(StoryTroll=story,GalleryTroll=gallery)
        notices=['AlreadyPending' if occupied else '','SecondPending']
        native.heap=0x3000000;writes={};done=False;native.records=dict(records)
        f=native.frame;m=native.manager;uc.mem_write(f-0x10000,bytes(0x20000));uc.mem_write(m,bytes(0x1000));uc.mem_write(0,bytes(4))
        native.set_string(m+0x134,notices[0]);native.set_string(m+0x14c,notices[1])
        native.put(f-0x170,m);uc.mem_write(0xc5ea54,bytes([available]))
        native.put(0x842b38,0x2180000);uc.mem_write(0x218000d,b'\1')
        base=native.allocate(max(1,count)*160);native.put(0xc5ec00,base);native.put(0xc5ec04,base+count*160)
        for i,c in enumerate(characters):native.set_string(base+i*160+0x38,c)
        uc.reg_write(native.ebp,f);uc.reg_write(native.esp,f-0x2000)
        uc.emu_start(0x5b1d27,0x2000000,count=1000000)
        assert done,(available,story,gallery,occupied,count,existing,hex(uc.reg_read(native.eip)))
        expected.append(dict(writes=dict(writes),notifications=[native.string(m+0x134),native.string(m+0x14c)]))
        tokens=['G',str(available),str(count),*[json.dumps(c) for c in characters],str(len(records))]
        for k,v in records.items():tokens.extend((json.dumps(k),json.dumps(v)))
        tokens.extend(json.dumps(n) for n in notices);inputs.append(' '.join(tokens))
        labels.append(dict(available=available,story=story,gallery=gallery,occupied=occupied,characters=count,existing=existing))
    run=subprocess.run([str(args.test),'--probe'],input='\n'.join(inputs)+'\n',text=True,capture_output=True,check=True)
    actual=[]
    for line in run.stdout.splitlines():
        tokens=shlex.split(line);count=int(tokens[0]);assert len(tokens)==1+count*2+2
        actual.append(dict(writes=dict(zip(tokens[1:1+count*2:2],tokens[2:1+count*2:2])),notifications=tokens[-2:]))
    assert len(actual)==len(expected)
    failures=[dict(input=label,original=e,host=a) for label,e,a in zip(labels,expected,actual) if e!=a]
    root=Path(__file__).resolve().parents[1]
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    report=dict(scope=__doc__,original_sha256=mod.DIGEST,test_sha256=sha(args.test),cases=len(expected),mismatches=len(failures),failures=failures,
        source_sha256={p:sha(root/p) for p in ('src/original_progress.hpp','tests/original_progress_test.cpp','scripts/compare-gallery-routes.py','scripts/compare-gallery.py')})
    args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f'{len(expected)} Gallery full-unlock comparisons; {len(failures)} mismatches')
    return bool(failures)
if __name__=='__main__':raise SystemExit(main())
