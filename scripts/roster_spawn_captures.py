"""Native point reactions to independently animated grabbing children."""

import struct

from filia_reference import _Throw

# (fighter, child, point move, incoming child move) -> grab move.
# This checks the route selected by the installed scripts. It never sets one.
ROUTES = {
    ("parasoul", 45, 217, 1): 4,
    ("umbrella", 64, 189, 2): 2,
    ("umbrella", 64, 199, 2): 2,
    ("umbrella", 69, 208, 1): 2,
    ("eliza", 35, 175, 0): 2,
    ("fukua", 10, 145, 5): 6,
    ("squigly", 51, 180, 0): 1,
    ("marie", 42, 192, 1): 3,
}


class _HelperLink(_Throw):
    def attach(self, *, defer):
        # Object move tables use the owner's sprite library. The recipient
        # retains its own Throw_Stun definitions and named attachment points.
        sprite = self.scene.sprite
        helper = self.owner

        def lookup(tables, pose):
            return sprite(helper.parent.tables if tables is helper.tables else tables, pose)

        self.scene.sprite = lookup
        try:
            super().attach(defer=defer)
        finally:
            self.scene.sprite = sprite

        from roster_spawn_scene import _read
        expected = (self.target.actor, helper.actor) if helper.holding else (0, 0)
        if (_read(helper, 0x338), _read(self.target, 0x334)) != expected:
            helper.manager.stop("inconsistent native capture pointers")


def _follow_carrier(link):
    # 0058E78F and 0058E796 propagate the carrier's motion after
    # ordinary updates and contacts, including a held victim.
    helper, victim = link.owner, link.target
    parent, native = helper.carrier, helper.native
    if parent is not helper.owner or helper.slot(0x39) != 1:
        helper.manager.stop("unexpected carrier link")
    old_x, old_y = helper.previous_carrier
    native.put(helper.actor + 0x304, "ff", old_x, old_y + native.floor)
    native.put(parent.actor + 0x2f4, "ff", parent.x, parent.y + native.floor)
    link.call(0x49c4c0, helper.actor)
    link.call(0x49c7b0, helper.actor)
    helper.previous_carrier = parent.x, parent.y
    for body in ((helper, victim) if helper.holding else (helper,)):
        body.x, y = struct.unpack("<ff", native.cpu.mem_read(body.actor + 0x2f4, 8))
        body.y = y - native.floor
        body.support, = struct.unpack("<H", native.cpu.mem_read(body.actor + 0x346, 2))
    helper.set(0xa0, helper.x)
    helper.set(0xa1, helper.y + native.floor)


