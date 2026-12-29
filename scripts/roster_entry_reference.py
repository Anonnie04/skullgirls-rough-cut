"""Non-mutating original move-entry observations for a paired input stream."""
import struct


class EntryReference:
    def __init__(self, oracle):
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import UC_X86_REG_ECX
        self.oracle=oracle;self.points={};self.events=[];self.tick=-1
        cpu=oracle.native.cpu
        self.cpu=getattr(cpu,'cpu',cpu)
        participants=oracle.collision.participants
        def create(*args,**kwargs):
            self.points.clear()
            pair=participants(*args,**kwargs)
            self.points.update({p.actor:(side,p.tables) for side,p in enumerate(pair)})
            return pair
        oracle.collision.participants=create
        def entered(cpu,address,size,user):
            actor=cpu.reg_read(UC_X86_REG_ECX)
            if self.tick<0 or actor not in self.points:return
            side,table=self.points[actor]
            definition=struct.unpack('<I',cpu.mem_read(actor+0x2ec,4))[0]
            self.events.append((self.tick,side,table.indices[definition]))
        self.hook=self.cpu.hook_add(UC_HOOK_CODE,entered,begin=0x49cdf0,end=0x49cdf0)

    def run(self,case):
        from filia_reference import UnsupportedTransition
        self.events=[];self.tick=-1;frames=[];reason=None
        try:
            stream=iter(self.oracle.run_case(case))
            for self.tick in range(len(case['frames'])):frames.append(next(stream))
        except UnsupportedTransition as error:reason=str(error)
        return frames,reason,self.events
