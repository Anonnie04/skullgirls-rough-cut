"""Compare in-game Help decisions/labels and paused Restore Defaults with x86.

Executes 0062BAF0, 0062BC30, 0062BF00 and paused 005B2470 through return.
UI animation, label and screen-stack services are recorded fixtures. Settings
allocation/lookup/free use bounded memory fixtures; native default value writes,
scope branch, persistence flags and string scanning execute unchanged. This is
not verification of the full UI framework, settings store or unpaused defaults.
"""
import argparse,hashlib,itertools,json,shlex,struct,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DIGEST='c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--exe',type=Path,required=True);p.add_argument('--test',type=Path,required=True)
    p.add_argument('--module-dir',type=Path);p.add_argument('--report',type=Path,required=True)
    args=p.parse_args()
    if args.module_dir:sys.path.insert(0,str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
    from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_ESP,UC_X86_REG_EIP
    raw=args.exe.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=DIGEST:p.error('Original executable differs from pinned build')
    pe=pefile.PE(data=raw);image=pe.OPTIONAL_HEADER
    uc=Uc(UC_ARCH_X86,UC_MODE_32);uc.mem_map(image.ImageBase,(image.SizeOfImage+4095)&~4095)
    uc.mem_write(image.ImageBase,pe.get_memory_mapped_image());uc.mem_map(0,4096);uc.mem_map(0x2000000,0x200000)
    stop,stack,handler,manager,heap,records=0x2000000,0x20f0000,0x2100000,0x2110000,0x2140000,0x2180000
    put=lambda a,v:uc.mem_write(a,struct.pack('<I',v&0xffffffff))
    word=lambda a:struct.unpack('<I',uc.mem_read(a,4))[0]
    signed=lambda a:struct.unpack('<i',uc.mem_read(a,4))[0]
    def cstring(a):return bytes(uc.mem_read(a,128)).split(b'\0')[0].decode('ascii')
    def string(a):return cstring(word(a) if word(a+20)>15 else a)
    def ret(value=None,popped=0):
        sp=uc.reg_read(UC_X86_REG_ESP);destination=word(sp)
        uc.reg_write(UC_X86_REG_ESP,sp+4+popped)
        if value is not None:uc.reg_write(UC_X86_REG_EAX,value&0xffffffff)
        uc.reg_write(UC_X86_REG_EIP,destination)
    hits={};animations=[];labels=[];current_label='';pops=[];allocation=heap;settings={};lookups=[]
    def setting(key,value='unchanged'):
        if key in settings:return settings[key]
        address=records+len(settings)*256;assert address<records+0x8000
        settings[key]=address;uc.mem_write(address,bytes(256));put(address,0)
        uc.mem_write(address+8,value.encode()+b'\0');return address
    def hook(machine,address,size,data):
        nonlocal allocation,current_label
        sp=uc.reg_read(UC_X86_REG_ESP)
        if address==0x6b2450:
            name=cstring(word(sp+4));reverse=word(sp+16)
            assert name=='Intro' and reverse in (0,1)
            animations.append((name,reverse));ret(91,88)
        elif address==0x6ae3b0:
            current_label=cstring(word(sp+4));ret(0x21a0000,4)
        elif address==0x6aa9f0:
            labels.append((current_label,cstring(word(sp+4))));ret(1,4)
        elif address==0x5d6bf0:
            pops.append(word(sp+4));ret(popped=4)
        elif address==0x44ddf0:
            size=word(sp+4);assert 0<size<=128
            result=allocation;allocation+=(size+15)&~15;assert allocation<records
            uc.mem_write(result,bytes(size));ret(result)
        elif address==0x55fca0:
            key=string(word(sp+4));lookups.append(key);ret(setting(key),4)
        elif address==0x6cd2a4:ret()
        else:return
        hits[f'{address:08X}']=hits.get(f'{address:08X}',0)+1
    for address in (0x6b2450,0x6ae3b0,0x6aa9f0,0x5d6bf0,0x44ddf0,0x55fca0,0x6cd2a4):
        uc.hook_add(UC_HOOK_CODE,hook,begin=address,end=address)
    def run(address,this=handler,arguments=()):
        uc.mem_write(stack-0x4000,bytes(0x4100));put(stack,stop)
        for i,value in enumerate(arguments):put(stack+4+i*4,value)
        uc.reg_write(UC_X86_REG_ESP,stack);uc.reg_write(UC_X86_REG_ECX,this)
        uc.emu_start(address,stop,count=100000)
        assert uc.reg_read(UC_X86_REG_EIP)==stop,f'Native {address:08X} did not return'
    cases=[]
    for values in itertools.product((0,1),(0,1,2,7),(0,1,4,5),(-2,-1,0,4),(0,1),(0,1),(0,1,4),(0,2,4)):
        cases.append(('S',values))
    for values in itertools.product((-1,0,1,91,2147483647),repeat=2):cases.append(('C',values))
    cases.append(('L',()))
    unrelated={'OPT_INT_NUM_ROUNDS':'7','OPT_STR_TIME_LIMIT':'Infinity','OPT_STR_GAME_LANGUAGE':'Spanish',
               'OPT_STR_STORY_LANGUAGE':'Japanese','OPT_INT_WIN_SCREEN_WIDTH':'1600','sentinel':'keep me'}
    for flag,seed in itertools.product((1,2,127,255),range(4)):cases.append(('D',(flag,seed)))
    payload=[];seeds={}
    for index,(kind,values) in enumerate(cases):
        if kind=='S':payload.append('S '+' '.join(map(str,values))+' -1 91')
        elif kind=='C':payload.append('C '+' '.join(map(str,values)))
        elif kind=='L':payload.append('L')
        else:
            flag,seed=values;initial=dict(unrelated)
            if seed&1:initial.update(OPT_INT_MASTER_VOL='23',OPT_STR_FOCUS_MUTE='Yes',OPT_STR_TOURNEY_HUD='On')
            if seed&2:initial.update(OPT_INT_VOICECHAT='41',OPT_INT_OFFLINE_FRAME_DELAY='8',OPT_STR_UI_SAFE_ZONE='Smaller')
            seeds[index]=initial
            payload.append('D '+str(len(initial))+' '+' '.join(json.dumps(s) for item in initial.items() for s in item))
    result=subprocess.run([str(args.test.resolve()),'--compare'],input='\n'.join(payload)+'\n',text=True,capture_output=True,check=True,timeout=60)
    outputs=[shlex.split(line) for line in result.stdout.splitlines()];assert len(outputs)==len(cases)
    failures=[];groups={};default_writes=None
    for index,((kind,values),expected) in enumerate(zip(cases,outputs)):
        groups[kind]=groups.get(kind,0)+1;animations=[];labels=[];pops=[];lookups=[]
        uc.mem_write(handler,bytes(0x400));uc.mem_write(manager,bytes(0x3000))
        put(handler+0x1c,manager);put(handler+0x20,manager);put(0xc5ea4c,manager)
        if kind=='S':
            active,phase,owner,assignment,connected,activity,accept,cancel=values
            uc.mem_write(handler+0x24,bytes([active]));put(handler+0x30,phase);put(handler+0x28,owner);put(handler+0x2c,-1)
            put(0x842000+4*owner,assignment)
            uc.mem_write(0xc6d548+owner,bytes([connected]));uc.mem_write(0xc6d564+owner,bytes([activity]))
            put(0x848ea8,0);put(0x848eac,0);uc.mem_write(0x8427b6,bytes([accept,cancel]))
            run(0x62baf0)
            observed=list(map(str,(word(handler+0x30),signed(handler+0x2c),int(bool(animations)))))
            if animations:assert animations==[('Intro',1)]
        elif kind=='C':
            token,event=values;put(handler+0x2c,token);run(0x62bf00,arguments=(0,event))
            assert not pops or pops==[1];observed=[str(int(bool(pops)))]
        elif kind=='L':
            run(0x62bc30,arguments=(0,0xf0000000))
            assert animations==[('Intro',0)] and word(manager+0x170)==1
            observed=[s for pair in labels for s in pair]
            # Other messages must neither initialize the screen nor relabel it.
            labels=[];animations=[];put(manager+0x170,37);run(0x62bc30,arguments=(0,0))
            assert not labels and not animations and word(manager+0x170)==37
        else:
            flag,seed=values;settings={};allocation=heap
            for key,value in seeds[index].items():setting(key,value)
            uc.mem_write(manager,bytes([flag]));run(0x5b2470,this=manager)
            assert uc.reg_read(UC_X86_REG_EAX)&255==0
            values_out={key:str(signed(address+8)) if word(address)==1 else cstring(address+8) for key,address in settings.items()}
            for key,value in seeds[index].items():
                if key not in lookups:assert values_out[key]==value
            assert len(lookups)==len(set(lookups))==10
            for key in lookups:assert uc.mem_read(settings[key]+4,1)[0]==1
            default_writes={key:values_out[key] for key in lookups}
            observed=[s for pair in sorted(values_out.items()) for s in pair]
        if observed!=expected:failures.append(dict(index=index,kind=kind,input=values,native=observed,port=expected))
    report=dict(original_sha256=DIGEST,test_sha256=sha(args.test),cases=len(cases),groups=groups,
        mismatches=len(failures),failures=failures,scope=__doc__,interception_hits=hits,
        paused_default_writes=default_writes,source_sha256={str(path):sha(ROOT/path) for path in
            map(Path,('scripts/compare-ingame-menus.py','src/original_ingame_help.hpp','src/original_ingame_settings.hpp','tests/original_ingame_menu_test.cpp'))})
    args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({key:report[key] for key in ('cases','groups','mismatches','paused_default_writes')}))
    if failures:print(json.dumps(failures[:3],indent=2))
    return bool(failures)
if __name__=='__main__':raise SystemExit(main())