def capture(manager, helper):
    """Continue a native grab after the ordinary collision routine links both actors."""
    route = ROUTES.get((manager.name, helper.child, manager.entry, helper.current))
    if route is None:
        manager.stop("projectile capture")
    victim = manager.target
    if (victim.holding or manager.owner.holding or getattr(manager, "linked", None) or
            any(p.hit and p.eligible() for p in (manager.owner, victim))):
        manager.stop("concurrent capture")
    # Game contact at 004a0f82 has already linked the helper to the
    # recipient. The child shares the command history of the point.
    helper.spike = helper.ball = None
    counts = [0, 0]
    link = _HelperLink(manager.scene, helper, victim, counts, manager.side)
    if helper.current != route or helper.holding is not link:
        manager.stop("capture did not enter the authored grab")
    manager.linked = link
    helper.connected = True
    helper.paused = False
    manager.hits += counts[manager.side]
    counts[manager.side] = 0
    viewport = helper.parent.viewport
    update, advance, tick = viewport.update, victim.advance, helper.tick
    queued = None
    queued_stun = False
    scene = manager.scene
    # A preceding diagnostic case can stop with a capture still active.
    # Restore its wrappers before binding this case's actor identities.
    prior = getattr(scene, '_helper_capture_clocks', None)
    if prior is not None:
        scene.freeze, scene.tick_stun = prior
    freeze, tick_stun = scene.freeze, scene.tick_stun
    scene._helper_capture_clocks = freeze, tick_stun

    def update_camera(snap):
        # The helper is the physical thrower, not the unobstructed point.
        # Use the actual selected Throw_Stun record with its named anchors.
        rider = viewport.rider
        body = viewport.bodies[1-manager.side]
        viewport.actor(rider, manager.side, helper.x, helper.y, helper.right, helper.fighter["camera_bounds"])
        viewport.put(rider + 0x28c, "f", helper.slot(0xa3))
        viewport.put(rider + 0x2dc, "I", body)
        viewport.put(rider + 0x338, "I", body)
        viewport.put(body + 0x334, "I", rider)
        viewport.put(rider + 0x1c8, "f", helper.slot(0x72))
        viewport.put(rider + 0x1d4, "ff", helper.slot(0x75), helper.slot(0x76))
        viewport.put(body + 0x290, "ff", victim.slot(0xa4), victim.slot(0xa5))
        viewport.put(body + 0x2ec, "I", victim.tables.definitions[victim.current])
        viewport.put(body + 0x3a4, "i", link.record)
        return update(snap)

    def defer_victim(keys):
        nonlocal queued
        if keys != 0 or queued is not None:
            manager.stop("non-neutral input during child capture")
        queued = keys
        return victim.snapshot()

    def defer_freeze(point, keys):
        if point is victim:
            return defer_victim(keys)
        return freeze(point, keys)

    def defer_stun(point):
        nonlocal queued_stun
        if point is victim:
            queued_stun = True
            return
        return tick_stun(point)

    def linked_tick():
        from unicorn.x86_const import UC_X86_REG_ESI, UC_X86_REG_XMM4
        nonlocal queued, queued_stun
        if queued is None:
            manager.stop("missing captured actor update")
        attached = helper.slot(0x39)
        follow = manager.name == "squigly" and attached == 1
        if helper.registry is not None or helper.dead or (attached and not follow):
            manager.stop("additional relation on captured helper")
        v = viewport
        v.actor(v.rider, manager.side, helper.x, helper.y, helper.right, helper.fighter["camera_bounds"])
        helper.set(0xd, v.edge(v.rider))
        for i, value in enumerate(v.get(v.base+0x23c, "4f")):
            helper.set((0x0f, 0x10, 0x12, 0x11)[i], value)
        helper.paused = helper.slot(0x34) > 0
        if helper.paused:
            freeze(helper, None)
        else:
            helper.begin()
            helper.enemy_x = helper.owner.enemy_x
            helper.set(0x96, 0)
            helper.animate()
            if helper.dead:
                manager.stop("unreleased helper despawn")
            native = helper.native
            native.cpu.reg_write(UC_X86_REG_ESI, helper.actor)
            native.cpu.reg_write(UC_X86_REG_XMM4, 0)
            native.run(0x49b931, 0x49ba07)
            link.attach(defer=False)
            helper.set(0xa0, helper.x)
            helper.set(0xa1, helper.y + native.floor)
        # 0058C09B visits the captor before its linked victim, even when
        # the victim occupied an earlier scene slot. 00589530 dispatches
        # each actor's own 00498AE0 clock, including its frozen path.
        if victim.slot(0x34) > 0:
            freeze(victim, queued)
        else:
            link.tick(queued)
        if queued_stun:
            tick_stun(victim)
            queued_stun = False
        if follow and helper.slot(0x39) == 1:
            _follow_carrier(link)
        queued = None
        manager.hits += counts[manager.side]
        counts[manager.side] = 0
        if not helper.holding:
            helper.tick, victim.advance, viewport.update = tick, advance, update
            scene.freeze, scene.tick_stun = freeze, tick_stun
            scene._helper_capture_clocks = None
            v.put(v.rider + 0x338, "I", 0)
            v.put(v.rider + 0x2dc, "I", 0)
            v.put(v.bodies[1-manager.side] + 0x334, "I", 0)

    helper.tick, victim.advance, viewport.update = linked_tick, defer_victim, update_camera
    scene.freeze, scene.tick_stun = defer_freeze, defer_stun
