"""Use the immediate spawner's live orientation for Peacock's falling balls."""

from filia_reference import UnsupportedTransition


CHARACTERS = frozenset({"peacock"})


def affects(case, frames=None, reason=None):
    """Any Item Drop can select the weight. Remeasure every such input."""
    if case.get("character") not in CHARACTERS:
        return False
    if not frames or any(case.get(key) == 178 for key in
                         ("source", "source_move", "primary_target", "expected_move")):
        return True
    key = "move" if case.get("player") == 1 else "p2_move"
    return any(row.get(key) == 178 for row in frames)


def configure(oracle):
    handler = oracle.collision._spawn_contacts
    if getattr(handler, "_weight_facing", False):
        return
    ordinary = handler.weight

    def weight(source, frame):
        from unicorn.x86_const import UC_X86_REG_EDI, UC_X86_REG_ESI

        # 0049A308 copies facing and team before the initializer. This
        # zero-offset initializer reads neither slot. Its single random
        # draw, speed and delay must run exactly once in the usual bank.
        spawn, = frame["spawns"]
        if (source.child != 33 or spawn["child"] != 39 or spawn["x"] or spawn["y"]
                or spawn["flags"] != 2 or spawn["script"] != [
                    [1, False, [4, 1132396544], [0, 0], [1, 158]],
                    [2, False, [1, 158], [0, 1101004800], [1, 158]],
                    [4, False, [1, 158], [145, 174], [1, 158]],
                    [1, False, [145, 175], [0, 0], [1, 175]]]):
            raise UnsupportedTransition("unrecognized spike ball initializer")
        objects = source.batch.objects
        before = len(objects)
        ordinary(source, frame)
        if len(objects) != before + 1 or objects[-1].child != 39:
            raise UnsupportedTransition("missing spike ball actor")
        child = objects[-1]
        native = source.batch.scene.native
        native.cpu.reg_write(UC_X86_REG_EDI, source.actor)
        native.cpu.reg_write(UC_X86_REG_ESI, child.actor)
        native.run(0x49a308, 0x49a31a)
        facing = child.slot(0x38)
        if facing not in (-1, 1) or child.slot(0x19) != source.slot(0x19):
            raise UnsupportedTransition("unrecognized spike ball orientation")
        child.sign, child.right = int(facing), facing > 0
        child.set(0x17, facing)

    handler.weight = weight
    handler._weight_facing = True
