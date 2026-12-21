"""Supply the current authored frame before a prop reads a named point."""

from roster_intro_native import Entrance

# Selected entrances and their setup objects use named position reads
# or parent/spawner attachments. Umbrella has a separate canopy fixture.
CHARACTERS = frozenset(("beowulf", "eliza", "robofortune", "blackdahlia", "marie"))


class PointEntrance(Entrance):
    def actor(self, slot, table, side, right):
        actor = super().actor(slot, table, side, right)
        scene = self.oracle.collision
        apply = actor.apply_record

        def bind(record):
            # 004971F0 reads sprite slot 1 on the actual record. Binding
            # it only at 0049C4C0 leaves the first marker's point reads
            # dependent on the previous trial's attachment pass.
            pose = actor.move["frames"][record]["sprites"][1]
            sprite = scene.sprite(self.table, pose) if pose > 1 else 0
            self.native.put(scene.native_frame(actor, record) + 4, "I", sprite)
            apply(record)

        actor.apply_record = bind
        return actor

