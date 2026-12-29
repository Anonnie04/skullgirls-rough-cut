"""Compare Gallery catalog parsing with the supplied original executable.

Executes 006230C0 at 006239EF..00625424, including native line reading,
tokenization, field/path construction, criteria decisions, viewed flags and
00625540 registered-tag selection. File opening, record lookup, map insertion/
clear, vector copy-out, allocation/free, cookie and achievement services are
supplied. Initial completion counts, viewed pages and registered tags are inputs.
Also executes 00622440 from entry through its call to 006230C0, with category
index storage supplied. This compares parsing components, not the entire handler.
Completion-count probes enter 006230C0 itself with an empty catalog, seeded
character definitions in the installed _char_foits.txt order, and record lookup
supplied. Viewed-page initialization is outside this comparison: eight already
normalized pages are supplied. Case totals count compared entries, tag records
and count tuples; they are not counts of complete native functions.
"""
import argparse,hashlib,json,shlex,struct,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DIGEST='c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509'
CHARACTERS=('Filia','Cerebella','Peacock','Parasoul','MsFortune','Painwheel','Valentine','Double','Squigly','BigBand','Fukua','Eliza','Beowulf','RoboFortune','Annie','Umbrella','BlackDahlia','Marie')

def archive_text(data,gfs,name):
    listing=subprocess.check_output([str(gfs.resolve()),str(data/'ui-artgallery.gfs')],text=True,encoding='utf-8')
    for line in listing.splitlines()[1:]:
        offset,size,alignment,path=line.split('\t',3)
        if path==name:
            with (data/'ui-artgallery.gfs').open('rb') as f:f.seek(int(offset));return f.read(int(size)).decode('utf-8-sig')
    raise RuntimeError('Missing '+name)

