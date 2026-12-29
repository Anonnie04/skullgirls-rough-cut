"""Inventory the remaining original prerequisites without awarding gameplay credit.

Self writes inside a spawn initialize the child, and hit scripts execute in the
recipient. Keep those contexts separate rather than mistaking an unrelated
child field or source flag for a producer on the point character.
"""
import hashlib
import json
from pathlib import Path
import struct

from roster_inventory import ROOT

EXPRESSION_CACHE={}


def number(word):
    return struct.unpack('<f',struct.pack('<I',word))[0]


def expressions(node,path=''):
    if isinstance(node,list):
        if len(node)==5 and isinstance(node[1],bool) and isinstance(node[4],list) and len(node[4])==2:
            if not node[1]:yield path,node
        else:
            for i,value in enumerate(node):yield from expressions(value,path+'/'+str(i))
    elif isinstance(node,dict):
        for key,value in node.items():yield from expressions(value,path+'/'+key)


def relation(flags):
    # FUN_0048BEC0 tests these masks in this order.
    if flags&0x18==0x18:return 'opponent.opponent'
    if flags&0x90==0x90:return 'spawner'
    if flags&8:return 'owner.captured' if flags&0x40 else 'owner'
    if flags&0x10:return 'opponent'
    if flags&0x40:return 'captured'
    if flags&0x80:return 'last_contact'
    return 'self'


def context(path):
    return 'hit_recipient' if '/hit/scripts/' in path else 'spawn_child' if '/spawns/' in path else 'child' if path.startswith('/children/') else 'root'


def writes(table,slot,bit=False):
    result=[]
    if id(table) not in EXPRESSION_CACHE:
        EXPRESSION_CACHE[id(table)]=list(expressions(table))
    for path,op in EXPRESSION_CACHE[id(table)]:
        flags,word=op[4]
        if bit:
            if flags&0x27 not in (32,34) or number(word)!=slot:continue
        elif flags&7!=1 or word!=slot:continue
        result.append(dict(path=path,context=context(path),relation=relation(flags),expression=op))
    return result


def incoming(table,targets):
    return [dict(source=m['index'],kind='link',ordinal=i,target=link['target'],condition=link['condition'])
            for m in table['moves'] for i,link in enumerate(m['transitions']) if link['target'] in targets]+[
            dict(source=m['index'],kind='successor',target=m['successor'])
            for m in table['moves'] if m['successor'] in targets]


