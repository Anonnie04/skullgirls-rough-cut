"""Execute the original release and movement functions with armor still present.

This isolates 00497850's capture-link contract; it does not claim full-match
native parity. No engine function is replaced or hooked out of execution.
"""
import argparse
import hashlib
import json
from pathlib import Path
from original_ai_contract import Native, EXE, SHA
from unicorn.x86_const import (UC_X86_REG_ECX, UC_X86_REG_ESP, UC_X86_REG_EIP,
                               UC_X86_REG_ESI, UC_X86_REG_EDI, UC_X86_REG_EBP,
                               UC_X86_REG_XMM1, UC_X86_REG_XMM2)


class ReleaseNative(Native):
    def hook(self,cpu,address,size,user):
        if address in (0x497850,0x49c7b0,0x49c840):self.visited.add(address)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    n=ReleaseNative();cases=[]
    for armor in (0,1,3,10):
        for facing in (-1,1):
            for linked in (False,True):
                n.reset();n.visited=set();victim=n.actor;owner=n.pool
                n.put(victim+0x334,'I',owner if linked else 0)
                n.put(owner+0x338,'I',victim if linked else 0)
                n.put(owner+0x2dc,'I',17 if linked else 0)
                n.put(victim+0x28,'f',float(linked));n.put(victim+0x1ec,'f',armor)
                n.put(victim+0xe0,'f',facing);n.put(victim+0x2f4,'ff',1500,64)
                n.put(victim+0x328,'ff',12*facing,0)
                n.put(n.stack,'II',n.stop,owner)
                n.cpu.reg_write(UC_X86_REG_ESP,n.stack);n.cpu.reg_write(UC_X86_REG_ECX,victim)
                n.cpu.emu_start(0x497850,n.stop,count=20000)
                assert n.reg(UC_X86_REG_EIP)==n.stop
                actual=dict(captured=n.get(victim+0x28,'f'),owner_link=n.get(victim+0x334),
                            victim_link=n.get(owner+0x338),attachment=n.get(owner+0x2dc),
                            armor=n.get(victim+0x1ec,'f'),x=n.get(victim+0x2f4,'f'))
                assert actual==dict(captured=0,owner_link=0,victim_link=0,attachment=0,
                                    armor=armor,x=1500+(12*facing if linked else 0)),actual
                assert n.visited==({0x497850,0x49c7b0,0x49c840} if linked else {0x497850})
                cases.append(dict(armor=armor,facing=facing,linked=linked,result=actual,
                                  executed=[f'{address:08X}' for address in sorted(n.visited)]))
    countdowns=[]
    for stop in (1,4,8,20):
        n.reset();n.visited=set();n.put(n.actor+0xd0,'f',stop)
        n.cpu.reg_write(UC_X86_REG_ESI,n.actor);n.cpu.reg_write(UC_X86_REG_EDI,n.actor)
        n.cpu.reg_write(UC_X86_REG_ECX,1);n.cpu.reg_write(UC_X86_REG_EBP,n.stack)
        n.cpu.reg_write(UC_X86_REG_ESP,n.stack-0x800)
        n.cpu.reg_write(UC_X86_REG_XMM1,0);n.cpu.reg_write(UC_X86_REG_XMM2,0x3f800000)
        values=[]
        for _ in range(stop):
            n.cpu.emu_start(0x499a61,0x499ab2,count=1000)
            assert n.reg(UC_X86_REG_EIP)==0x499ab2
            values.append(n.get(n.actor+0xd0,'f'))
        assert values==list(range(stop-1,-1,-1))
        countdowns.append(dict(function='00499980',block=['00499A61','00499AB2'],initial=stop,values=values))
    report=dict(original=str(EXE),original_sha256=SHA,script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                passed=len(cases)+len(countdowns),failed=0,cases=cases,countdowns=countdowns)
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(len(cases),'original release/armor and',len(countdowns),'hitstop contracts passed')


if __name__=='__main__':main()