class NativeGallery:
    def __init__(self,exe):
        import pefile
        from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
        from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_EDX,UC_X86_REG_EBP,UC_X86_REG_ESP,UC_X86_REG_EIP
        self.eax,self.ecx,self.edx,self.ebp,self.esp,self.eip=(UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_EDX,UC_X86_REG_EBP,UC_X86_REG_ESP,UC_X86_REG_EIP)
        raw=exe.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=DIGEST:raise RuntimeError('Original executable differs from pinned build')
        pe=pefile.PE(data=raw);image=pe.OPTIONAL_HEADER
        self.uc=uc=Uc(UC_ARCH_X86,UC_MODE_32);uc.mem_map(image.ImageBase,(image.SizeOfImage+4095)&~4095)
        uc.mem_write(image.ImageBase,pe.get_memory_mapped_image());uc.mem_map(0,4096);uc.mem_map(0x2000000,0x8000000)
        self.stack,self.manager,self.reader,self.frame=0x20f0000,0x2100000,0x2110000,0x20e0000
        self.services={};self.heap=0x3000000;self.tags=[];self.records={};self.output=[];self.done=False
        def service(machine,address,size,data):
            self.services[hex(address)]=self.services.get(hex(address),0)+1
            sp=uc.reg_read(self.esp)
            if address in (0x44ddf0,0x6cd15c):self.ret(self.allocate(self.word(sp+4)))
            elif address in (0x6cd2a4,0x6cd068,0x5d1310):self.ret()
            elif address==0x44e910:
                cstring=lambda a:bytes(uc.mem_read(a,2048)).split(b'\0',1)[0].decode('utf-8')
                fmt=cstring(self.word(sp+8));value=fmt.replace('%s',cstring(self.word(sp+12))) if '%s' in fmt else fmt
                uc.mem_write(self.word(sp+4),value.encode()+b'\0');self.ret(len(value))
            elif address==0x51e240:
                assert self.string(uc.reg_read(self.edx))=='ui_artgallery/'+self.filename
                dest=uc.reg_read(self.ecx);self.put(dest,self.reader);self.put(dest+4,0);self.ret(dest)
            elif address==0x45d9c0:
                dest=self.word(sp+4);self.set_string(dest,self.records.get(self.string(self.word(sp+8)),''));self.ret(dest,12)
            elif address==0x629e60:
                self.tags.append(self.string(self.word(sp+8)));self.ret(0,8)
            elif address==0x472d80:self.tags=[];self.ret(pop=8)
            elif address==0x61aa30:
                self.set_string(0x2160000,'');self.ret(0x2160000,4)
            elif address==0x627300:
                src=self.word(sp+4)
                self.output.append(dict(name=self.string(src),thumbnail=self.string(src+0x18),description=self.string(src+0x30),
                    path=self.string(src+0x48),artist=self.string(src+0x60),type=self.word(src+0x90),index=self.word(src+0x94),
                    locked=bool(uc.mem_read(src+0x9c,1)[0]),unviewed=bool(uc.mem_read(src+0x9d,1)[0]),tags=sorted(set(self.tags))))
                self.ret(uc.reg_read(self.ecx),4)
            else:raise RuntimeError(hex(address))
        for a in (0x44ddf0,0x6cd15c,0x6cd2a4,0x6cd068,0x5d1310,0x44e910,0x51e240,0x45d9c0,0x629e60,0x472d80,0x627300,0x61aa30):
            uc.hook_add(UC_HOOK_CODE,service,begin=a,end=a)
        def boundary(machine,address,size,data):
            if address!=0x6230c0 or self.filename=='tags.ini':self.done=True;uc.emu_stop()
        uc.hook_add(UC_HOOK_CODE,boundary,begin=0x625424,end=0x625424)
        uc.hook_add(UC_HOOK_CODE,boundary,begin=0x6230c0,end=0x6230c0)

    def word(self,a):return struct.unpack('<I',self.uc.mem_read(a,4))[0]
    def put(self,a,v):self.uc.mem_write(a,struct.pack('<I',v&0xffffffff))
    def allocate(self,size):
        a=self.heap;self.heap+=(size+31)&~31
        if self.heap>=0xa000000:raise RuntimeError('Native fixture allocation exhausted')
        self.uc.mem_write(a,bytes(size));return a
    def string(self,a):return bytes(self.uc.mem_read(self.word(a) if self.word(a+20)>15 else a,self.word(a+16))).decode('utf-8')
    def set_string(self,a,value):
        b=value.encode();self.uc.mem_write(a,bytes(24));self.put(a+16,len(b));dest=a
        if len(b)>15:dest=self.allocate(len(b)+1);self.put(a,dest);self.put(a+20,len(b))
        else:self.put(a+20,15)
        self.uc.mem_write(dest,b+b'\0')
    def ret(self,value=None,pop=0):
        sp=self.uc.reg_read(self.esp);to=self.word(sp);self.uc.reg_write(self.esp,sp+4+pop)
        if value is not None:self.uc.reg_write(self.eax,value)
        self.uc.reg_write(self.eip,to)
    def parse(self,text,registered,records,stories=0,arcades=0,all_=False,count_records=False):
        self.filename='gallery.ini';self.heap=0x3000000;self.output=[];self.tags=[];self.records=records;self.done=False
        uc=self.uc;f=self.frame;m=self.manager
        uc.mem_write(f-0x10000,bytes(0x20000));uc.mem_write(m,bytes(0x1000));uc.mem_write(0,bytes(4))
        self.set_string(self.reader,text);self.put(self.reader+24,0);self.set_string(self.reader+28,'')
        filename=0x2120000;self.set_string(filename,'gallery.ini');self.put(f-0x15c,filename)
        self.put(f-0x17c,m);self.put(f-0x178,stories);self.put(f-0x16c,arcades);uc.mem_write(m+0x60,bytes([all_]))
        for i in range(6):self.set_string(0x84ab80+i*24,'')
        self.put(0x84ac10,0);self.put(0x84ac14,-1);self.put(0x84ac18,-1);uc.mem_write(0x84ac1c,b'\0\1')
        sentinel=0x2130000;self.put(0x84ac20,sentinel)
        for off in (0,4,8):self.put(sentinel+off,sentinel)
        uc.mem_write(sentinel+13,b'\1')
        viewed=0x2140000;self.put(0xc60124,viewed);self.put(0xc60128,viewed+8*24)
        for i in range(8):self.set_string(viewed+i*24,(records.get('GalleryViewed_'+str(i+1),'')+'0'*128)[:128])
        tagbase=0x2150000;self.put(0xc60130,tagbase);self.put(0xc60134,tagbase+len(registered)*40)
        for i,tag in enumerate(registered):self.set_string(tagbase+i*40,tag)
        vector=0x2200000;self.put(0xc6015c,vector);self.put(0xc60160,vector);self.put(0xc60164,vector+2048*168)
        uc.reg_write(self.ebp,f);uc.reg_write(self.esp,f-0x2000)
        start=0x6239ef
        if count_records:
            base=self.allocate(len(CHARACTERS)*160);self.put(0xc5ec00,base);self.put(0xc5ec04,base+len(CHARACTERS)*160)
            for i,char in enumerate(CHARACTERS):self.set_string(base+i*160+0x38,char)
            uc.reg_write(self.ecx,m);uc.reg_write(self.esp,self.stack);self.put(self.stack,0x2000000);self.put(self.stack+4,filename);start=0x6230c0
        try:uc.emu_start(start,0x2000000,count=100000000)
        except Exception as e:raise RuntimeError(f'Native catalog EIP={uc.reg_read(self.eip):08x}, entries={len(self.output)}: {e}') from e
        if not self.done:raise RuntimeError('Native parser did not reach EOF boundary')
        f=uc.reg_read(self.ebp);self.last_counts=[self.word(f-0x178),self.word(f-0x16c),int(uc.mem_read(m+0x60,1)[0])]
        return self.output

    def parse_tags(self,text):
        self.filename='tags.ini';self.heap=0x3000000;self.done=False
        uc=self.uc;uc.mem_write(self.frame-0x10000,bytes(0x20000));uc.mem_write(0,bytes(4))
        self.set_string(self.reader,text);self.put(self.reader+24,0);self.set_string(self.reader+28,'')
        filename=0x2120000;self.set_string(filename,'tags.ini')
        self.set_string(0x84acd0,'');uc.mem_write(0x84ace8,bytes(16))
        base=0x2150000;self.put(0xc60130,base);self.put(0xc60134,base);self.put(0xc60138,base+4096*40)
        uc.reg_write(self.ecx,self.manager);uc.reg_write(self.esp,self.stack);self.put(self.stack,0x2000000);self.put(self.stack+4,filename)
        try:uc.emu_start(0x622440,0x2000000,count=10000000)
        except Exception as e:raise RuntimeError(f'Native tags EIP={uc.reg_read(self.eip):08x}: {e}') from e
        if not self.done:raise RuntimeError('Native tag parser did not reach catalog boundary')
        return [dict(name=self.string(a),main=bool(uc.mem_read(a+36,1)[0]),
            subtags=[self.string(s) for s in range(self.word(a+24),self.word(a+28),24)])
            for a in range(base,self.word(0xc60134),40)]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--exe',type=Path,required=True);p.add_argument('--test',type=Path)
    p.add_argument('--data',type=Path,required=True);p.add_argument('--gfs',type=Path,required=True)
    p.add_argument('--module-dir',type=Path);p.add_argument('--report',type=Path,required=True)
    args=p.parse_args()
    if args.module_dir:sys.path.insert(0,str(args.module_dir.resolve()))
    catalog=archive_text(args.data,args.gfs,'ui_artgallery/gallery.ini')
    tags=archive_text(args.data,args.gfs,'ui_artgallery/tags.ini')
    native=NativeGallery(args.exe)
    definitions=native.parse_tags(tags);registered=[tag['name'] for tag in definitions]
    entries=native.parse(catalog,registered,{})
    report=dict(scope=__doc__,original_sha256=DIGEST,catalog_sha256=hashlib.sha256(catalog.encode()).hexdigest(),
        tags_sha256=hashlib.sha256(tags.encode()).hexdigest(),registered=registered,tag_definitions=definitions,entries=entries,services=native.services)
    if args.test:
        fixtures=args.report.with_suffix('');fixtures.mkdir(parents=True,exist_ok=True)
        scenarios=[]
        characters=CHARACTERS
        for label,count in (('empty',0),('one',1),('thirteen',13),('legacy-fourteen',14),('all-eighteen',18)):
            records={prefix+c:'C' for prefix in ('Story','Arcade') for c in characters[:count]}
            scenarios.append((label,tags,catalog,records,min(count,14),min(count,14),False))
        scenarios.append(('dlc-only',tags,catalog,{prefix+c:'C' for prefix in ('Story','Arcade') for c in characters[14:]},0,0,False))
        scenarios.append(('unlock-all',tags,catalog,{},0,0,True))
        scenarios.append(('troll-complete',tags,catalog,{'GalleryTroll':'C'},0,0,True))
        scenarios.append(('viewed-boundary',tags,catalog,{'GalleryViewed_'+str(i):''.join('1' if j%3!=0 else '0' for j in range(128)) for i in range(1,10)},0,0,True))
        edge_tags='MainTag: Filia\r\nSubTags: Action Shot, Poster\nTag: Action Shot\nTag: Poster\nMainTag: No finalization\n'
        edge_catalog='''# Empty and repeated directives retain native ordering.
Name: First  title
Name: Revised\ttitle
Description: Words   with  spaces # comment
ArtistName: A. Artist, Another Artist
ArtistContact: Ignored
ArtistWeb: Ignored
Path: a directory / image.dds
Thumbnail: thumb.dds
Tags: Filia, Action Shot, Missing
UnlockCriteria: Unknown
UnlockCriteria:
Type: Texture trailing words
Name: Second
CSPath: scene.ini
Tags: Filia, Poster, Action Shot, Filia
UnlockCriteria: StoryFilia trailing ignored
Type: Cutscene
Name: Third
RawPath: story_art/raw.dds
Tags: Filia,Poster
Type: Unknown
Name: Fourth
Path:
Thumbnail:
Type:
Name: Acc\u00e9nt\u00e9d
Description: Non-ASCII bytes follow the native token rules.
Type: Texture
Type: Cutscene
Name: Not finalized at EOF
'''
        for label,records,stories,arcades,all_ in [('edge-locked',{},0,0,False),('edge-complete',{'StoryFilia':'C','Unknown':'C'},1,0,False),('edge-all',{},0,0,True)]:
            scenarios.append((label,edge_tags,edge_catalog,records,stories,arcades,all_))
        failures=[];results=[];compared=0
        for label,tagtext,text,records,stories,arcades,all_ in scenarios:
            tagfile=fixtures/(label+'-tags.ini');catfile=fixtures/(label+'-catalog.ini');savefile=fixtures/(label+'-records.txt')
            tagfile.write_text(tagtext,encoding='utf-8');catfile.write_text(text,encoding='utf-8')
            savefile.write_text(''.join(json.dumps(k)+' '+json.dumps(v)+'\n' for k,v in records.items()),encoding='utf-8')
            defs=native.parse_tags(tagtext);observed=native.parse(text,[t['name'] for t in defs],records,stories,arcades,all_)
            port=subprocess.run([str(args.test.resolve()),str(tagfile),str(catfile),str(savefile),str(stories),str(arcades),str(int(all_))],text=True,encoding='utf-8',capture_output=True,check=True,timeout=60)
            native.parse('',[],records,count_records=True);counts=native.last_counts
            port_tags=[];port_entries=[];port_counts=[]
            for line in port.stdout.splitlines():
                fields=shlex.split(line)
                if fields[0]=='C':port_counts=list(map(int,fields[1:]))
                elif fields[0]=='T':
                    assert len(fields)==4+int(fields[3]);port_tags.append(dict(name=fields[1],main=fields[2]=='1',subtags=fields[4:]))
                else:
                    assert fields[0]=='E' and len(fields)==11+int(fields[10])
                    port_entries.append(dict(zip(('name','thumbnail','description','path','artist'),fields[1:6]),type=int(fields[6]),index=int(fields[7]),locked=fields[8]=='1',unviewed=fields[9]=='1',tags=fields[11:]))
            if defs!=port_tags:failures.append(dict(scenario=label,field='tag-definitions',native=defs,port=port_tags))
            if counts!=port_counts:failures.append(dict(scenario=label,field='completion-counts',native=counts,port=port_counts))
            if len(observed)!=len(port_entries):failures.append(dict(scenario=label,field='record-count',native=len(observed),port=len(port_entries)))
            for index,(a,b) in enumerate(zip(observed,port_entries)):
                if a!=b:failures.append(dict(scenario=label,index=index,native=a,port=b))
            compared+=len(observed)+len(defs)+1
            results.append(dict(scenario=label,entries=len(observed),tags=len(defs),locked=sum(e['locked'] for e in observed),unviewed=sum(e['unviewed'] for e in observed)))
        sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
        report.pop('entries');report.update(cases=compared,scenarios=results,mismatches=len(failures),failures=failures,
            test_sha256=sha(args.test),source_sha256={str(path.relative_to(ROOT)):sha(path) for path in
                (ROOT/'src/original_gallery.hpp',ROOT/'src/original_progress.hpp',ROOT/'tests/original_gallery_test.cpp',Path(__file__).resolve())})
    args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:report[k] for k in ('cases','mismatches','scenarios') if k in report} or dict(entries=len(entries),registered=len(registered),locked=sum(e['locked'] for e in entries))))
    return bool(report.get('mismatches'))
if __name__=='__main__':raise SystemExit(main())
