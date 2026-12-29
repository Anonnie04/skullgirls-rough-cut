"""Compare ordinary replay codec/loader components with the supplied original.

0046CAA0 and 0046CEC0 run entry-to-return. The buffered stream write service
is supplied; the original 00469190 reader and endian reversal execute unchanged.
005BEFA0 runs from 005BF0EA (after opening the stream) to 005BF294 (all records
read), including the marker/version/count and both input/RNG fields. 005C01C0
runs at 005C0469..005C087D to compare the matching binary writer. Record
vector insertion and logging are supplied. File opening, setup INI parsing,
playback, menu controls and malformed-file host bounds are outside this check.
"""
import argparse,hashlib,importlib.util,json,random,struct,subprocess,sys
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

class NativeReplay:
    def __init__(self,exe):
        spec=importlib.util.spec_from_file_location('gallery_reference',ROOT/'scripts/compare-gallery.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import UC_X86_REG_EBX
        self.n=n=module.NativeGallery(exe);self.digest=module.DIGEST;self.ebx=UC_X86_REG_EBX
        self.state,self.stream,self.buffer=0x2180000,0x2190000,0x21a0000
        self.records=[];self.boundary=None
        def hook(machine,address,size,data):
            sp=n.uc.reg_read(n.esp)
            if address==0x468b80:
                src,length=n.word(sp+4),n.word(sp+8);stream=n.uc.reg_read(n.ecx);cursor=n.word(stream+8)
                n.uc.mem_write(cursor,bytes(n.uc.mem_read(src,length)));n.put(stream+8,cursor+length);n.ret(pop=8)
            elif address==0x5c1520:
                src=n.word(sp+4);row=[]
                for off in (0,28):
                    packet=bytes(n.uc.mem_read(src+off,28));row.extend([packet[0],*packet[3:18]])
                row.extend([n.word(src+76),n.word(src+80)]);self.records.append(row);n.ret(n.uc.reg_read(n.ecx),4)
            elif address==0x4b7980:n.ret()
            else:self.boundary=address;n.uc.emu_stop()
        for address in (0x468b80,0x5c1520,0x4b7980,0x5bf294,0x5bf181,0x5c087d):n.uc.hook_add(UC_HOOK_CODE,hook,begin=address,end=address)
    def invoke(self,address,args=()):
        n=self.n;n.put(n.stack,0x2000000)
        for i,arg in enumerate(args):n.put(n.stack+4+4*i,arg)
        n.uc.reg_write(n.esp,n.stack);n.uc.reg_write(n.ecx,self.state)
        n.uc.emu_start(address,0x2000000,count=1000000)
        assert n.uc.reg_read(n.eip)==0x2000000,hex(n.uc.reg_read(n.eip))
    def reader(self,stream,payload):
        n=self.n;n.uc.mem_write(stream,bytes(40));n.uc.mem_write(self.buffer,payload+b'\0')
        n.put(stream,self.buffer);n.put(stream+8,len(payload)+1)
    def pack(self,direction,buttons):
        n=self.n;self.invoke(0x57b1f0);n.uc.mem_write(self.state,bytes([direction]));n.uc.mem_write(self.state+3,bytes(buttons))
        n.uc.mem_write(self.stream,bytes(40));n.put(self.stream,1);n.put(self.stream+4,self.buffer);n.put(self.stream+8,self.buffer);n.put(self.stream+12,self.buffer+4096)
        self.invoke(0x46caa0,(self.stream,));assert n.word(self.stream+8)-self.buffer==5
        return list(n.uc.mem_read(self.buffer,5))
    def unpack(self,prior,payload):
        n=self.n;self.invoke(0x57b1f0);n.uc.mem_write(self.state,bytes([prior]));self.reader(self.stream,payload)
        self.invoke(0x46cec0,(self.stream,));assert n.word(self.stream+12)==5
        out=bytes(n.uc.mem_read(self.state,28));return [out[0],*out[3:18]]
    def round(self,payload):
        n=self.n;uc=n.uc;f=n.frame;self.records=[];self.boundary=None
        uc.mem_write(f-0x10000,bytes(0x20000));uc.mem_write(n.manager,bytes(0x5000))
        self.reader(f-0xc0,payload);n.put(f-0xac,len(payload));n.put(f-0x94,n.manager);n.put(n.manager+0x40c,2)
        n.put(f+0x30c,0);uc.reg_write(self.ebx,f+0x300);uc.reg_write(n.ebp,f);uc.reg_write(n.esp,f-0x2000)
        try:uc.emu_start(0x5bf0ea,0x2000000,count=10000000)
        except Exception as error:raise RuntimeError(f'Native replay at {uc.reg_read(n.eip):08X}: {error}') from error
        if self.boundary==0x5bf181:return None
        assert self.boundary==0x5bf294,hex(uc.reg_read(n.eip))
        assert n.word(f-0xc0+12)==7+18*len(self.records)
        return [len(self.records),*[value for record in self.records for value in record]]
    def write_round(self,records):
        n=self.n;uc=n.uc;f=n.frame;self.boundary=None;vector=0x2200000;stream=f-0x368
        uc.mem_write(f-0x10000,bytes(0x20000));uc.mem_write(n.manager,bytes(0x5000))
        n.put(f-0x36c,n.manager);n.put(n.manager+0x40c,2);n.put(n.manager+0x4cc,vector);n.put(n.manager+0x4d0,vector+len(records)*84)
        n.put(stream,1);n.put(stream+4,self.buffer);n.put(stream+8,self.buffer);n.put(stream+12,self.buffer+0x10000)
        for index,row in enumerate(records):
            self.invoke(0x57b1f0);uc.mem_write(vector+index*84,bytes(uc.mem_read(self.state,84)))
            for side in range(2):
                base=vector+index*84+side*28;uc.mem_write(base,bytes([row[side*16]]));uc.mem_write(base+3,bytes(row[side*16+1:side*16+16]))
            n.put(vector+index*84+76,row[32]);n.put(vector+index*84+80,row[33])
        uc.reg_write(n.ebp,f);uc.reg_write(n.esp,f-0x2000)
        uc.emu_start(0x5c0469,0x2000000,count=10000000)
        assert self.boundary==0x5c087d,hex(uc.reg_read(n.eip))
        assert n.word(stream+8)-self.buffer==7+18*len(records)
        return list(uc.mem_read(self.buffer,n.word(stream+8)-self.buffer))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe',type=Path,required=True);parser.add_argument('--test',type=Path,required=True)
    parser.add_argument('--module-dir',type=Path);parser.add_argument('--report',type=Path,required=True)
    args=parser.parse_args()
    if args.module_dir:sys.path.insert(0,str(args.module_dir.resolve()))
    native=NativeReplay(args.exe);rng=random.Random(0x5befa0);cases=[]
    def add(kind,values,expected):cases.append((kind+' '+' '.join(map(str,values)),expected))
    for slot in range(15):
        for state in range(256):
            buttons=[4]*15;buttons[slot]=state;add('P',[7,*buttons],native.pack(7,buttons))
    for direction in range(256):
        buttons=[0,1,3,4]*3+[0,3,4];add('P',[direction,*buttons],native.pack(direction,buttons))
    for prior in (7,9):
        for slot in range(5):
            for value in range(256):
                payload=bytearray([8,0x1b,0xe4,0x55,0xee]);payload[slot]=value
                add('U',[prior,*payload],native.unpack(prior,bytes(payload)))
    for _ in range(128):
        direction=rng.randrange(256);buttons=[rng.randrange(256) for _ in range(15)]
        add('P',[direction,*buttons],native.pack(direction,buttons))
        payload=bytes(rng.randrange(256) for _ in range(5));prior=rng.randrange(10)
        add('U',[prior,*payload],native.unpack(prior,payload))
    for count in (0,1,2,17,99):
        for endian in ('<','>'):
            for _ in range(4):
                payload=bytearray(b'10' if endian=='<' else b'01');payload.append(2);payload.extend(struct.pack(endian+'I',count))
                for frame in range(count):
                    payload.extend(bytes(rng.randrange(256) for _ in range(10)))
                    payload.extend(struct.pack(endian+'II',rng.randrange(2**32),rng.randrange(2**32)))
                payload.extend(b'\n\nGGPO log:\nfixture\n')
                add('R',[len(payload),*payload],native.round(bytes(payload)))
                records=[[rng.randrange(256) for _ in range(32)]+[rng.randrange(2**32) for _ in range(2)] for _ in range(count)]
                add('W',[len(records),*[value for record in records for value in record]],native.write_round(records))
    output=subprocess.run([str(args.test.resolve()),'--protocol'],input='\n'.join(line for line,_ in cases)+'\n',text=True,capture_output=True,check=True).stdout.splitlines()
    assert len(output)==len(cases),(len(output),len(cases))
    failures=[]
    for (line,expected),actual in zip(cases,output):
        actual=list(map(int,actual.split()))
        if actual!=expected:failures.append(dict(input=line,expected=expected,actual=actual))
    source_files=('src/original_replay.hpp','tests/original_replay_test.cpp','scripts/compare-replay.py','scripts/compare-gallery.py')
    report=dict(scope=__doc__,original_sha256=native.digest,test_sha256=hashlib.sha256(args.test.read_bytes()).hexdigest(),
        cases=len(cases),groups=dict(Counter(line[0] for line,_ in cases)),mismatches=len(failures),failures=failures[:10],
        source_sha256={path:hashlib.sha256((ROOT/path).read_bytes()).hexdigest() for path in source_files})
    args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(report['cases'],'native comparisons;',report['groups'],';',len(failures),'mismatches')
    if failures:raise SystemExit(1)
if __name__=='__main__':main()
