"""Bind remaining authored helpers to the existing original actor scheduler.

The scene still executes the original spawn arguments, predicates, relationships,
record clocks and contact routines. No actor variables or outcomes are seeded.
"""
import roster_spawn_scene
import roster_contacts
import roster_wall_impact


class _Contacts:
    def __init__(self, previous):
        self.previous = previous

    def weight(self, source, frame):
        return self.previous.weight(source, frame)

    def supports(self, source, hit):
        return self.previous.supports(source, hit)

    def prepare(self, source, target, hit):
        manager = getattr(source, 'spawn_objects', None)
        if (manager is not None and manager.name == 'beowulf'
                and source.current == 342 and hit['child_on_hit'] == 14):
            # 004A1211 requests the snapback recipient monitor using the
            # actual contact arguments. _Request retains the original target.
            return roster_spawn_scene._Request(manager, source, target, 14)
        return self.previous.prepare(source, target, hit)


def configure(oracle):
    # Air-throw follow-ups retain Divekick's predicate-bearing descriptor
    # into its later records. The existing reader restores the original
    # predicate lists before 0049E470 executes, including on misses.
    roster_contacts.MOVES['squigly'] = tuple(dict.fromkeys(
        (*roster_contacts.MOVES['squigly'], *range(270, 280))))
    for name, children in (('eliza', (20,)), ('beowulf', (10, 11, 14))):
        roster_spawn_scene.ROOTS[name] = tuple(dict.fromkeys(
            (*roster_spawn_scene.ROOTS[name], *children)))
    scene = oracle.collision
    scene._spawn_contacts = _Contacts(scene._spawn_contacts)
    contact = scene.native_contact

    def strike(source, target):
        result = contact(source, target)
        if (result is False and target.move['name'] in ('Hit_Wallsplat', 'Wallsplat_Fly')
                and not getattr(target, '_wall_impact', False)):
            # The temporary movement body cannot publish slot 13 to the
            # live victim. Execute 0049BA6C and 0058C810 on that actor, as
            # in the original stage pass, before its next transition scan.
            roster_wall_impact._bind(target)
            target._wall_impact = True
        return result

    scene.native_contact = strike
