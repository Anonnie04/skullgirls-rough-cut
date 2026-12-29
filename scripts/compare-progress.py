"""Compare completion-record and Gallery-unlock decisions with the local original.

005980B0 executes from entry through its record-writing branches, stopping
before notification/achievement/result-menu consumers. Route-node lookup,
the session-inhibition query, formatting, record writes, allocation/free and
stack-cookie services are supplied. Native branch ordering and string tests
execute unchanged. This is a decision component, not a complete function port.
006230C0 executes UnlockCriteria at 00624EC1 through 0062538D (or 00623FFC for
empty/unlock-all), with a supplied token and save-record lookup. Counts of
completed legacy characters are inputs to this component.
"""
import argparse,hashlib,itertools,json,shlex,struct,subprocess,sys
from pathlib import Path
DIGEST='c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509'
ROOT=Path(__file__).resolve().parents[1]
CHARACTERS=('Filia','Cerebella','Peacock','Parasoul','MsFortune','Painwheel','Valentine','Double','Squigly','BigBand','Fukua','Eliza','Beowulf','RoboFortune','Annie','Umbrella','BlackDahlia','Marie')

def cases():
    team=['Filia','Marie','RoboFortune']
    for result,mode,session,inhibit in itertools.product(range(-1,9),range(-1,10),range(2),range(2)):
        yield ['R',result,mode,session,inhibit,'Arcade','Arcade',*team]
    for result,mode,route,mask in itertools.product((1,4),(1,2,8),(*CHARACTERS,'Arcade','StoryTroll',''),range(8)):
        selected=[c if mask&(1<<i) else '' for i,c in enumerate(team)]
        for unlock in ('',route,'Story'+route,'StoryTroll','NoMatch'):
            yield ['R',result,mode,0,0,route,unlock,*selected]
    for criterion,all_,stories,arcades,value in itertools.product(
        ('','OneStory','OneArcade','AllStory','AllArcade','StoryMarie','StoryTroll','Unknown'),
        range(2),(0,1,13,14,18),(0,1,13,14,18),('','C','c','1','CC')):
        yield ['U',criterion,all_,stories,arcades,value]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--exe',type=Path,required=True);p.add_argument('--test',type=Path,required=True)
    p.add_argument('--module-dir',type=Path);p.add_argument('--report',type=Path,required=True)
    args=p.parse_args()
    if args.module_dir:sys.path.insert(0,str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
    from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_EDX,UC_X86_REG_ESI,UC_X86_REG_EDI,UC_X86_REG_EBP,UC_X86_REG_ESP,UC_X86_REG_EIP
    raw=args.exe.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=DIGEST:p.error('Original executable differs from pinned build')
    pe=pefile.PE(data=raw);image=pe.OPTIONAL_HEADER
    uc=Uc(UC_ARCH_X86,UC_MODE_32);uc.mem_map(image.ImageBase,(image.SizeOfImage+4095)&~4095)
    uc.mem_write(image.ImageBase,pe.get_memory_mapped_image());uc.mem_map(0,4096);uc.mem_map(0x2000000,0x800000)
    stop,stack,manager,route_node,route_object,token=0x2000000,0x20f0000,0x2100000,0x2110000,0x2120000,0x2130000
    frame=stack-0x1000;heap=0x2200000
    word=lambda a:struct.unpack('<I',uc.mem_read(a,4))[0]
    put=lambda a,v:uc.mem_write(a,struct.pack('<I',v&0xffffffff))
    def allocate(size):
        nonlocal heap
        a=heap;heap+=(size+31)&~31
        if heap>=0x2800000:raise RuntimeError('Native fixture allocation exhausted')
        uc.mem_write(a,bytes(size));return a
    def cstring(a):return bytes(uc.mem_read(a,2048)).split(b'\0',1)[0].decode('utf-8')
    def string(a):return bytes(uc.mem_read(word(a) if word(a+20)>15 else a,word(a+16))).decode('utf-8')
    def set_string(a,value):
        b=value.encode();uc.mem_write(a,bytes(24));put(a+16,len(b))
        dest=a
        if len(b)>15:dest=allocate(len(b)+1);put(a,dest);put(a+20,len(b))
        else:put(a+20,15)
        uc.mem_write(dest,b+b'\0')
    def ret(value=None,pop=0):
        sp=uc.reg_read(UC_X86_REG_ESP);to=word(sp)
        uc.reg_write(UC_X86_REG_ESP,sp+4+pop)
        if value is not None:uc.reg_write(UC_X86_REG_EAX,value)
        uc.reg_write(UC_X86_REG_EIP,to)
    writes={};inhibit=0;record_value='';kind='R';services={}
    def service(machine,address,size,data):
        services[hex(address)]=services.get(hex(address),0)+1
        sp=uc.reg_read(UC_X86_REG_ESP)
        if address==0x44ddf0:ret(allocate(word(sp+4)))
        elif address in (0x6cd2a4,0x6cd068,0x4b7980):ret()
        elif address==0x4b19e0:ret(route_node)
        elif address==0x53abc0:ret(inhibit)
        elif address==0x44e910:
            fmt=cstring(word(sp+8));value=fmt.replace('%s',cstring(word(sp+12)))
            uc.mem_write(word(sp+4),value.encode()+b'\0');ret(len(value))
        elif address==0x45da50:
            writes[string(word(sp+4))]=string(word(sp+8));ret(pop=8)
        elif address==0x469fe0:
            put(frame-0x1c,word(frame-0x1c)+1);ret(token)
        elif address==0x45d9c0:
            assert string(word(sp+8))==cstring(token)
            dest=word(sp+4);set_string(dest,record_value);ret(dest,12)
        else:raise RuntimeError(hex(address))
    for a in (0x44ddf0,0x6cd2a4,0x6cd068,0x4b7980,0x4b19e0,0x53abc0,0x44e910,0x45da50,0x469fe0,0x45d9c0):
        uc.hook_add(UC_HOOK_CODE,service,begin=a,end=a)
    boundaries={'R':{0x5982ce,0x598978,0x598aa1,0x598790,0x598b03,0x598b09},'U':{0x62538d,0x623ffc}}
    reached=None
    def boundary(machine,address,size,data):
        nonlocal reached
        if address in boundaries[kind]:reached=address;uc.emu_stop()
    for a in set.union(*boundaries.values()):uc.hook_add(UC_HOOK_CODE,boundary,begin=a,end=a)
    rows=list(cases())
    payload=''.join(' '.join(json.dumps(x) if isinstance(x,str) and i else str(x) for i,x in enumerate(row))+'\n' for row in rows)
    port=subprocess.run([str(args.test.resolve()),'--probe'],input=payload,text=True,capture_output=True,check=True,timeout=60)
    outputs=port.stdout.splitlines();assert len(outputs)==len(rows)
    failures=[];groups={};ends={}
    for index,(row,output) in enumerate(zip(rows,outputs)):
        kind=row[0];groups[kind]=groups.get(kind,0)+1;heap=0x2200000;writes={};reached=None
        uc.mem_write(manager,bytes(0x5000));uc.mem_write(stack-0x3000,bytes(0x4000))
        put(stack,stop);uc.reg_write(UC_X86_REG_ESP,stack);uc.reg_write(UC_X86_REG_EBP,frame)
        for reg in (UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_EDX,UC_X86_REG_ESI,UC_X86_REG_EDI):uc.reg_write(reg,0)
        if kind=='R':
            _,result,mode,session,inhibit,route,unlock,*team=row
            put(manager+0x3e4,result);put(manager+0x174,mode);uc.mem_write(0xc5ea56,bytes([session]))
            put(manager+0x2aa0,route_object);set_string(route_object+0x10,route);set_string(route_node+0xa8,unlock)
            for i,character in enumerate(team):
                if character:
                    actor=allocate(0x400);definition=allocate(0x400);put(actor+0x330,definition)
                    set_string(definition+0x310,character);put(manager+0x1d4+i*4,actor)
            uc.reg_write(UC_X86_REG_ECX,manager);start=0x5980b0
        else:
            _,criterion,all_,stories,arcades,record_value=row
            uc.mem_write(token,criterion.encode()+b'\0');put(frame-0x40,token+0x100)
            put(frame-0x3c,token+0x100+(48 if criterion else 24));put(frame-0x1c,1)
            put(frame-0x17c,manager);put(frame-0x178,stories);put(frame-0x16c,arcades)
            uc.mem_write(manager+0x60,bytes([all_]));uc.mem_write(0x84ac1c,b'\0');set_string(frame-0xac,'UnlockCriteria:')
            start=0x624ec1
        try:uc.emu_start(start,stop,count=30000)
        except Exception as e:raise RuntimeError(f'Native case {index} {row}, EIP={uc.reg_read(UC_X86_REG_EIP):08x}: {e}') from e
        if reached is None:raise RuntimeError(f'Native case {index} did not reach component boundary')
        ends[hex(reached)]=ends.get(hex(reached),0)+1
        if kind=='R':
            values=shlex.split(output);expected=dict(zip(values[1::2],values[2::2]));assert int(values[0])==len(expected)
            observed=writes
        else:expected=int(output);observed=int(uc.mem_read(0x84ac1c,1)==b'\0')
        if expected!=observed:failures.append(dict(input=row,native=observed,port=expected,boundary=hex(reached)))
    sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
    report=dict(original_sha256=DIGEST,test_sha256=sha(args.test),scope=__doc__,cases=len(rows),groups=groups,
        mismatches=len(failures),failures=failures,component_boundaries=ends,supplied_services=services,
        source_sha256={str(path.relative_to(ROOT)):sha(path) for path in (ROOT/'src/original_progress.hpp',ROOT/'src/progress_records.hpp',ROOT/'tests/original_progress_test.cpp',Path(__file__).resolve())})
    args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:report[k] for k in ('cases','groups','mismatches')}))
    return bool(failures)
if __name__=='__main__':raise SystemExit(main())
