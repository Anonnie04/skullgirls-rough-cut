"""Explain every destination missing from the frozen positive-display survey.

Read the installed move tables and the address-pinned decompilation. Preserve
every incoming ordinal, condition, record, child request and callback. Generated
reports are local original-derived material, not new gameplay acceptance.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import struct

from roster_inventory import CHARACTERS, load_table

EXE_SHA = 'c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509'
FOIT_SHA = '2fd9bd524ca89732776575eea2d2ea6db16280a1404224d6e6c77cc65237bb20'
ENGINE = {
    '004985c0': ('Ordered command selection, buffering, cancellation and priority', 'src/cerebella.hpp; character adapters; src/main_menu.cpp'),
    '0046dc00': ('Buffered command search', 'src/foit_script.cpp: match_foit_condition'),
    '0046dd60': ('Direction/button/hold/rejection history matching', 'src/foit_script.cpp: matches_command'),
    '0048bec0': ('Select self, owner, opponent, capture, contact or spawner', 'src/foit_script.cpp; src/foit_effects.hpp'),
    '0048bf30': ('Read a literal, slot, flag, global or related-entity operand', 'src/foit_script.cpp: read_operand; adapter binding'),
    '0048c0d0': ('Read original definition defaults', 'src/foit_script.cpp: apply_foit_capture_expression'),
    '0048c150': ('Write a writable slot, bit, flag word or global', 'src/foit_script.cpp: assign_with_bits'),
    '0048c260': ('Arithmetic and engine-query assignment dispatcher', 'src/foit_script.cpp: assign_with_bits'),
    '0048ce00': ('Comparison dispatcher', 'src/foit_script.cpp: compare'),
    '004918c0': ('Execute linked assignment nodes in order', 'src/foit_script.cpp: apply_foit_script'),
    '00491b40': ('Authored plus actor-specific move-category membership', 'src/foit_script.cpp: compare; character/effect bindings'),
    '00491b80': ('Character palette index plus one; zero for noncharacters', 'src/foit_script.cpp: foit_palette_matches'),
    '00491ba0': ('Test pending native hit pointer', 'src/foit_script.cpp: native_hit_pending; character adapters'),
    '004971f0': ('Transformed named sprite point', 'src/foit_script.cpp: foit_named_point'),
    '004978c0': ('Record execution and hit/capture callbacks', 'src/cerebella.hpp; character adapters; src/main_menu.cpp'),
    '00498ae0': ('Actor update and reaction/movement phases', 'src/main_menu.cpp'),
    '0049a7f0': ('Apply record and enabled variants, motion and contact properties', 'src/cerebella.hpp; src/foit_effects.hpp'),
    '0049a260': ('Child allocation/initialization', 'src/foit_effects.hpp; src/main_menu.cpp'),
    '0049cdf0': ('Move entry/reset and authored successor state', 'src/cerebella.hpp: start; character/effect adapters'),
    '0049e470': ('Contact response and authored hit scripts', 'src/main_menu.cpp; src/foit_damage.cpp'),
    '0069dc70': ('Search authored and actor/move-specific category vectors', 'src/foit_script.hpp: categories'),
    '0069dd30': ('Insert a unique actor/move category and return whether inserted', 'src/foit_script.cpp: operations 0x76/0x77'),
    '005a6a90': ('Stage team handoff and combo-state transfer', 'src/main_menu.cpp; deferred regular-tag candidate'),
}


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def key(value): return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(path,value,compact=False):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=None if compact else 2,
                               separators=(',',':') if compact else None)+'\n',encoding='utf-8')


def expressions(value,path=''):
    if isinstance(value,dict):
        for k,v in value.items(): yield from expressions(v,path+'/'+k)
    elif isinstance(value,list):
        if (len(value)==5 and type(value[0]) is int and type(value[1]) is bool and
                all(isinstance(v,list) and len(v)==2 for v in value[2:])):
            yield path,value
        else:
            for i,v in enumerate(value): yield from expressions(v,path+'/'+str(i))


def operand(value):
    flags,bits=value
    if flags==0:
        number=struct.unpack('<f',struct.pack('<I',bits))[0]
        return f'f32({number!r}; bits=0x{bits:08x})'
    if flags==0x24:return f'word(0x{bits:08x})'
    if flags==4:return f'original_random({operand([0,bits])})'
    if flags==2:return f'global_slot[0x{bits:x}]'
    relation={1:'self',9:'owner',0x11:'opponent',0x19:'opponent.opponent',0x41:'captured',
              0x49:'owner.captured',0x81:'last_contact',0x91:'spawner'}
    if flags in relation:return f'{relation[flags]}[0x{bits:x}]'
    bit_relation={0x20:'self',0x28:'owner',0x30:'opponent',0x38:'opponent.opponent',
                  0x60:'captured',0x68:'owner.captured',0xa0:'last_contact',0xb0:'spawner'}
    if flags in bit_relation:
        index=struct.unpack('<f',struct.pack('<I',bits))[0]
        return f'{bit_relation[flags]}.bit[{index!r}]'
    return f'original_operand(flags=0x{flags:02x},word=0x{bits:08x}; FUN_0048bf30/0048c150)'


def describe(e):
    op,test,a,b,c=e; A,B,C=map(operand,(a,b,c))
    if test:
        binary={0x10:'<',0x11:'>',0x12:'==',0x13:'>=',0x14:'<=',0x15:'!=',0x16:'word==',0x17:'word!='}
        if op in binary:return f'{A} {binary[op]} {C}'
        if op==0x18:return f'operands_resolve({A}, {C})  // original always-true comparison'
        if op in (0x20,0x21):return f'{"not " if op==0x21 else ""}category_of_entity_move({A}).contains({C})'
        if op==0x2a:return f'entity({A}).pending_hit != null'
        if op==0x32:return f'palette_number(entity({A})) == trunc({C})'
        if op==0x33:return f'FUN_005ba0d0() == {C}'
        if op==0x34:return 'global_byte[0x00c5ea4b] != 0'
        if op==0x35:return f'valid_side(entity({A})) and FUN_005baad0(side(entity({A})))'
        if op==0x36:return f'(entity({A}).class_byte ? entity({A}).definition[0x35c] : 0) == trunc({C})'
        if 0x41<=op<=0x72:
            cmp=['==','<','>','<=','>='][(op-0x41)//10]
            return f'decimal_digit(trunc({A}),{(op-0x41)%10}) {cmp} trunc({C})'
        return f'UNRESOLVED_COMPARISON_0x{op:02x}({A},{C}); inspect FUN_0048ce00'
    binary={2:'+',3:'-',4:'*',5:'/',0x0b:'max',0x0c:'min',0x1c:'integer_or',0x1d:'integer_and',
            0x1e:'integer_remainder',0x22:'pow',0x23:'==',0x24:'!=',0x25:'<'}
    if op==0:return 'no_operation_with_original_diagnostic()'
    if op==1:return f'{C} = {A}'
    if op in binary:return f'{C} = {binary[op]}({A}, {B})'
    unary={6:'abs',7:'trunc',8:'definition_default',9:'sin_degrees',10:'cos_degrees',0x1f:'sqrt',0x75:'acos_degrees'}
    if op in unary:return f'{C} = {unary[op]}({A})'
    if op==0x0d:return f'{C} = zero_vector({A},{B}) ? +0 : atan2_degrees({B},{A})'
    if op in (0xe,0xf):return f'if {B} {"!=" if op==0xe else "=="} 0: {C} = {A}'
    if op==0x18:return 'return_without_assignment()  // arithmetic no-op branch'
    if op in (0x19,0x1a):return f'{C} = captured_sprite.transformed_point({A}).{"x" if op==0x19 else "y"}'
    if op==0x1b:return f'{C} = current_palette_rgb(index=trunc({A}),channel=trunc({B}))'
    if op in (0x26,0x27):return f'{C} = {"not " if op==0x27 else ""}category_of_entity_move({A}).contains({B})'
    if op in (0x28,0x29,0x2c,0x2d):return f'{C} = entity({A}).{"transformed" if op<0x2c else "raw"}_point({B}).{"y" if op in (0x29,0x2d) else "x"}'
    if op in (0x2a,0x2b):return f'{C} = {"consume" if op==0x2b else "test"}_pending_hit(entity({A}))'
    if op==0x2e:return f'{C} = original_team_scan(side(entity({A})), actor_flag_367_bit0_and_category_exclusion)'
    if op==0x2f:return f'{C} = any(original_team_order(side(entity({A}))), member => FUN_0069dc70({B},member))'
    if op==0x30:return f'{C} = valid_side(entity({A})) ? game[0x2ae0 + 4*(side-1)] : 0'
    if op==0x31:return f'{C} = entity({A}).class_byte ? FUN_004a46f0(entity({A}),trunc({B})) : 0'
    if op in (0x32,0x33,0x34,0x35,0x36):
        return f'{C} = original_assignment_query_0x{op:02x}({A},{B}); see FUN_0048c260 case 0x{op:02x}'
    if 0x37<=op<=0x40:return f'{C} = decimal_digit(trunc({A}),{op-0x37})'
    if 0x41<=op<=0x72:return f'{C} = {describe([op,True,a,b,b])}'
    if op==0x73:return f'{C} = (1-old({C}))*{A} + old({C})*{B}'
    if op==0x74:return f'{C} = {A} == {B} ? 0 : (old({C})-{A})/({B}-{A})'
    if op==0x76:return f'{C} = insert_unique(entity({A}).dynamic_categories[move_index({A})],{B})'
    if op==0x77:return f'{C} = remove_existing(entity({A}).dynamic_categories[move_index({A})],{B})'
    return f'UNRESOLVED_ASSIGNMENT_0x{op:02x}({A},{B},{C}); inspect FUN_0048c260'


class Writer:
    def __init__(self,table):self.table=table;self.conditions={};self.ops=Counter()
    def cond(self,c):
        ident=key(c);self.conditions[ident]=c;return 'condition_'+ident[:16]
    def script(self,rows,indent):
        return [indent+describe(e) for e in rows]
    def frame(self,f,indent='    '):
        out=[indent+f'record_properties(serialized=0x{f.get("serialized_flags",0):x}, script_flags=0x{f["flags"]:x})']
        if 'sprites' in f:out.append(indent+f'sprite_layers = {f["sprites"]}')
        if 'draw_layer' in f:out.append(indent+f'draw_layer = {f["draw_layer"]}')
        out+=self.script(f['script'],indent)
        if f['clear_hit']:out.append(indent+'clear_active_hit_descriptor()')
        if f['hit']:
            hit=dict(f['hit']);scripts=hit.pop('scripts')
            out.append(indent+'install_hit_descriptor('+json.dumps(hit,separators=(',',':'))+')')
            for i,script in enumerate(scripts):
                if script:out.append(indent+f'on_hit_script[{i}]:');out+=self.script(script,indent+'    ')
        for spawn in f['spawns']:
            out.append(indent+f'spawn_child({spawn["child"]}, x={spawn["x"]}, y={spawn["y"]}, flags=0x{spawn["flags"]:x}):')
            out+=self.script(spawn['script'],indent+'    ')
        for sound in f['sounds']:out.append(indent+f'emit_authored_sound_event(0x{sound:08x})')
        if f['destroy']:out.append(indent+'request_entity_destruction()')
        for i,v in enumerate(f.get('variants',[])):
            out.append(indent+f'variant[{i}] if {self.cond(v["condition"])}:')
            if v['duration'] is not None:out.append(indent+f'    record_duration = {v["duration"]}')
            out+=self.frame(v,indent+'    ')
        return out
    def move(self,m):
        out=[f'move {m["index"]} {m["name"]}:',
             f'  on_entry: clear_dynamic_categories(self, move={m["index"]})  // FUN_0049cdf0; includes self links',
             f'  authored_categories = {[hex(t) for t in m["categories"]]}','  entry_script:']
        out+=self.script(m['script'],'    ')
        out.append('  ordered_outgoing_links:')
        for ordinal,edge in enumerate(m['transitions']):
            out.append(f'    [{ordinal}] if {self.cond(edge["condition"])}: request_move({edge["target"]})')
        if m['tick']:
            out.append(f'  tick_override if {self.cond(m["tick"]["condition"])}:')
            out+=self.frame(m['tick']['frame'])
        for i,f in enumerate(m['frames']):
            out.append(f'  record[{i}] duration={f["ticks"]}:')
            out+=self.frame(f)
        out.append(f'  authored_successor = {m["successor"]}')
        return '\n'.join(out)+'\n'
    def condition_text(self):
        out=['# Exact input conditions','',
             'Steps run from trigger toward older history, using the original 0046dc00/0046dd60 matcher.',
             'Direction and button values retain their original encoding. Raw conditions are in conditions.json.',
             'A matching predicate does not by itself prove that its incoming ordinal wins native priority.','']
        for digest,c in sorted(self.conditions.items()):
            out += [f'## condition_{digest[:16]}','',f'window={c["window"]}; buffer={c["buffer"]}; flags=0x{c["flags"]:x}','', '```text']
            for label,s in [(f'step[{i}]',s) for i,s in enumerate(c['steps'])]+([('reject',c['reject'])] if c['reject'] else []):
                out.append(f'{label}: directions={s["directions"]}; buttons={s["buttons"]}; hold={s["hold"]}; invert={s["invert"]}')
                out += ['    require '+describe(e) for e in s['tests']]
            out += ['```','']
        return '\n'.join(out)


def blockers(row,move):
    issues=[];ops={e[0] for _,e in expressions(move)}
    if 0x2f in ops:issues.append('FUN_0048c260 case 0x2f needs the original team-order and dynamic category registry across all members; shared runtime has no equivalent team query.')
    if 0x36 in ops:issues.append('FUN_0048ce00 case 0x36 reads entity +330 -> +35c. This definition context is not published to the current script evaluator.')
    if row['immediate_dispatch_unproved']:issues.append(f'Immediate destination: {len(row["immediate_dispatch_unproved"])} existing positive trials show a successor but do not record the selected incoming ordinal.')
    route=row['route']
    context={
        'team':'Needs live roster order, outgoing/incoming actors, meter, retained resources and combo/capture handoff; candidate24 is still separate.',
        'assist-dispatch':'Needs actual reserve selection, configured assist ordinal and full travel/contact/interruption/departure.',
        'recovery-or-burst':'Needs an earned knockdown/OTG/burst opportunity and original recovery clock, not just prepared slots.',
        'defense':'Needs original contact/blockstun/pushblock state and timing boundaries.',
        'intro':'Needs original entrance selection, held inputs, attachments and presentation timeline.',
        'stance':'Needs legal entry and resource/stance state before checking incoming priority and cancels.',
    }
    if route in context:issues.append(context[route])
    flags={o[0] for _,e in expressions(move) for o in e[2:]}
    if flags & {0x41,0x49,0x60,0x62,0x68}:issues.append('Linked capture/owner-capture context must exist at the exact native script phase.')
    if flags & {0x81,0x91,0xa0,0xa2,0xb0,0xb2}:issues.append('Last-contact/spawner entity and deferred owner writes require a complete live object timeline.')
    if any(f['spawns'] or any(v['spawns'] for v in f['variants']) for f in move['frames']):
        issues.append('Child birth, lifetime and contacts must be compared with original scene scheduling; child definitions are retained below.')
    issues.append('The bound bank has no positive visible trace for this destination. Existing interpreter support is not sufficient to mark its complete legal-input behavior implemented/verified.')
    return issues


def audit_character(slug,table,coverage,out):
    writer=Writer(table);folder=out/slug;folder.mkdir(parents=True,exist_ok=True)
    rows=[];destinations=[r for r in coverage['destinations'] if not r['positive_display_trials']]
    for row in destinations:
        target=row['target'];m=table['moves'][target]
        if m['name']!=row['name'] or m['index']!=target:raise ValueError(f'{slug}:{target}: table identity changed')
        incoming=[]
        for link in row['incoming']:
            edge=table['moves'][link['source']]['transitions'][link['ordinal']]
            if edge['target']!=target or edge['condition']!=link['condition']:raise ValueError('Ordered original link changed')
            incoming.append(dict(source=link['source'],name=link['source_name'],ordinal=link['ordinal'],condition=writer.cond(edge['condition'])))
        blocked=blockers(row,m)
        nodes=list(expressions(m))
        operations=Counter(f'0x{e[0]:02x}:{"compare" if e[1] else "assign"}' for _,e in nodes)
        reads=sorted({operand(o) for _,e in nodes for o in (e[2],e[4] if e[1] else e[3]) if o[0] not in (0,0x24)})
        writes=sorted({operand(e[4]) for _,e in nodes if not e[1]})
        calls={'004985c0','0046dc00','0046dd60','0048bec0','0048bf30','0048c150','0048c260','0048ce00','0049cdf0','0049a7f0'}
        if any(e[0] in (0x20,0x21,0x26,0x27,0x2f) for _,e in nodes):calls.update(('00491b40','0069dc70'))
        if any(e[0] in (0x76,0x77) for _,e in nodes):calls.update(('0069dd30','0069dc70'))
        if any(e[0]==8 for _,e in nodes):calls.add('0048c0d0')
        if any(e[0]==0x32 for _,e in nodes):calls.add('00491b80')
        if any(e[0] in (0x2a,0x2b) for _,e in nodes):calls.add('00491ba0')
        if row['route'] in ('team','assist-dispatch'):calls.add('005a6a90')
        code=writer.move(m)
        path=folder/f'{target:04d}.md'
        text=[f'# {slug} {target}: {m["name"]}','',
              '**Disposition: original-derived pseudocode; full runtime acceptance remains open.**','',
              f'Route: {row["route"]}. Original table pointer: `/moves/{target}`. Authored successor: {m["successor"]}.','',
              'The existing table interpreter already executes this data. This report is not a claim that the move was newly implemented.',
              'Shared command, record and script functions are indexed in [original functions](../native-functions/index.md).',
              'Exact conditions are in [conditions.md](conditions.md); [root callbacks](root-callbacks.md) and [child behavior](children.md) retain entity-level dependencies.','',
              'Original functions used by this state: '+', '.join(f'[{a}](../native-functions/{a}.cpp)' for a in sorted(calls))+'.','',
              'State reads: '+', '.join('`'+s+'`' for s in reads)+'.','',
              'State writes: '+', '.join('`'+s+'`' for s in writes)+'.','',
              '## Blockers / remaining integration','']+['- '+s for s in blocked]+['','## Original behavior','', '```text',code.rstrip(),'```','',
              '## Incoming links (source and original ordinal)','',
              'These are all incoming input-reading links. Their ordinals retain priority relative to other links in each source; do not evaluate this filtered list as a replacement dispatcher.','']
        text += [f'- {l["source"]} `{l["name"]}` ordinal {l["ordinal"]}: `{l["condition"]}`' for l in incoming]
        path.write_text('\n'.join(text)+'\n',encoding='utf-8')
        rows.append(dict(character=slug,target=target,name=m['name'],route=row['route'],
                         disposition='pseudocode_pending_live_integration',blockers=blocked,
                         original_move_sha256=key(m),pseudocode=path.relative_to(out).as_posix(),
                         pseudocode_sha256=sha(path),incoming=incoming,
                         native_functions=sorted(calls),operation_counts=dict(operations),state_reads=reads,state_writes=writes,
                         original_positive_target_trials=row['positive_target_trials'],
                         full_acceptance=False))
    # Children are shared dependencies, not additional accepted destinations.
    child_text=['# Original child definitions','',
                'All installed child tables are included so a spawn or contact callback never points to an unexplained child body.','']
    def children(t,where):
        for i,child in enumerate(t['children']):
            label=where+f'/children/{i}'
            child_text.extend([f'## {label}: {child["entity_name"]}','','```text',
                               'initial_slots = '+json.dumps(child['initial'],separators=(',',':'))])
            for n,script in enumerate(child.get('entity_scripts',[])):
                child_text.append(f'entity_callback[{n}]:');child_text.extend(writer.script(script,'    '))
            for move in child['moves']:child_text.append(writer.move(move))
            child_text.extend(['```','']);children(child,label)
    children(table,'root')
    (folder/'children.md').write_text('\n'.join(child_text)+'\n',encoding='utf-8')
    root_text=['# Original root initialization and callbacks','',
               'Callback indices retain the original table order; the engine determines when each is invoked.','',
               '```text','initial_slots = '+json.dumps(table['initial'],separators=(',',':'))]
    for i,script in enumerate(table.get('entity_scripts',[])):
        root_text.append(f'entity_callback[{i}]:');root_text.extend(writer.script(script,'    '))
    root_text.extend(['```',''])
    (folder/'root-callbacks.md').write_text('\n'.join(root_text)+'\n',encoding='utf-8')
    (folder/'conditions.md').write_text(writer.condition_text()+'\n',encoding='utf-8')
    save(folder/'conditions.json',writer.conditions,compact=True)
    save(folder/'destinations.json',rows)
    # Preserve all original root definitions to resolve source/target links outside this finite queue.
    save(folder/'original-table.json',table,compact=True)
    return rows


def original_functions(export,out):
    text=export.read_text(encoding='utf-8')
    if EXE_SHA not in text[:300]:raise ValueError('Unpinned decompilation')
    split=re.split(r'(?m)^// ([0-9a-fA-F]{8}) [^\n]*\n',text)
    bodies={split[i].lower():split[i+1] for i in range(1,len(split),2)}
    folder=out/'native-functions';folder.mkdir(parents=True,exist_ok=True)
    result={};index=['# Original function bodies','',
                       'Recovered from the pinned user-provided executable. Decompiler types and calling conventions remain estimates; these files are not compilable replacements.',
                       'Porting requires preserving native data layout, entity relations and update order.','',
                       '| Address | Responsibility | Existing host path |','| --- | --- | --- |']
    for address,(what,host) in ENGINE.items():
        body=bodies.get(address)
        if body is None:raise ValueError('Missing original function '+address)
        p=folder/(address+'.cpp');p.write_text('// '+address+'; original executable '+EXE_SHA+'\n'+body,encoding='utf-8')
        result[address]=dict(purpose=what,host=host,body_sha256=sha(p),
                             calls=sorted(set(re.findall(r'FUN_([0-9a-fA-F]{8})',body))))
        index.append(f'| [{address}]({address}.cpp) | {what} | `{host}` |')
    (folder/'index.md').write_text('\n'.join(index)+'\n',encoding='utf-8')
    save(folder/'index.json',result);return result


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--coverage',type=Path,default=Path('build/roster-move-coverage62'))
    cli.add_argument('--tables',type=Path,help='Reuse current extracted tables; verified against each frozen incoming edge')
    cli.add_argument('--dump',type=Path,default=Path('build/roster-c64-firstpass/skullgirls-foit-dump.exe'))
    cli.add_argument('--data',type=Path,default=Path('runtime/data02'))
    cli.add_argument('--exe',type=Path,default=Path('../steamapps/common/Skullgirls/SkullGirls.exe'))
    cli.add_argument('--export',type=Path,default=Path('output/SkullGirls.cpp'))
    cli.add_argument('--out',type=Path,required=True)
    a=cli.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    if sha(a.exe)!=EXE_SHA or sha(a.data/'characters-foits.gfs')!=FOIT_SHA:raise ValueError('Original data identity changed')
    native=original_functions(a.export,a.out);rows=[];sources={}
    summary=json.loads((a.coverage/'summary.json').read_bytes())
    for slug in CHARACTERS:
        p=a.coverage/(slug+'.json')
        if sha(p)!=summary['fighters'][slug]['sha256']:raise ValueError('Frozen coverage changed: '+slug)
        c=json.loads(p.read_bytes());sources[str(p)]=sha(p)
        t=json.loads((a.tables/(slug+'.json')).read_bytes()) if a.tables else load_table(slug,a.dump.resolve(),a.data.resolve())
        batch=audit_character(slug,t,c,a.out);rows+=batch
        print(slug,len(batch),'destinations explained',flush=True)
    identities={(r['character'],r['target']) for r in rows}
    if len(rows)!=1644 or len(identities)!=1644:raise ValueError('Expected exactly the 1,644 unique residual destinations')
    totals=Counter(r['character'] for r in rows)
    report=dict(scope='All 1,644 frozen destinations lacking positive display; original-derived pseudocode and dependency audit',
                destination_count=len(rows),characters=dict(totals),routes=dict(Counter(r['route'] for r in rows)),
                dispositions=dict(Counter(r['disposition'] for r in rows)),original_sha256=EXE_SHA,foit_sha256=FOIT_SHA,
                export_sha256=sha(a.export),dump_sha256=sha(a.dump),generator_sha256=sha(__file__),
                sources=sources,native_functions=native,full_character_acceptance=False)
    save(a.out/'summary.json',report);save(a.out/'destinations.json',rows)
    index=['# The 1,644 destination pass','',
           'Every destination has original-derived pseudocode, all incoming input ordinals, exact conditions, records, child definitions and explicit remaining blockers.',
           '**This completes the finite pseudocode fallback inventory. It does not certify 1,644 new runtime implementations or full character parity.**','',
           'Shared runtime category insertion/removal was identified for porting in this pass; see the tracked destination audit document for its validation.',
           '[Original function map](native-functions/index.md) · [Machine-readable results](summary.json)','',
           '| Character | Target | Destination | Route |','| --- | ---: | --- | --- |']
    for r in rows:index.append(f'| {r["character"]} | {r["target"]} | [{r["name"]}]({r["pseudocode"]}) | {r["route"]} |')
    (a.out/'index.md').write_text('\n'.join(index)+'\n',encoding='utf-8')
    print('TOTAL',len(rows),'unique destinations; full character acceptance remains open')

if __name__=='__main__':main()
