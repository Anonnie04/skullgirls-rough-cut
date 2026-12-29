"""Check the remaining entry invariants in the pinned original executable.

This is an entry-prerequisite audit, not a claim of a legal positive trace.
Positive gate controls intentionally inject the missing prerequisite and
must never be credited as newly implemented or legally reached destinations.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import sys

from roster_destination_producers import expressions, incoming, relation, context, number
from roster_inventory import ROOT, CHARACTERS, load_table

EXE_SHA = 'c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509'
TARGETS = {'parasoul': [66,206,207,208], 'painwheel': [68,233,535],
           'eliza': [69,241,242], 'beowulf': [69], 'annie': [68,130], 'marie': [218]}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bits(value):
    return struct.unpack('<I', struct.pack('<f', value))[0]


class Original:
    def __init__(self, exe):
        import pefile
        from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
        from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_ESP, UC_X86_REG_EIP
        self.eax,self.ecx,self.esp,self.eip=UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_ESP,UC_X86_REG_EIP
        raw=exe.read_bytes();assert hashlib.sha256(raw).hexdigest()==EXE_SHA
        pe=pefile.PE(data=raw);self.cpu=Uc(UC_ARCH_X86,UC_MODE_32)
        self.cpu.mem_map(pe.OPTIONAL_HEADER.ImageBase,(pe.OPTIONAL_HEADER.SizeOfImage+4095)&~4095)
        self.cpu.mem_write(pe.OPTIONAL_HEADER.ImageBase,pe.get_memory_mapped_image())
        self.actor,self.defaults,self.node,self.stack,self.stop=0x2100000,0x2101000,0x2102000,0x211f000,0x211e000
        self.cpu.mem_map(self.actor,0x20000)

    def put(self,address,fmt,*values):
        self.cpu.mem_write(address,struct.pack('<'+fmt,*values))

    def reset(self,table):
        self.cpu.mem_write(self.actor,bytes(0x2000))
        for address in (self.actor,self.defaults):self.put(address,'177f',*table['initial'])
        self.put(self.actor+0x2d4,'I',self.actor)
        self.put(self.actor+0x2e8,'I',self.defaults)

    def value(self,slot):
        return struct.unpack('<f',self.cpu.mem_read(self.actor+slot*4,4))[0]

    def flag(self,bit):
        return bool(struct.unpack('<I',self.cpu.mem_read(self.actor+0x2c4+(bit//32)*4,4))[0]&(1<<(bit%32)))

    def call(self,expression):
        op,test,a,b,c=expression
        self.put(self.node,'9I',*a,*b,*c,int(test),0,op)
        self.put(self.stack,'II',self.stop,self.actor)
        self.cpu.reg_write(self.ecx,self.node);self.cpu.reg_write(self.esp,self.stack)
        self.cpu.emu_start(0x48ce00 if test else 0x48c260,self.stop,count=10000)
        assert self.cpu.reg_read(self.eip)==self.stop
        return bool(self.cpu.reg_read(self.eax)&255) if test else None


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    sys.path.insert(0,str(ROOT/'output/native-compare-deps'))
    exe=ROOT.parent/'steamapps/common/Skullgirls/SkullGirls.exe'
    dump=a.build/'skullgirls-foit-dump.exe'
    dependencies=(Path(__file__),ROOT/'scripts/roster_destination_producers.py',ROOT/'scripts/roster_inventory.py')
    tables={};ops={};sources={str(path):sha(path) for path in (exe,dump,*dependencies)}
    for name in (*CHARACTERS,'filia'):
        table=load_table(name,dump,ROOT/'runtime/data02');tables[name]=table
        path=a.out/(name+'.table.json');path.write_text(json.dumps(table,separators=(',',':'))+'\n')
        sources[str(path)]=sha(path)
        ops[name]=[dict(path=path,context=context(path),relation=relation(e[4][0]),expression=e)
                   for path,e in expressions(table)]
    def writers(name,slot,bit=False):
        found=[]
        for w in ops[name]:
            f,n=w['expression'][4]
            match=(f&0x27 in (32,34) and (number(n)==slot if not f&2 else int(number(n))//32==slot//32)) if bit else f&7==1 and n&255==slot
            if match:found.append(w)
        return found
    # A whole-word write can change a flag without naming that flag. Numeric
    # aliases B1..B3 address the same native bank; do not silently omit them.
    bank_writes=[dict(character=n,**w) for n in tables for w in ops[n]
                 if (w['expression'][4][0]&0x27==34 and 0<=number(w['expression'][4][1])<32)
                 or (w['expression'][4][0]&7==1 and w['expression'][4][1]&255==0xb1)]
    assert not bank_writes,bank_writes
    native=Original(exe);groups=[];native_cases=[]
    def gate(name,expr,slot,bit=False):
        result=[]
        for value in (0,1):
            native.reset(tables[name])
            if bit:native.put(native.actor+0x2c4,'I',value<<slot)
            else:native.put(native.actor+4*slot,'f',value)
            observed=native.call(expr);assert observed==bool(value)
            result.append(dict(value=value,accepted=observed,prepared_positive_control=bool(value)))
        native_cases.append(dict(character=name,expression=expr,results=result))
    jump_gate=[17,True,[1,124],[0,0],[0,0]]
    for name,target in [('parasoul',66),('painwheel',68),('eliza',69),('beowulf',69),('annie',68)]:
        t=tables[name];edges=incoming(t,{target});ws=writers(name,124)
        local=[w for w in ws if w['context']=='root' and w['relation'] in ('self','owner')]
        async_writes=[w for w in ws if w['context'] in ('child','spawn_child') and w['relation'] in ('owner','spawner','opponent.opponent')]
        assert t['initial'][124]==0 and not async_writes
        assert edges and all(e['kind']=='link' and any(not s['invert'] and jump_gate in s['tests'] for s in e['condition']['steps']) for e in edges)
        for w in local:
            e=w['expression'];assert e[0]==8 or e[:4]==[3,False,[1,124],[0,bits(1)]]
            native.reset(t);native.call(e);assert native.value(124)<=0
            native_cases.append(dict(character=name,path=w['path'],expression=e,initial=0,result=native.value(124)))
        gate(name,jump_gate,124)
        groups.append(dict(kind='zero_jump_allowance',character=name,targets=[target],incoming_count=len(edges),writers=local,
                           conclusion='7C starts at zero; every root writer preserves nonpositivity; every incoming link requires positive 7C'))
    for name,targets,cluster in [('parasoul',[206,207,208],set(range(202,209))),('marie',[218],{216,217,218})]:
        t=tables[name];edges=incoming(t,cluster);assert not any(e['source'] not in cluster for e in edges)
        groups.append(dict(kind='closed_entry_graph',character=name,targets=targets,cluster=sorted(cluster),incoming=edges,
                           conclusion='No external link or successor enters this component; native move-entry callers are reviewed separately'))
    for name,targets,flags in [('painwheel',[233,535],[17]),('eliza',[241,242],[28,29])]:
        t=tables[name];ws=[w for bit in flags for w in writers(name,bit,True)]
        assert all(w['context']=='root' and w['relation']=='self' for w in ws)
        for w in ws:
            e=w['expression'];assert e[0]==1 and e[2] in ([0,0],[32,bits(28)])
            native.reset(t);native.call(e)
            assert all(not native.flag(bit) for bit in flags)
            native_cases.append(dict(character=name,path=w['path'],expression=e,initial_flags=0,result_flags=0))
        expr=[21,True,[32,bits(17)],[0,0],[0,0]] if name=='painwheel' else [18,True,[32,bits(29)],[0,0],[0,bits(1)]]
        cluster=set(targets)|({536} if name=='painwheel' else set())
        edges=incoming(t,cluster)
        indirect=[]
        if name=='painwheel':
            controller=set(range(537,543))
            ingress=[e for e in incoming(t,controller) if e['source'] not in controller]
            assert {(e['source'],e['target'],e['kind']) for e in ingress}=={(i,538,'successor') for i in (527,529,531,533,535)}
            a9=writers(name,169)
            assert not any(any(w['path'].startswith(f'/moves/{i}/') for i in controller) for w in a9)
            assert not any(w['context'] in ('child','spawn_child') and w['relation'] in ('owner','spawner','opponent.opponent') for w in a9)
            dispatch=[18,True,[1,169],[0,0],[0,bits(4)]]
            for source,value in ((527,-1),(529,1),(531,2),(533,3),(535,4)):
                assignment=t['moves'][source]['frames'][0]['script'][1]
                assert assignment==[1,False,[0,bits(value)],[0,0],[1,169]]
                native.reset(t);native.put(native.actor+169*4,'f',4)
                native.call(assignment);accepted=native.call(dispatch)
                assert accepted==(source==535)
                indirect.append(dict(source=source,selector=native.value(169),enters_536=accepted,
                                     scope='Original first-record assignment and final dispatch predicate; not a legal-entry trace'))
        def blocked(e):
            if e['kind']=='successor':return e['source'] in cluster
            if name=='painwheel' and (e['source'],e['target'])==(537,536):
                return any(not s['invert'] and dispatch in s['tests'] for s in e['condition']['steps'])
            return any(not s['invert'] and expr in s['tests'] for s in e['condition']['steps'])
        bad=[{k:e[k] for k in ('source','target','kind')} for e in edges if not blocked(e)]
        assert not bad,(name,bad)
        gate(name,expr,flags[-1],True)
        groups.append(dict(kind='unset_flag',character=name,targets=targets,cluster=sorted(cluster),flags=flags,writers=ws,incoming_count=len(edges),indirect_dispatch=indirect,
                           conclusion='Reset starts with zero flags; authored writers clear or copy an unset prerequisite'))
    t=tables['annie'];edges=incoming(t,{130});ws=writers('annie',172)
    local=[w for w in ws if w['path'].startswith('/moves/128/') and w['context']=='root']
    asynchronous=[w for w in ws if w['context'] in ('child','spawn_child') and w['relation'] in ('owner','spawner','opponent.opponent')]
    expr=[18,True,[1,172],[0,0],[0,bits(1)]]
    assert all(e['kind']=='link' and e['source']==128 and any(not s['invert'] and expr in s['tests'] for s in e['condition']['steps']) for e in edges)
    assert len(local)==1 and local[0]['path']=='/moves/128/frames/0/script/8' and not asynchronous
    for value in (-1,0,1,100):
        native.reset(t);native.put(native.actor+172*4,'f',value);native.call(local[0]['expression']);assert native.value(172)==0
        native_cases.append(dict(character='annie',path=local[0]['path'],initial=value,result=0))
    gate('annie',expr,172)
    groups.append(dict(kind='reset_before_followup',character='annie',targets=[130],source=128,entry_write=local[0],incoming=edges,
                       conclusion='Move128 record zero clears AC before its follow-up scan; no subsequent writer in that move or asynchronous owner writer sets it'))
    # Cross-character recipient scripts execute on the victim. Last-contact
    # points back to the attacker (00495B50/0049E470), not to the victim.
    cross_flags=[];cross_numeric=[]
    for name in tables:
        for bit in (17,28,29):
            for w in writers(name,bit,True):
                if w['relation'] in ('opponent','opponent.opponent','captured','owner.captured','last_contact') or (w['context']=='hit_recipient' and w['relation'] in ('self','owner')):
                    cross_flags.append(dict(character=name,bit=bit,**w))
        for slot in (124,172):
            for w in writers(name,slot):
                if w['relation'] in ('opponent','opponent.opponent','captured','owner.captured','last_contact') or w['context']=='hit_recipient':
                    cross_numeric.append(dict(character=name,slot=slot,**w))
    assert all(w['context']=='hit_recipient' and w['relation']=='last_contact' and w['character']=='peacock'
               and w['path'].startswith('/children/33/') and w['bit']==29 for w in cross_flags),cross_flags
    for w in cross_flags:
        native.reset(tables['eliza']);attacker=native.actor+0x4000
        native.cpu.mem_write(attacker,bytes(0x400));native.put(native.actor+0x2e0,'I',attacker)
        native.call(w['expression'])
        word=struct.unpack('<I',native.cpu.mem_read(attacker+0x2c4,4))[0]
        assert word==(1<<29) and not native.flag(29)
        native_cases.append(dict(character='eliza',source_character='peacock',path=w['path'],
                                 scope='Prepared victim/last-contact relation; original write targets the attacking item',
                                 victim_flag29=False,attacker_flag29=True))
    assert all(w['context']=='hit_recipient' and w['relation']=='last_contact' and w['character'] in ('blackdahlia','umbrella') for w in cross_numeric),cross_numeric
    # Retain complete original function excerpts and hashes, including every
    # direct move-entry/flag-setter caller rather than a string-search count.
    decomp=ROOT/'output/SkullGirls.cpp';text=decomp.read_text(encoding='utf-8',errors='replace')
    marks=list(re.finditer(r'^// ([0-9a-f]{8})[^\n]*',text,re.M));bodies={}
    for i,m in enumerate(marks):bodies[int(m[1],16)]=text[m.start():marks[i+1].start() if i+1<len(marks) else len(text)]
    entries=[f'{addr:08X}' for addr,body in bodies.items() if addr!=0x49cdf0 and 'FUN_0049cdf0(' in body]
    setters=[f'{addr:08X}' for addr,body in bodies.items() if addr!=0x4919f0 and 'FUN_004919f0(' in body]
    assert entries==['004977B0','00499980'] and setters==['0049E470']
    assert 'FUN_004919f0(0x1f,1)' in bodies[0x49e470] and 'FUN_004919f0(0x19,1)' in bodies[0x49e470]
    for addr in (0x491c30,0x496c30):assert '*(undefined4 *)(param_1 + 0x2c4) = 0;' in bodies[addr]
    selected=(0x48bec0,0x48bf30,0x48c150,0x48c260,0x48ce00,0x491bc0,0x491c30,0x496c30,
              0x495b50,0x4977b0,0x499050,0x499980,0x49cdf0,0x49d110,0x49e470,0x4a1cf0)
    function_sources={}
    for addr in selected:
        path=a.out/f'{addr:08X}.cpp';path.write_text(bodies[addr],encoding='utf-8');function_sources[f'{addr:08X}']=sha(path)
    raw=exe.read_bytes()
    absolute_entry_references={f'{addr:08X}':[m.start() for m in re.finditer(re.escape(struct.pack('<I',addr)),raw)] for addr in (0x49cdf0,0x4919f0)}
    report=dict(scope=__doc__,original_sha256=EXE_SHA,targets=TARGETS,groups=groups,native_cases=native_cases,
        whole_first_flag_bank_writers=bank_writes,cross_character_flag_producers=[],hit_recipient_writes_to_attacker=cross_flags,
        cross_numeric_writes_to_attacker=cross_numeric,direct_move_entry_callers=entries,direct_flag_setter_callers=setters,
        absolute_entry_references=absolute_entry_references,function_sha256=function_sources,sources=sources,
        engine_review=dict(numeric_initialization='00491BC0 copies the character definition defaults',
            flag_initialization='00491C30 and 00496C30 clear the authored flag bank',
            direct_flag_setters='0049E470 calls 004919F0 only for bits31 and25',
            training_flags='00499050 ORs bits20/21 and otherwise saves/restores the same actor bank',
            forced_reaction='004977B0 installs the fixed Throw_Stun definition',
            ordinary_entries='00499980 installs a selected link or authored successor and immediately runs 0049A7F0',
            slot50_correction='004A1CF0 reads slot50 for rendering; it is not a named move request'),
        source_limits='Authored graph plus reviewed engine entry/writer functions in the supplied build. No claim against arbitrary memory editing, modified data or external save-state injection.',
        legal_positive_entries=0,new_implementations=0,existing_bodies_require_separate_revalidation=True)
    (a.out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print('14 destinations; 6 shared blocker classes; native cases',len(native_cases),'; legal positive entries 0; new implementations 0')


if __name__=='__main__':main()
