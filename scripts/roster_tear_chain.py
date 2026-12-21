"""Native same-team impacts between Parasoul shots and settled tears."""

import struct

from filia_reference import UnsupportedTransition
from original_camera import OriginalCamera
from roster_contacts import _pack
from roster_projectiles import SPAWNS, _Tear


CHARACTERS = frozenset({"parasoul"})
_ROOTS = frozenset(move for move, child in SPAWNS["parasoul"] if child in (32, 33))


def affects(case, frames=None, reason=None):
    """Remeasure the whole tear family. A previous miss can still hit a helper."""
    if case.get("character") not in CHARACTERS:
        return False
    if not frames or any(case.get(k) in _ROOTS for k in
                         ("source", "source_move", "primary_target", "expected_move")):
        return True
    key = "move" if case.get("player") == 1 else "p2_move"
    return any(row.get(key) in _ROOTS for row in frames)


def _geometry(scene, body, group):
    """Use the same frame pointers and original, untransformed local boxes as a point strike."""
    n, actor = scene.native, body.actor
    x, y = body.x, body.y + n.floor
    n.put(actor + 0x2fc, "ii", int(x), int(y))
    n.put(actor + 0x2f4, "ff", x, y)
    n.put(actor + 0x280, "ff", x, y)
    n.put(actor + 0x346, "H", int(body.slot(5)))
    n.put(actor + 0xbc, "I", OriginalCamera.hash(body.fighter["entity_name"]))
    n.put(actor + 0x2d0, "B", 0)
    geometry = scene.geometry(body)
    n.put(actor + 0x3c4, "4i", *(geometry[2][0] if geometry[2] else (0, 0, 0, 0)))
    sprite = scene.scratch + 0x5000 + group * 0x2000
    start = sprite + 0x100
    end = start + len(geometry[group]) * 16
    if end > sprite + 0x2000:
        raise UnsupportedTransition("tear rectangle storage exhausted")
    for i, box in enumerate(geometry[group]):
        n.put(start + 16*i, "4i", *box)
    n.put(sprite + 0x68 + 12*group, "3I", start, end, end)
    n.put(scene.native_frame(body) + 4, "I", sprite)


def _strike(scene, source, target):
    """Run FUN_0049E470 on two live children, retaining the attacker's point contact."""
    from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EIP, UC_X86_REG_ESP

    n, cpu = scene.native, scene.cpu
    hit, d = source.hit, source.actor + 0xc00
    if (source.child not in (32, 34) or hit["child_on_hit"] != 66
            or hit["hit_flags"] != 27 or hit["height"] & 4
            or target.slot(0x1b) or target.slot(0x1a) or target.slot(6) or target.slot(7)):
        raise UnsupportedTransition("unexpected settled tear contact")
    # Both point and reserve slots are zero on the helper. The actual
    # child-66 test must reject its request. Do not suppress the callback.
    n.put(d, "IfHhHHH8B", hit["effect"], hit["minimum_scaling"], hit["stun"],
          hit["child_on_hit"], hit["damage"], hit["chip"], hit["stop"], hit["reaction"],
          hit["height"], *hit["responses"], hit["strength"],
          (hit["hit_flags"] >> 5) | ((hit["extra_flags"] & 31) << 3))
    n.put(d + 0x2c, "f", hit["meter"])
    cpu.mem_write(d + 0x340, bytes(0x80))
    n.put(d + 0x1c, "2I", d + 0x340, d + 0x380)
    _pack(n, d, hit)
    _geometry(scene, source, 0)
    _geometry(scene, target, 1)
    n.put(source.actor + 0x364, "B", 8)
    n.put(source.actor + 0x378, "I", d)
    n.put(target.actor + 0x364, "B", 0)
    n.put(target.actor + 0x366, "B", 64)
    n.put(target.actor + 0x378, "I", 0)

    output = scene.scratch + 0x4100
    n.put(0, "I", 0)
    cpu.mem_write(output, bytes(20))
    n.put(n.stack, "7I", n.stop, target.actor, output, output+8, output+12, output+16, 1)
    cpu.reg_write(UC_X86_REG_ECX, source.actor)
    cpu.reg_write(UC_X86_REG_ESP, n.stack)
    cpu.emu_start(0x49e470, 0x4a1269, count=250000)
    if cpu.reg_read(UC_X86_REG_EIP) != 0x4a1269:
        raise UnsupportedTransition("unexpected child contact exit")
    if not cpu.reg_read(UC_X86_REG_EAX) & 255:
        return None
    contact, = struct.unpack("<I", cpu.mem_read(target.actor + 0x2e0, 4))
    if (cpu.mem_read(output+16, 1)[0] or contact != source.actor or
            cpu.mem_read(target.actor+0x366, 1)[0] & 3 != 1 or target.slot(0x34)):
        raise UnsupportedTransition("unmodeled tear impact")
    return struct.unpack("<2i", cpu.mem_read(output, 8))


def _pending(scene, target):
    """Dispatch the original pending-hit bits before the victim's next link scan."""
    from unicorn.x86_const import UC_X86_REG_EDI, UC_X86_REG_XMM2

    advance = target.advance_bike
    enter = target.enter

    def transition(index):
        # The installed tests choose the destination, including the
        # source's team and hashed entity name through 81:19 and 81:2f.
        if (target.current, index) in ((2, 4), (9, 11)):
            return super(_Tear, target).enter(index)
        return enter(index)

    def publish():
        n = scene.native
        n.cpu.reg_write(UC_X86_REG_EDI, target.actor)
        n.cpu.reg_write(UC_X86_REG_XMM2, 0x3f800000)
        n.run(0x49821f, 0x49824a)

    def resume(view):
        n = scene.native
        publish()
        if target.slot(6) != 1 or target.slot(7) != 0:
            raise UnsupportedTransition("tear hit flag not published")
        target.advance_bike = advance
        target.enter = transition
        try:
            advance(view)
        finally:
            target.enter = enter
        if target.current in (2, 9):
            raise UnsupportedTransition("settled tear did not take a hit link")
        n.put(target.actor + 0x366, "B", n.cpu.mem_read(target.actor + 0x366, 1)[0] & ~3)
        publish()

    target.advance_bike = resume


def configure(oracle):
    scene = oracle.collision
    if getattr(scene, "_tear_chain", False):
        return
    separate, contact = scene.separate, scene.native_contact
    requests, served = [], set()

    def try_contact(source, target):
        if not isinstance(source, _Tear):
            return contact(source, target)
        requests.append(source)
        if target.actor in served:
            return None
        result = contact(source, target)
        if result is not None:
            served.add(target.actor)
        return result

    def resolve(first, second):
        requests.clear()
        served.clear()
        separate(first, second)
        # 0058E210 scans recipients in creation order. The active fighter
        # and each of its children have separate first-success exits.
        if not requests:
            return
        # _Batch refuses opposing projectile timelines. The requests
        # here already follow the original actor insertion order.
        for target in requests[0].batch.objects:
            if (not isinstance(target, _Tear) or not target.alive
                    or target.child != 34 or target.current not in (2, 9)
                    or target.pose <= 1 or not scene.geometry(target)[1]):
                continue
            for source in requests:
                if source is target:
                    continue
                if _strike(scene, source, target) is not None:
                    _pending(scene, target)
                    break

    scene.native_contact = try_contact
    scene.separate = resolve
    scene._tear_chain = True