def main():
    paths=sorted((ROOT/'build/destination-audit/tables').glob('*.json'))
    tables={p.stem:json.loads(p.read_bytes()) for p in paths}
    filia=ROOT/'build/destination-completion/original-filia-tables.json'
    if not filia.exists():raise RuntimeError('Export the original Filia table before auditing cross-character writers')
    paths.append(filia);tables['filia']=json.loads(filia.read_bytes())
    records=[]
    for name,target in (('parasoul',66),('painwheel',68),('eliza',69),('beowulf',69),('annie',68)):
        table=tables[name];all_writes=writes(table,0x7c)
        point=[w for w in all_writes if w['context']=='root' and w['relation'] in ('self','owner')]
        owner=[w for w in all_writes if w['context'] in ('spawn_child','child') and w['relation'] in ('owner','spawner')]
        gates=incoming(table,{target})
        assert table['initial'][0x7c]==0 and not owner
        assert all(w['expression'][0]==8 or w['expression'][:4]==[3,False,[1,124],[0,1065353216]] for w in point)
        assert gates and all(g['kind']=='link' and any([17,True,[1,124],[0,0],[0,0]] in s['tests'] for s in g['condition']['steps']) for g in gates)
        records.append(dict(character=name,targets=[target],finding='zero-default jump allowance; root writers only restore that zero default or subtract one',
                            initial=0,writes=all_writes,incoming=gates))
    for name,targets,cluster in (('parasoul',[206,207,208],set(range(202,209))),('marie',[218],{216,217,218})):
        table=tables[name];edges=incoming(table,cluster)
        external=[edge for edge in edges if edge['source'] not in cluster]
        assert not external
        # Slot50 supplies the renderer's texture override (004A1CF0), not
        # a move request. Native entry callers are audited separately by
        # roster_destination_entry_proof.py.
        records.append(dict(character=name,targets=targets,finding='closed authored entry graph; no external incoming link or successor',
                            cluster=sorted(cluster),incoming=edges))
    for name,targets,bits in (('painwheel',[233,535],[17]),('eliza',[241,242],[28,29])):
        table=tables[name]
        producers={str(bit):writes(table,bit,True) for bit in bits}
        assert all(w['context']=='root' and w['relation']=='self' for group in producers.values() for w in group)
        for bit,group in producers.items():
            assert all(w['expression'][0]==1 and w['expression'][2] in ([0,0],[32,1105199104]) for w in group)
        links=[e for e in incoming(table,set(targets)) if e['kind']=='link']
        gate=[21,True,[32,1099431936],[0,0],[0,0]] if name=='painwheel' else [18,True,[32,1105723392],[0,0],[0,1065353216]]
        assert all(any(gate in step['tests'] and not step['invert'] for step in edge['condition']['steps']) for edge in links)
        records.append(dict(character=name,targets=targets,finding='required flag has no authored setter; Eliza29 copies28 before clearing28',
                            writes=producers,incoming=incoming(table,set(targets))))
    table=tables['annie'];edges=incoming(table,{130});all_writes=writes(table,0xac)
    local=[w for w in all_writes if w['path'].startswith('/moves/128/') and w['context']=='root']
    asynchronous=[w for w in all_writes if w['context'] in ('child','spawn_child') and w['relation'] in ('owner','spawner')]
    assert all(e['kind']=='link' and e['source']==128 for e in edges)
    assert all(any([18,True,[1,172],[0,0],[0,1065353216]] in s['tests'] and not s['invert'] for s in e['condition']['steps']) for e in edges)
    assert len(local)==1 and local[0]['expression']==[1,False,[0,0],[0,0],[1,172]] and not asynchronous
    records.append(dict(character='annie',targets=[130],finding='both incoming links are in128, which clears AC at entry and has no later AC write or child-owner producer',
                        entry_writes=local,all_writes=all_writes,incoming=edges))
    cross=[]
    for name,table in tables.items():
        for bit in (17,28,29):
            for w in writes(table,bit,True):
                if w['relation'] in ('opponent','opponent.opponent','captured','owner.captured') or (
                    w['context']=='hit_recipient' and w['relation'] in ('self','owner')):
                    cross.append(dict(character=name,bit=bit,**w))
    assert not cross
    source=Path(__file__)
    report=dict(scope='Original authored producer audit, not gameplay verification or proof against arbitrary external state injection. These records do not modify the confirmed implementation count.',
                original_executable_sha256=hashlib.sha256((ROOT.parent/'steamapps/common/Skullgirls/SkullGirls.exe').read_bytes()).hexdigest(),
                sources={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [*paths,source]},
                relation_function='0048BEC0',flag_initialization_functions=['00491C30','00496C30'],
                native_review=dict(decompilation_sha256=hashlib.sha256((ROOT/'output/SkullGirls.cpp').read_bytes()).hexdigest(),
                    flag_setter='004919F0; decompiled callers set bits31 and25, neither a required dormant flag',
                    point_flag_writes='00499050 ORs0x300000 (bits20/21); its snapshot path copies existing flags',
                    numeric_writes='No direct actor7C/AC write found in the entity routines; authored generic writes are inventoried above',
                    entry_calls='004977B0 installs Throw_Stun; 00499980 installs authored successors and selected links',
                    limit='Reviewed direct engine writers, not proof against arbitrary save-state injection, mods, or every indirect callback'),
                remaining_native_checks=['dynamic/external entry and engine writes must remain distinguished from authored producer evidence'],
                cross_character_flag_producers=cross,targets=sum(len(r['targets']) for r in records),records=records)
    out=ROOT/'build/destination-completion/original-producer-audit.json'
    out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print('Audited',report['targets'],'destinations; no gameplay credit added')


if __name__=='__main__':main()
