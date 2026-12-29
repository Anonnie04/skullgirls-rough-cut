#!/usr/bin/env python3
"""Compare Gallery control components with the pinned supplied executable.

00625EF0..00625F73 cursor arithmetic; 006276BC..006277ED image fit;
006200A1..0062034E pan/zoom with input/UI setters supplied; 00622060 viewed
writer entry-to-return with record storage, save and achievement services
supplied; 006203E0 BGM messages through audio-stop or return. Local navigation
repairs and viewed pages beyond 1024 are tested separately, never called parity.
"""
import argparse,hashlib,importlib.util,itertools,json,shlex,struct,subprocess,sys
from pathlib import Path

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--exe',type=Path,required=True);ap.add_argument('--test',type=Path,required=True)
    ap.add_argument('--module-dir',type=Path);ap.add_argument('--bgm-config',type=Path,required=True)
    ap.add_argument('--report',type=Path,required=True);args=ap.parse_args()
    if args.module_dir:sys.path.insert(0,str(args.module_dir))
    spec=importlib.util.spec_from_file_location('cg',Path(__file__).with_name('compare-gallery.py'))
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    from unicorn import UC_HOOK_CODE
    from unicorn.x86_const import UC_X86_REG_ESI,UC_X86_REG_EDI
    n=mod.NativeGallery(args.exe);uc=n.uc;stop=0x2000000;records={};nodes={};written={};viewed=0;audio=False
    def reset():
        n.heap=0x3000000;uc.mem_write(0,bytes(4));uc.mem_write(n.frame-0x10000,bytes(0x22000));uc.mem_write(n.manager,bytes(0x1000))
        n.put(n.stack,stop);uc.reg_write(n.esp,n.stack);uc.reg_write(n.ecx,n.manager);uc.reg_write(n.ebp,n.frame)
    def hook(machine,address,size,data):
        nonlocal viewed,audio
        sp=uc.reg_read(n.esp)
        if address in (0x625f73,0x6277ed,0x62034e):uc.emu_stop()
        elif address==0x481120:audio=True;uc.emu_stop()
        elif address==0x6223bc:viewed=n.word(uc.reg_read(n.ebp)-0x9c)
        elif address==0x461f90:n.ret()
        elif address==0x4586d0:n.ret(0x2120000)
        elif address==0x2000100:n.ret(pop=4)
        elif address==0x45f870:
            dest=n.word(sp+4);key=n.string(n.word(sp+8));node=nodes.get(key,0x2180000)
            n.put(dest,node);n.put(dest+4,0);n.put(dest+8,node);n.ret(dest,8)
        elif address==0x45e800:
            key=n.string(n.word(sp+4))
            if key not in nodes:
                node=n.allocate(0x50);n.set_string(node+0x10,key);n.set_string(node+0x28,'');nodes[key]=node
            written[key]=nodes[key]+0x28;n.ret(written[key],4)
        else:raise RuntimeError(hex(address))
    for a in (0x625f73,0x6277ed,0x62034e,0x481120,0x6223bc,0x461f90,0x4586d0,0x2000100,0x45f870,0x45e800):uc.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
    inputs=[];expected=[];labels=[];kinds=[]
    def add(kind,tokens,value,label):
        inputs.append(kind+' '+' '.join(str(t) for t in tokens));expected.append(value);labels.append(label);kinds.append(kind)
    def run(start,end=stop):
        try:uc.emu_start(start,end,count=2000000)
        except Exception as e:raise RuntimeError(f'{start:08x} stopped at {uc.reg_read(n.eip):08x}: {e}') from e
    def signed(v):return v if v<0x80000000 else v-0x100000000
    def putf(a,v):uc.mem_write(a,struct.pack('<f',v))
    def getf(a):return struct.unpack('<f',uc.mem_read(a,4))[0]
    for count,scroll in itertools.product((0,1,6,9,10,11,14,15,16,19,20,21,30,1111),(1,2,7)):
        if scroll>1+max(0,(count-15+4)//5):continue
        for cursor in range(min(max(count-(scroll-1)*5,1),15)):
            row=cursor//5+1
            for direction in 'lrud':
                allowed=cursor%5!=0 if direction=='l' else cursor%5!=4 if direction=='r' else row!=1 if direction=='u' else row!=3
                if not allowed:continue
                reset();n.put(n.stack+4,ord(direction));n.put(n.manager+0x48,cursor);n.put(n.manager+0x4c,row);n.put(n.manager+0x50,scroll)
                n.put(0xc60148,0x2200000);n.put(0xc6014c,0x2200000+count*168)
                run(0x625ef0);assert uc.reg_read(n.eip)==0x625f73
                add('N',(cursor,row,scroll,count,direction),[signed(uc.reg_read(UC_X86_REG_ESI)),n.word(n.manager+0x4c),scroll],dict(count=count,cursor=cursor,row=row,scroll=scroll,direction=direction))
    for w,h in itertools.product((1,64,634,635,720,1128,1128.9,1129,1280,2999,3000,4096,8192),(1,64,634,635,636,720,1080,2999,3000,4096)):
        reset();putf(0xc6d778,w);putf(0xc6d77c,h);n.put(n.frame-0x10,n.manager);uc.reg_write(n.esp,n.frame-0x2000)
        run(0x6276bc);assert uc.reg_read(n.eip)==0x6277ed
        add('F',(w,h),[getf(a) for a in (0xc6d778,0xc6d77c,0xc6d770,0xc6d774,0xc6d798,0xc6d79c,n.manager+0x8c)],dict(width=w,height=h))
    for w,h,base,maxzoom in ((100,50,100,3),(1000,600,1000,3),(2999,1799.4,1000,3),(799,479.4,1000,3),(4000,2000,1000,4)):
        for x,y,direction,zin,zout in itertools.product((-5000,0,97.141,5000),(-5000,0,360,5000),range(9),(0,1),(0,1)):
            reset();uc.reg_write(n.esp,n.frame-0x2000);uc.reg_write(UC_X86_REG_EDI,n.manager);uc.reg_write(UC_X86_REG_ESI,0)
            n.put(n.frame-0xb8,0x2130000);n.put(0x2130000,0x2131000);n.put(0x2131008,0x2000100);n.put(0x2131010,0x2000100)
            uc.mem_write(n.manager+0xd0,bytes([direction!=8]));uc.mem_write(n.frame-0xb1,bytes([direction]));uc.mem_write(0x2120000,bytes([10])*32)
            uc.mem_write(0x2120008,bytes([0 if zin else 10]));uc.mem_write(0x2120005,bytes([0 if zout else 10]))
            for a,v in ((0xc6d778,w),(0xc6d77c,h),(0xc6d770,x),(0xc6d774,y),(0xc6d798,base),(n.manager+0x8c,maxzoom)):putf(a,v)
            run(0x6200a1);assert uc.reg_read(n.eip)==0x62034e
            add('P',(w,h,x,y,base,maxzoom,direction,zin,zout),[getf(a) for a in (0xc6d778,0xc6d77c,0xc6d770,0xc6d774)],dict(width=w,height=h,x=x,y=y,direction=direction,in_=zin,out= zout))
    for count,pattern,prior in itertools.product((0,1,99,100,127,128,129,1023,1024,1025,1111),('none','all','third'),('missing','zero','one','same','short')):
        reset();records={};nodes={};written={};viewed=0
        bits=''.join('1' if pattern=='all' or (pattern=='third' and i%3==0) else '0' for i in range(count))
        n.put(0xc6015c,0x2200000);n.put(0xc60160,0x2200000+count*168);uc.mem_write(0x2200000,bytes(max(1,count)*168))
        for i,b in enumerate(bits):uc.mem_write(0x2200000+i*168+0x9d,bytes([b!='1']))
        n.put(0xc60124,0x2140000);n.put(0xc60128,0x2140000+8*24);n.put(0x842b38,0x2180000);uc.mem_write(0x218000d,b'\1')
        initial=[]
        for i in range(8):
            value='missing' if prior=='missing' else '0'*128 if prior=='zero' else '1'*128 if prior=='one' else '10' if prior=='short' else (bits[i*128:(i+1)*128]+'0'*128)[:128]
            initial.append(value);n.set_string(0x2140000+i*24,((value if prior!='missing' else '')+'0'*128)[:128])
            if prior!='missing':
                key='GalleryViewed_'+str(i+1);node=n.allocate(0x50);n.set_string(node+0x10,key);n.set_string(node+0x28,value);nodes[key]=node
        run(0x622060);assert uc.reg_read(n.eip)==stop
        writes={key:n.string(a) for key,a in written.items()}
        add('V',[json.dumps(bits),*[json.dumps(v) for v in initial]],dict(viewed=viewed,writes=writes),dict(count=count,pattern=pattern,prior=prior))
    keys=[line.split(':',1)[1].strip() for line in args.bgm_config.read_text(encoding='utf-8-sig').splitlines() if line.startswith('Description:')]
    assert len(keys)==49
    for opened in (0,1):
        for message,key in [(8,k) for k in keys+['MissingTrack','menu']]+[(5,'exit'),(5,'EXIT'),(5,'not-exit'),(0,keys[0])]:
            reset();audio=False;n.set_string(n.manager+0xa0,'previous_intro');n.set_string(n.manager+0xb8,'previous_loop');uc.mem_write(n.manager+0x80,bytes([opened]))
            n.set_string(0x2120000,key);n.put(n.stack+4,message);n.put(n.stack+8,0x2120000);run(0x6203e0)
            assert uc.reg_read(n.eip) in (stop,0x481120)
            add('B',(message,json.dumps(key),'"previous_intro"','"previous_loop"',opened),[n.string(n.manager+0xa0),n.string(n.manager+0xb8),bool(uc.mem_read(n.manager+0x80,1)[0]),audio],dict(message=message,key=key,opened=opened))
    runhost=subprocess.run([str(args.test),'--probe'],input='\n'.join(inputs)+'\n',text=True,capture_output=True,check=True)
    lines=runhost.stdout.splitlines();assert len(lines)==len(expected)
    failures=[];counts={}
    for kind,line,e,label in zip(kinds,lines,expected,labels):
        t=shlex.split(line);counts[kind]=counts.get(kind,0)+1
        if kind in ('F','P'):
            a=list(map(float,t));match=len(a)==len(e) and all(struct.pack('<f',x)==struct.pack('<f',y) for x,y in zip(a,e))
        elif kind=='V':
            assert len(t)==2+int(t[1])*2;a=dict(viewed=int(t[0]),writes=dict(zip(t[2::2],t[3::2])));match=a==e
        elif kind=='B':a=t[:2]+[bool(int(x)) for x in t[2:]];match=a==e
        else:a=list(map(int,t));match=a==e
        if not match:failures.append(dict(kind=kind,input=label,original=e,host=a))
    root=Path(__file__).resolve().parents[1];sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    report=dict(scope=__doc__,original_sha256=mod.DIGEST,test_sha256=sha(args.test),bgm_config_sha256=sha(args.bgm_config),cases=len(expected),groups=counts,mismatches=len(failures),failures=failures,
        source_sha256={p:sha(root/p) for p in ('src/original_gallery_controls.hpp','src/original_gallery_bgm.hpp','tests/original_gallery_controls_test.cpp','scripts/compare-gallery-controls.py','scripts/compare-gallery.py')})
    args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(len(expected),'Gallery control comparisons;',len(failures),'mismatches;',counts)
    return bool(failures)
if __name__=='__main__':raise SystemExit(main())
