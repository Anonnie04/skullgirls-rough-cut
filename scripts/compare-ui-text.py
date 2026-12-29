"""Compare recovered multiline bounds with the original 006B5D60.

Runs entry through return with a sparse font fixture. Tokenization (previously
verified separately), allocation, release, string length and vector capacity
are supplied services. The original word/character grouping, line breaks,
strict height cutoff, spacing, tracking, leading and glyph bounds run normally.
Line append is recorded. This does not certify atlas drawing or mode-4 ellipsis.
"""
import argparse,hashlib,itertools,json,struct,subprocess,sys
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
    stop,stack,font,metrics,glyphs,tokenvec,quads=0x2000000,0x20f0000,0x2100000,0x2101000,0x2110000,0x2120000,0x2130000
    put=lambda a,v:uc.mem_write(a,struct.pack('<I',v&0xffffffff))
    word=lambda a:struct.unpack('<I',uc.mem_read(a,4))[0]
    signed=lambda a:struct.unpack('<i',uc.mem_read(a,4))[0]
    floatbits=lambda v:struct.unpack('<I',struct.pack('<f',v))[0]
    put(font+4,metrics);put(metrics+0x4c,30);put(metrics+0x58,25)
    lookup={}
    for code in range(9,128):
        address=glyphs+code*40;lookup[(code,False)]=address
        values=(code,0,0,0,10+code%4,20,18,14+code%3,code%5-2,0)
        for i,value in enumerate(values):put(address+i*4,value)
    named=glyphs+0x2000;lookup[(0x73746172,True)]=named
    for i,value in enumerate((0x73746172,1,0,0,17,27,0,19,0,0)):put(named+i*4,value)
    def ret(result=None,popped=0):
        sp=uc.reg_read(UC_X86_REG_ESP);destination=word(sp);uc.reg_write(UC_X86_REG_ESP,sp+4+popped)
        if result is not None:uc.reg_write(UC_X86_REG_EAX,result&0xffffffff)
        uc.reg_write(UC_X86_REG_EIP,destination)
    hits={};tokens=[];lines=[]
    def hook(machine,address,size,data):
        sp=uc.reg_read(UC_X86_REG_ESP)
        if address==0x6ab410:
            assert word(sp+4)==2000;ret(quads)
        elif address==0x6ab420:ret()
        elif address==0x6aad00:ret(popped=4)
        elif address==0x4dbb80:ret(len(tokens))
        elif address==0x6a9560:ret(popped=4)
        elif address==0x6b5bd0:
            destination=word(sp+8)
            for i,token in enumerate(tokens):put(tokenvec+i*4,lookup[token])
            for offset,value in ((0,tokenvec),(4,256),(8,len(tokens))):put(destination+offset,value)
            ret()
        elif address==0x6b6f20:
            row=word(sp+4);count=word(row+8);assert 0<count<=100
            data=word(row);bounds=[]
            for i in range(count):bounds.extend(signed(data+i*20+j*4) for j in range(4))
            lines.append([signed(row+12),count,*bounds]);ret(popped=4)
        else:return
        hits[f'{address:08X}']=hits.get(f'{address:08X}',0)+1
    for address in (0x6ab410,0x6ab420,0x6aad00,0x4dbb80,0x6a9560,0x6b5bd0,0x6b6f20):
        uc.hook_add(UC_HOOK_CODE,hook,begin=address,end=address)
    samples=['','A','AB CD','A\nB','A\n\nB',' A  BC ','AB\tCD','LONGWORD ABC','A {star} BC','{star}\nA']
    cases=list(itertools.product((0,20,59,60,61,120),(30,60,61,120),(-.25,0,.2),(-1,0,2),(0,1),(False,True),range(len(samples))))
    payload=[' '.join(map(str,(w,h,l,t,f,int(c))))+' '+(samples[s].encode().hex() or '-') for w,h,l,t,f,c,s in cases]
    output=subprocess.run([str(args.test.resolve()),'--compare'],input='\n'.join(payload)+'\n',text=True,capture_output=True,check=True,timeout=60).stdout.splitlines()
    assert len(output)==len(cases)
    failures=[]
    for index,(width,height,leading,tracking,fit,characters,sample) in enumerate(cases):
        text=samples[sample];tokens=[];i=0
        while i<len(text):
            if text[i:i+6]=='{star}':tokens.append((0x73746172,True));i+=6
            else:tokens.append((ord(text[i]),False));i+=1
        lines.clear();uc.mem_write(font+0x14,bytes([characters]));uc.mem_write(stack-0x4000,bytes(0x4100));put(stack,stop)
        values=(0x2140000,font,0x2150000,floatbits(width),floatbits(height),floatbits(leading),tracking,fit,0)
        for i,value in enumerate(values):put(stack+4+i*4,value)
        uc.reg_write(UC_X86_REG_ESP,stack);uc.emu_start(0x6b5d60,stop,count=100000)
        assert uc.reg_read(UC_X86_REG_EIP)==stop
        extent=uc.reg_read(UC_X86_REG_EAX)
        if extent&0x80000000:extent-=0x100000000
        native=[extent,len(lines),*(value for line in lines for value in line)]
        actual=list(map(int,output[index].split()))
        if actual!=native:failures.append(dict(case=payload[index],native=native,actual=actual))
    report=dict(original_sha256=DIGEST,test_sha256=sha(args.test),cases=len(cases),mismatches=len(failures),
                failures=failures[:30],scope=__doc__,function='006B5D60',interception_hits=hits,
                input_sha256=hashlib.sha256(('\n'.join(payload)+'\n').encode()).hexdigest(),
                source_sha256={str(path):sha(ROOT/path) for path in map(Path,('scripts/compare-ui-text.py','src/original_ui_text.hpp','tests/original_ui_text_test.cpp'))})
    args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({key:report[key] for key in ('cases','mismatches')},indent=2))
    return bool(failures)
if __name__=='__main__':raise SystemExit(main())
