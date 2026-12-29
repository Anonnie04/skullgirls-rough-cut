"""Compare Controller Remap's original assignment and input state machine.

Executes 0057BCE0 completely and 005844E0 through its final state writes.
Presentation-only blocks (slot labels, speech, notifications and animations)
are bypassed at explicit addresses. Native input lookups, edge comparisons,
assignment ordering, default publication and mode writes execute unchanged.
Mode-18 asynchronous scene cleanup is supplied as already ready. This does
not prove UI rendering, asynchronous scene loading or physical device routing.
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import random
import struct
import subprocess
import sys

DIGEST='c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509'
SLOTS=(0,1,2,3,4,5,6,7,8,10,12,9,11,13,14,15,16,17,18,19)
ROOT=Path(__file__).resolve().parents[1]

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def blank(group='baseline'):
    return dict(group=group,kind='s',live=[0,1,0,1],saved=[1,0,1,0],staged=[-1]*4,
                mode=20,transition=0,entering=1,initialized=1,cancel_locked=0,
                bindings=[[30+bank*40+i for i in range(20)] for bank in range(2)],
                current=[0]*225,previous=[0]*225,
                pads=[dict(connected=0,current=[0]*42,previous=[0]*42) for _ in range(5)])

def cases():
    for assignments in itertools.product(range(-2,5),range(-2,5),range(-2,2),range(-2,2)):
        c=blank('finalize');c.update(kind='f',staged=list(assignments));yield c
    # One physical device in each initial position, directions, confirmation,
    # cancellation, disconnection and every native manager context.
    for device,side,buttons,mode in itertools.product(range(7),(-1,0,1),range(16),(18,19,20,21,22)):
        c=blank('single_device');c['mode']=mode
        keyboard=device<2;slot=device if keyboard else device-2
        if side>=0:c['staged'][(2 if keyboard else 0)+side]=slot
        if keyboard:
            for bit,action in enumerate((2,3,8,15)):
                if buttons&(1<<bit):c['current'][c['bindings'][slot][action]]=1
        else:
            p=c['pads'][slot];p['connected']=1
            for bit,code in enumerate((2,3,12,13)):
                if buttons&(1<<bit):p['current'][code]=0x3f800000
        yield c
    for mode,connected,initialized,cancel_locked in itertools.product((18,19,20),range(32),range(2),range(2)):
        c=blank('entry');c.update(mode=mode,initialized=initialized,cancel_locked=cancel_locked)
        c['current'][27]=1
        for slot in range(5):c['pads'][slot]['connected']=int(bool(connected&(1<<slot)))
        yield c
    values=(0xbf800000,0,0x3effffff,0x3f000000,0x3f000001,0x3f800000,0x7f800000,0x7fc00000)
    for code,previous,current in itertools.product((2,3,5,12,13,14,15,22,23),values,values):
        c=blank('pad_thresholds');c['staged']=[3,-1,-1,-1]
        p=c['pads'][3];p['connected']=1;p['current'][code]=current;p['previous'][code]=previous;yield c
    for bank,action,previous,current in itertools.product(range(2),(2,3,8,9,11,12,15),(-1,0,1,2),(-1,0,1,2)):
        c=blank('keyboard_edges');c['staged']=[-1,-1,1,0]
        code=c['bindings'][bank][action];c['current'][code]=current;c['previous'][code]=previous;yield c
    rng=random.Random(5844)
    for _ in range(1500):
        c=blank('interleaved');c['mode']=rng.choice((18,19,20));c['initialized']=int(rng.random()>.05)
        c['cancel_locked']=rng.randrange(2)
        devices=rng.sample(range(7),2)
        for side,device in enumerate(devices):
            if rng.randrange(3):c['staged'][(2 if device<2 else 0)+side]=device if device<2 else device-2
        for bank in range(2):
            for action in (2,3,8,9,11,12,15):
                code=c['bindings'][bank][action];c['current'][code]=rng.randrange(3)==0;c['previous'][code]=rng.randrange(4)==0
        for p in c['pads']:
            p['connected']=rng.randrange(4)!=0
            for code in (2,3,5,12,13,14,15,22,23):
                p['current'][code]=rng.choice((0,0,0x3f800000));p['previous'][code]=rng.choice((0,0,0,0x3f800000))
        yield c

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe',type=Path,required=True);parser.add_argument('--test',type=Path,required=True)
    parser.add_argument('--module-dir',type=Path);parser.add_argument('--report',type=Path,required=True)
    parser.add_argument('--limit',type=int)
    args=parser.parse_args()
    if args.module_dir:sys.path.insert(0,str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
    from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_EDX,UC_X86_REG_EDI,UC_X86_REG_EBP,UC_X86_REG_ESP,UC_X86_REG_EIP
    raw=args.exe.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=DIGEST:parser.error('Original executable differs from pinned build')
    pe=pefile.PE(data=raw);image=pe.OPTIONAL_HEADER
    uc=Uc(UC_ARCH_X86,UC_MODE_32);uc.mem_map(image.ImageBase,(image.SizeOfImage+4095)&~4095)
    uc.mem_write(image.ImageBase,pe.get_memory_mapped_image());uc.mem_map(0,4096);uc.mem_map(0x2000000,0x200000)
    stop,stack,manager,input_manager=0x2000000,0x20f0000,0x2100000,0x2110000
    put=lambda a,v:uc.mem_write(a,struct.pack('<I',v&0xffffffff))
    word=lambda a:struct.unpack('<I',uc.mem_read(a,4))[0]
    signed=lambda a:struct.unpack('<i',uc.mem_read(a,4))[0]
    byte=lambda a:uc.mem_read(a,1)[0]
    def ret(value=None,popped=0):
        sp=uc.reg_read(UC_X86_REG_ESP);destination=word(sp)
        uc.reg_write(UC_X86_REG_ESP,sp+4+popped)
        if value is not None:uc.reg_write(UC_X86_REG_EAX,value)
        uc.reg_write(UC_X86_REG_EIP,destination)
    observed={};hits={}
    key_changes={0x5853f5:-1,0x5855b5:0,0x58577d:-1,0x58593a:1}
    pad_changes={0x585cf7:-1,0x585fbb:0,0x5862b1:-1,0x5864ed:1}
    def hook(machine,address,size,data):
        ebp=uc.reg_read(UC_X86_REG_EBP)
        if address==0x5845a9:observed['initialized']=1
        elif address==0x58462b:uc.reg_write(UC_X86_REG_EIP,0x5846f6) # Seven initial UI slot messages.
        elif address==0x58475d:observed['automatic']=1
        elif address==0x584813:uc.reg_write(UC_X86_REG_EIP,0x584f81) # Per-frame device labels.
        elif address in key_changes:
            observed['changes'].append([1,uc.reg_read(UC_X86_REG_EDI)-1,key_changes[address]])
            uc.mem_write(ebp-0x3dd,b'\1');uc.reg_write(UC_X86_REG_EIP,0x585b40)
        elif address in pad_changes:
            observed['changes'].append([0,word(ebp-0x3e0),pad_changes[address]])
            uc.reg_write(UC_X86_REG_EIP,0x5867c9)
        elif address==0x586805:uc.reg_write(UC_X86_REG_EIP,0x58683f) # UI string cleanup.
        elif address==0x586a3e:observed['confirm']=[byte(ebp-0x3e0),byte(ebp-0x3df)]
        elif address==0x586a96:observed['accepted']=1
        elif address==0x586b2d:
            observed['rejected']=1;uc.reg_write(UC_X86_REG_EIP,0x586c15) # Invalid-confirm audio.
        elif address==0x586c36:observed['cancelled']=1
        elif address==0x586c58:uc.emu_stop() # All final writes complete, before UI destructors.
        elif address in (0x4523b0,0x4573b0,0x4b7980,0x531690,0x5d3380,0x5ae6e0):ret()
        elif address==0x44e940:ret(1) # Mode-18 load is already ready in this fixture.
        else:return
        hits[f'{address:08X}']=hits.get(f'{address:08X}',0)+1
    addresses={0x5845a9,0x58462b,0x58475d,0x584813,0x586805,0x586a3e,0x586a96,0x586b2d,0x586c36,0x586c58,
               0x4523b0,0x4573b0,0x4b7980,0x531690,0x5d3380,0x5ae6e0,0x44e940,*key_changes,*pad_changes}
    for address in addresses:uc.hook_add(UC_HOOK_CODE,hook,begin=address,end=address)
    inputs=list(cases())
    if args.limit:inputs=inputs[:args.limit]
    lines=[]
    for c in inputs:
        fields=[c['kind'],*c['live'],*c['saved'],*c['staged']]
        if c['kind']!='f':
            fields += [c[k] for k in ('mode','transition','entering','initialized','cancel_locked')]
            fields += [v for bank in c['bindings'] for v in bank]+c['current']+c['previous']
            for pad in c['pads']:fields += [pad['connected'],*pad['current'],*pad['previous']]
        lines.append(' '.join(str(int(v)) if isinstance(v,bool) else str(v) for v in fields)+'\n')
    payload=''.join(lines)
    port=subprocess.run([str(args.test.resolve()),'--compare'],input=payload,text=True,capture_output=True,check=True,timeout=120)
    outputs=[[int(v) for v in line.split()] for line in port.stdout.splitlines()]
    if len(outputs)!=len(inputs):raise RuntimeError('Missing ported output')
    failures=[];groups={}
    for index,(c,expected) in enumerate(zip(inputs,outputs)):
        uc.mem_write(stack-0x2000,bytes(0x2100));uc.mem_write(manager,bytes(0x4000));uc.mem_write(input_manager,bytes(0x2000))
        put(0xc5ea50,input_manager);put(0xc5ea4c,manager);put(0xc5ebe0,0)
        for values,bases in ((c['live'],(0x842000,0x842628)),(c['saved'],(0x842008,0x842630)),(c['staged'],(0x841880,0x841888))):
            for n,value in enumerate(values):put(bases[n//2]+4*(n%2),value)
        put(stack,stop);uc.reg_write(UC_X86_REG_ESP,stack);uc.reg_write(UC_X86_REG_ECX,manager)
        observed=dict(initialized=0,accepted=0,cancelled=0,rejected=0,automatic=0,confirm=[0,0],changes=[])
        if c['kind']=='f':
            uc.emu_start(0x57bce0,stop,count=1000)
            if uc.reg_read(UC_X86_REG_EIP)!=stop:raise RuntimeError('Finalize did not return')
            tail=[20,0,1,0,0,0,0,0,0,0,0,0]
        else:
            put(manager+0x168,c['mode']);put(manager+0x16c,c['transition']);uc.mem_write(manager+0x170,bytes([c['entering']]))
            uc.mem_write(0xc5ea57,bytes([c['initialized']]));uc.mem_write(0xc5ea2c,bytes([c['cancel_locked']]))
            for bank,bindings in enumerate(c['bindings']):
                for action,code in enumerate(bindings):
                    address=0x8420c0+bank*0x170+SLOTS[action]*8;put(address,0);put(address+4,code)
            uc.mem_write(input_manager+4,struct.pack('<225i',*c['current']));uc.mem_write(input_manager+0x388,struct.pack('<225i',*c['previous']))
            for slot,pad in enumerate(c['pads']):
                uc.mem_write(input_manager+0x1168+slot,bytes([pad['connected']]))
                for field,base in [('current',0xad8),('previous',0xe20)]:
                    uc.mem_write(input_manager+base+slot*168,struct.pack('<42I',*pad[field]))
            try:uc.emu_start(0x5844e0,stop,count=100000)
            except Exception as e:raise RuntimeError(f'Native case {index} {c["group"]} failed at {uc.reg_read(UC_X86_REG_EIP):08X}: {e}') from e
            if uc.reg_read(UC_X86_REG_EIP)!=0x586c58:raise RuntimeError(f'Native state update did not finish: {uc.reg_read(UC_X86_REG_EIP):08X}')
            tail=[signed(manager+0x168),signed(manager+0x16c),byte(manager+0x170),byte(0xc5ea57)]
            tail += [observed[k] for k in ('initialized','accepted','cancelled','rejected','automatic')]+observed['confirm']+[len(observed['changes'])]
            tail += [v for change in observed['changes'] for v in change]
        actual=[]
        for bases in ((0x842000,0x842628),(0x842008,0x842630),(0x841880,0x841888)):
            actual += [signed(bases[n//2]+4*(n%2)) for n in range(4)]
        actual += tail;groups[c['group']]=groups.get(c['group'],0)+1
        if actual!=expected:failures.append(dict(case=c,original=actual,ported=expected))
    report={'original_sha256':DIGEST,'test_sha256':sha(args.test),'cases':len(inputs),'groups':groups,'mismatches':len(failures),
            'scope':__doc__,'input_sha256':hashlib.sha256(payload.encode()).hexdigest(),'functions':['0057BCE0','005844E0'],
            'source_sha256':{str(p.relative_to(ROOT)):sha(p) for p in (Path(__file__).resolve(),ROOT/'src/original_controller_remap.hpp',ROOT/'tests/original_controller_remap_test.cpp')},
            'intercepted_addresses':sorted(f'{a:08X}' for a in addresses),'interception_hits':hits,'failures':failures[:20]}
    args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:report[k] for k in ('cases','groups','mismatches')}))
    raise SystemExit(bool(failures))

if __name__=='__main__':main()
