"""Original point-to-own-tear contacts, absent from the older projectile fixture.

The original recipient scan includes the owner's point attack as well as shots.
Use actual root descriptors and live tear actors; never synthesize an explosion.
"""
import struct
from filia_reference import UnsupportedTransition
from roster_projectiles import _Batch, _Tear
from roster_tear_chain import _geometry, _pending
from roster_contacts import _pack


def strike(scene, source, target):
    from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EIP, UC_X86_REG_ESP
    n, cpu = scene.native, scene.cpu
    hit, descriptor = source.hit, source.actor + 0xc00
    if hit['child_on_hit'] != -2 or hit['height'] & 4:
        raise UnsupportedTransition('point-to-tear capture or spawn-on-hit descriptor')
    n.put(descriptor, 'IfHhHHH8B', hit['effect'], hit['minimum_scaling'], hit['stun'],
          hit['child_on_hit'], hit['damage'], hit['chip'], hit['stop'], hit['reaction'],
          hit['height'], *hit['responses'], hit['strength'],
          (hit['hit_flags'] >> 5) | ((hit['extra_flags'] & 31) << 3))
    n.put(descriptor + 0x2c, 'f', hit['meter'])
    cpu.mem_write(descriptor + 0x340, bytes(0x80))
    n.put(descriptor + 0x1c, '2I', descriptor + 0x340, descriptor + 0x380)
    _pack(n, descriptor, hit)
    _geometry(scene, source, 0)
    # _geometry's old caller only passed children. This is the real point.
    n.put(source.actor + 0x2d0, 'B', 1)
    _geometry(scene, target, 1)
    n.put(source.actor + 0x378, 'I', descriptor)
    n.put(target.actor + 0x364, 'B', 0)
    n.put(target.actor + 0x366, 'B', 64)
    n.put(target.actor + 0x378, 'I', 0)
    output = scene.scratch + 0x4100
    n.put(0, 'I', 0)
    cpu.mem_write(output, bytes(20))
    n.put(n.stack, '7I', n.stop, target.actor, output, output+8, output+12, output+16, 1)
    cpu.reg_write(UC_X86_REG_ECX, source.actor)
    cpu.reg_write(UC_X86_REG_ESP, n.stack)
    cpu.emu_start(0x49e470, 0x4a1269, count=250000)
    if cpu.reg_read(UC_X86_REG_EIP) != 0x4a1269:
        raise UnsupportedTransition('unexpected point-to-tear contact exit')
    if not cpu.reg_read(UC_X86_REG_EAX) & 255:
        return False
    contact, = struct.unpack('<I', cpu.mem_read(target.actor + 0x2e0, 4))
    if (cpu.mem_read(output+16, 1)[0] or contact != source.actor or
            cpu.mem_read(target.actor+0x366, 1)[0] & 3 != 1):
        raise UnsupportedTransition('unmodeled point-to-tear impact: '
            f'aux={cpu.mem_read(output+16,1)[0]}, contact={contact:#x}, source={source.actor:#x}, '
            f'flags={cpu.mem_read(target.actor+0x366,1)[0]:#x}, stop={target.slot(0x34)}')
    return True


def configure(oracle):
    scene=oracle.collision
    if not getattr(scene,'_point_tears',False):
        separate=scene.separate
        def resolve(first,second):
            # The stage checks +340, fixed before the recipient scan.
            # A point's contact with the enemy may assign new slot34 in
            # that scan, without making its other recipients frozen.
            scene._point_tear_active={p.actor:not p.slot(0x34) for p in (first,second)}
            separate(first,second)
        scene.separate=resolve
    scene._point_tears = True
    if getattr(_Batch, '_point_tears_installed', False):
        return
    ordinary = _Batch.contacts

    def contacts(batch):
        ordinary(batch)
        if not getattr(batch.scene, '_point_tears', False) or batch.owner is None:
            return
        source = batch.pair[batch.owner]
        if (source.tables.arguments[2] != 'parasoul' or not source.hit or
                not batch.scene._point_tear_active.get(source.actor,False)):
            return
        # A point's stamp is per recipient: hitting the enemy point does
        # not consume its separate opportunity against its own tear.
        for target in batch.objects:
            if (isinstance(target, _Tear) and target.alive and target.child == 34
                    and target.current in (2, 9) and target.pose > 1
                    and batch.scene.geometry(target)[1] and not target.slot(6)
                    and not batch.scene.cpu.mem_read(target.actor+0x366, 1)[0] & 1):
                if strike(batch.scene, source, target):
                    # 00499A80..00499A89 bypasses the frozen branch for a
                    # pending hit when actor364 bit4 is clear. The settled
                    # tear has that flag clear, even when 0049E470 gave it
                    # positive slot34. Its ignition record decides the stop.
                    _pending(batch.scene, target)
    _Batch.contacts = contacts
    _Batch._point_tears_installed = True
