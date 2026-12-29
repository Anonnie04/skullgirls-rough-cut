"""Run original non-striking resource managers during earned-resource replays."""
import roster_entities
import roster_contacts
import roster_spawn_scene
from peacock_supers import SuperShot
from filia_reference import UnsupportedTransition


ROOTS = {'squigly': (56,)}


def configure(oracle):
    # Repeated earned-resource sequences can recover and start a new
    # combo. Execute the same original record-flag reset for both actors.
    oracle.collision._resource_combo_recovery = True
    # The original Moai fire records spawn a live Gradius ring. Keep its
    # native projectile clock, collision and owner-category exit scripts.
    roster_spawn_scene.ROOTS['double'] = tuple(dict.fromkeys(
        (*roster_spawn_scene.ROOTS['double'], 74)))
    # These earned variants share the original conditional strike reader.
    # The reader still rejects any unhandled post-contact child callback;
    # never treat that rejection as a complete comparison.
    for name, entries in {'squigly': (234,), 'annie': (238, 239), 'eliza': (255, 256)}.items():
        roster_contacts.MOVES[name] = tuple(dict.fromkeys((*roster_contacts.MOVES[name], *entries)))
    participants = oracle.collision.participants
    tracked = []
    previous_mask = 0

    def create(*args, **kwargs):
        nonlocal previous_mask
        pair = participants(*args, **kwargs)
        tracked.clear()
        previous_mask = 0
        for owner in pair:
            table = owner.tables
            if table.arguments[2] == 'eliza':
                owner._resource_blood = True
                manager = owner.paired_children
                spawn = manager.spawn

                def masked_spawn(carrier, request, manager=manager, spawn=spawn):
                    spawn(carrier, request)
                    child = manager.children[-1]
                    if child.index != 42:
                        return
                    # The real factory inherits suppression and the caster
                    # exception before its immediate birth update.
                    from unicorn.x86_const import UC_X86_REG_EDI, UC_X86_REG_ESI
                    child.native.cpu.reg_write(UC_X86_REG_EDI, carrier.actor)
                    child.native.cpu.reg_write(UC_X86_REG_ESI, child.actor)
                    child.native.run(0x49a5ce, 0x49a60d)
                    ordinary = child.tick

                    def tick():
                        cpu = child.native.cpu
                        # 0058975B admits an unmasked actor or a child
                        # carrying the original birth exemption.
                        if cpu.mem_read(child.actor+0x340, 1)[0] and not cpu.mem_read(child.actor+0x367, 1)[0] & 8:
                            return
                        ordinary()

                    child.tick = tick

                manager.spawn = masked_spawn
                tracked.append(manager)
            for index in ROOTS.get(table.arguments[2], ()):
                # Reuse the original child interpreter and its existing
                # parent/spawner pointers, as in squigly_team_charge.py.
                # Annie's manager already runs in roster_spawn_scene.
                # Audit the full child graph first.
                if not roster_entities._audit(table, index):
                    raise UnsupportedTransition(f'Unaudited resource child {index}')
                table.paired_children.add(index)
                table.visual.discard(index)
        return pair

    oracle.collision.participants = create
    replay = oracle.collision.replay

    def masked_replay(*args, **kwargs):
        nonlocal previous_mask
        for row in replay(*args, **kwargs):
            mask = 0
            for manager in tracked:
                owner = manager.owner
                mask |= owner.native.cpu.mem_read(owner.actor+0x33f, 1)[0]
            if mask != previous_mask:
                # 0058C8B4 / 0058C91C publish the scene mask after actor
                # updates. Keep Anchor_Loop's record clock frozen too;
                # its owner-health guard alone cannot replace this step.
                for manager in tracked:
                    for child in manager.children:
                        if child.index == 42:
                            SuperShot.mask_change(child, previous_mask, mask)
                previous_mask = mask
            yield row

    oracle.collision.replay = masked_replay
