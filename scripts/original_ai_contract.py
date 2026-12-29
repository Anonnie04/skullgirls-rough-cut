"""Execute original AI getters/RNG with Lua allocation/stack plumbing observed.

The engine getter, ownership/filter decisions and RNG arithmetic execute from
the supplied PE. Hooks replace only Lua library allocation, table storage and
argument conversion, not game decisions. This is not full-match AI parity.
"""
import hashlib,json,struct,sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'output/native-compare-deps'))
import pefile
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_EDX,UC_X86_REG_ESP,UC_X86_REG_EIP

EXE=ROOT.parent/'steamapps/common/Skullgirls/SkullGirls.exe'
SHA='c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509'

class Native:
    def __init__(self):
        raw=EXE.read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
        pe=pefile.PE(data=raw);self.cpu=Uc(UC_ARCH_X86,UC_MODE_32)
        self.cpu.mem_map(pe.OPTIONAL_HEADER.ImageBase,(pe.OPTIONAL_HEADER.SizeOfImage+4095)&~4095)
        self.cpu.mem_write(pe.OPTIONAL_HEADER.ImageBase,pe.get_memory_mapped_image())
        self.base=0x2100000;self.cpu.mem_map(self.base,0x100000)
        self.lua=self.base;self.values=self.base+0x1000;self.actor=self.base+0x2000
        self.handle=self.base+0x3000;self.hit=self.base+0x4000;self.stage=self.base+0x5000
        self.pool=self.base+0x10000;self.stack=self.base+0xf0000;self.stop=self.stack+0x1000
        self.cpu.hook_add(UC_HOOK_CODE,self.hook)
    def put(self,address,fmt,*values):self.cpu.mem_write(address,struct.pack('<'+fmt,*values))
    def get(self,address,fmt='I'):return struct.unpack('<'+fmt,self.cpu.mem_read(address,struct.calcsize('<'+fmt)))[0]
    def reg(self,reg):return self.cpu.reg_read(reg)
    def ret(self,value=0):
        stack=self.reg(UC_X86_REG_ESP);self.cpu.reg_write(UC_X86_REG_EAX,value)
        self.cpu.reg_write(UC_X86_REG_EIP,self.get(stack));self.cpu.reg_write(UC_X86_REG_ESP,stack+4)
    def string(self,address):return bytes(self.cpu.mem_read(address,160)).split(b'\0')[0].decode('ascii')
    def reset(self,args=()):
        self.cpu.mem_write(self.base,bytes(0x20000));self.strings={};self.result={};self.handles=[]
        self.alloc=self.base+0x8000;self.put(self.lua+8,'III',self.values+16*len(args),self.values,self.base+0x6000)
        self.put(self.base+0x6040,'II',100,0);self.put(self.handle,'I',self.actor)
        for i,arg in enumerate(args):
            if isinstance(arg,str):
                address=self.base+0x18000+i*0x100;raw=arg.encode('ascii')
                self.put(address+12,'I',len(raw));self.cpu.mem_write(address+16,raw+b'\0')
                self.put(self.values+16*i,'IIII',address,0,4,0)
            else:self.put(self.values+16*i,'dII',float(arg),3,0)
    def hook(self,cpu,address,size,user):
        if address==0x4ba600:self.ret(self.handle)
        elif address==0x533ca0:self.ret(self.stage)
        elif address==0x533d10:self.ret(self.stage)
        elif address==0x6e9340:
            stack=self.reg(UC_X86_REG_ESP);count=self.get(stack+12)
            a=bytes(cpu.mem_read(self.get(stack+4),count)).split(b'\0')[0].lower()
            b=bytes(cpu.mem_read(self.get(stack+8),count)).split(b'\0')[0].lower()
            self.ret(0 if a==b else 1 if a>b else 0xffffffff)
        elif address==0x4d72b0:self.ret(self.base+0x7000)
        elif address==0x4d3840:
            text=self.string(self.reg(UC_X86_REG_EDX));self.strings[self.alloc]=text
            self.ret(self.alloc);self.alloc+=0x100
        elif address==0x4d9a90:
            stack=self.reg(UC_X86_REG_ESP);key=self.get(stack+4);value=self.get(stack+8)
            name=self.strings[self.get(key)];tag=self.get(value+8)
            self.result[name]=self.get(value,'d') if tag==3 else self.strings[self.get(value)] if tag==4 else self.get(value)
            self.ret()
        elif address==0x4b92d0:
            index=self.reg(UC_X86_REG_EDX);self.ret(int(self.get(self.values+16*(index-1),'d'))&0xffffffff)
        elif address==0x4b9de0:
            self.handles.append(self.alloc);self.ret(self.alloc);self.alloc+=0x100
        elif address in (0x4b95f0,0x4b9910,0x4b9870):self.ret()
        elif address==0x4b9350:self.ret(len(self.handles)-1)
        elif address in (0x4b9ea0,0x4ba4a0,0x4c6bd0):raise RuntimeError('Unexpected Lua error/GC '+hex(address))
    def call(self,address):
        self.put(self.stack,'II',self.stop,self.lua);self.cpu.reg_write(UC_X86_REG_ESP,self.stack)
        self.cpu.emu_start(address,self.stop,count=20000)
        assert self.reg(UC_X86_REG_EIP)==self.stop,hex(self.reg(UC_X86_REG_EIP))

def main():
    out=ROOT/'build/ai-completion';out.mkdir(parents=True,exist_ok=True);n=Native();cases=[]
    for stun in (0,27,65535):
        for kind,name in enumerate(('none','high','low','mid','grab')):
            for touches in (0,2):
                n.reset();n.put(n.actor+0x378,'I',n.hit);n.put(n.actor+12,'f',float(touches))
                n.put(n.hit+8,'H',stun);n.put(n.hit+0x13,'B',kind);n.call(0x536790)
                assert n.result==dict(hitstun=stun,hittype=name,ref=n.hit),n.result
                cases.append(dict(function='00536790',stun=stun,type=name,touches=touches,result=n.result.copy()))
    n.reset();n.call(0x536790);assert n.get(n.values+8)==0
    cases.append(dict(function='00536790',descriptor=None,result=None))
    for target in (0,n.actor,n.pool):
        n.reset();n.put(n.actor+0x2e0,'I',target);n.call(0x5360a0)
        result=n.get(n.handles[0]) if n.handles else None
        assert result==(target or None)
        cases.append(dict(function='005360A0',last_contact=target,result=result))
    # Root ownership includes grandchildren; spawner alone does not qualify.
    children=[(n.actor,0,0),(n.actor,n.pool,0),(n.pool,n.actor,0),(n.actor,0,0x10),(n.actor,0,0x20)]
    n.reset();n.put(n.stage+0x17c,'II',n.pool,n.pool+len(children)*0x3ec)
    for i,(owner,spawner,flags) in enumerate(children):
        address=n.pool+i*0x3ec;n.put(address+0x2d4,'I',owner);n.put(address+0x2dc,'I',spawner);n.put(address+0x366,'B',flags)
    n.call(0x536140);result=[n.get(handle) for handle in n.handles]
    assert result==[n.pool,n.pool+0x3ec,n.pool+4*0x3ec],result
    cases.append(dict(function='00536140',children=children,result=result))
    # The next-input getter selects the newest pending ring entry and returns
    # its actual mutable record, including wraparound and the empty cases.
    for count,index,live in ((0,0,False),(1,1,False),(1,1,True),(2,0,True),(4,6,True)):
        n.reset();n.put(n.stage+4,'I',n.actor)
        n.put(n.actor+0x2f0,'IIII',n.pool,index,3,count)
        n.put(n.pool+((index-1)&3)*4,'I',n.hit if live else 0)
        n.call(0x53a2c0);result=n.get(n.handles[0]) if n.handles else None
        assert result==(n.hit if count and live else None)
        cases.append(dict(function='0053A2C0',count=count,index=index,live=live,result=result))
    aliases=(('jab','lp','wp'),('strong','mp'),('fierce','hp'),('short','lk','wk'),('fwd','mk'),('rh','hk'))
    states={0:'pressed',1:'released',3:'down',4:'up',10:'any'}
    for button,names in enumerate(aliases):
        for name in names:
            for state,label in states.items():
                n.reset((0,name));n.put(n.actor+3+button,'B',state);n.call(0x53a350)
                result=n.strings[n.get(n.values+32)];assert result==label,(name,state,result)
                cases.append(dict(function='0053A350',operation='get',button=name,state=state,result=result))
                n.reset((0,name,label.upper()));n.call(0x53a350)
                result=n.get(n.actor+3+button,'B');assert result==state,(name,label,result)
                cases.append(dict(function='0053A350',operation='set',button=name,state=label,result=result))
    for direction,name in enumerate(('f','df','d','db','b','ub','u','uf','n','x')):
        n.reset((0,));n.put(n.actor,'B',direction);n.call(0x53a7c0)
        result=n.strings[n.get(n.values+16)];assert result==name,(direction,result)
        cases.append(dict(function='0053A7C0',operation='get',direction=direction,result=result))
        n.reset((0,name.upper()));n.call(0x53a7c0)
        result=n.get(n.actor,'B');assert result==direction,(name,result)
        cases.append(dict(function='0053A7C0',operation='set',direction=name,result=result))
    for seed in (0,1,17,12345,0x7fffffff,0xffffffff):
        for args in ((),(7,),(0,),(-5,9)):
            n.reset(args);n.put(0xc5f2f4,'I',seed);n.call(0x532d70)
            state=(seed*0x41c64e6d+0x3039)&0xffffffff;sample=((state>>16)&0x7fff)/32768
            expected=sample if not args else int(sample*args[0])+1 if len(args)==1 else int(sample*(args[1]-args[0]+1))+args[0]
            value=n.get(n.values+len(args)*16,'d');assert value==expected,(args,value,expected)
            assert n.get(0xc5f2f4)==state
            cases.append(dict(function='00532D70',seed=seed,args=args,result=value,next_rng=state))
    report=dict(original_sha256=SHA,script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        scope=__doc__,cases=cases,passed=len(cases),failed=0,
        retained_original_decisions=['Current descriptor pointer and metadata','Last-contact pointer independent of hurt state',
            'Alive root-owned entity filtering in native pool order','Match-global LCG and float/integer draws',
            'Pending queue record selection','Mutable button aliases/states and direction getters/setters'])
    (out/'original-api-contract.json').write_text(json.dumps(report,indent=2)+'\n')
    print(f'{len(cases)} original API cases passed')

if __name__=='__main__':main()
