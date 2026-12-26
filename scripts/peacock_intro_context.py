"""Replay held Peacock entrances with the selected mirror opponent's original categories.

The earlier single-actor fixture leaves its opponent on Stand. A seeded random
fallback can reject the other fighter's current entrance category, so the
mirror fixture must install that move before evaluating the original selector.
This adapter preserves the earlier script, banks and reported comparisons.
"""

from itertools import islice
from pathlib import Path
import sys
from unittest.mock import patch

import peacock_intro_buttons as suite

POLICY = "installed mirror selected entry, cycle zero, opposite physical slot"


def validate_context(bank):
    context = bank.get("opponent_context")
    suite.check(context and bank.get("context_key") == suite.runner.key(context), "Missing or changed mirror context")
    suite.check(context["policy"] == POLICY and context["cycle"] == 0 and context["query_tick"] == 7,
                "Wrong mirror selection policy")
    entries = context["entries"]
    suite.check(len(entries) == 4 and len({entry["index"] for entry in entries}) == 4
                and all(entry["name"].startswith("Intro_") and entry["name"].endswith("_ForReal")
                        for entry in entries), "Invalid installed entrance entries")
    expected = [(side, right) for side in (0, 1) for right in (1, 0)]
    probes = context["native_windows"]
    suite.check([(p["side"], p["right"]) for p in probes] == expected, "Incomplete original context windows")
    for probe in probes:
        opposite = entries[1 - probe["side"]]
        suite.check(probe["opponent_slot"] == 1 - probe["side"] and probe["entry"] == opposite
                    and len(probe["moves"]) == 8 and all(move == opposite["index"] for move in probe["moves"]),
                    "Original opponent category changed before selector query")


class MirrorEntrance(suite.native.Entrance):
    def __init__(self, *args, **options):
        super().__init__(*args, **options)
        self.context = dict(policy=POLICY, cycle=0, query_tick=7,
                            entries=[{key: move[key] for key in ("index", "name", "categories")}
                                     for move in self.clips], native_windows=[])
        # Run the other fighter's actual native selected clip through the
        # query tick. Its category must still be the installed initial one;
        # no values from a host trace enter this reference fixture.
        for side in (0, 1):
            for right in (1, 0):
                rows = list(islice(self.play(1 - side, not right, 1 - side, 8), 8))
                self.context["native_windows"].append(dict(
                    side=side, right=right, opponent_slot=1 - side,
                    entry=self.context["entries"][1 - side], moves=[row["body"][0] for row in rows]))
        validate_context(dict(opponent_context=self.context, context_key=suite.runner.key(self.context)))

    def actor(self, slot, table, side, right):
        actor = super().actor(slot, table, side, right)
        if not slot:
            # The host fixture starts its unheld opponent at the installed
            # selected clip for cycle zero. This is input setup, derived from
            # the original table, before either selector produces an output.
            opposite = self.clips[(1 - side) % len(self.clips)]["index"]
            enemy = actor.actor + 0x2000
            actor.native.put(enemy + 0x2EC, "I", table.prepare(opposite))
            actor.native.put(enemy + 0x9C, "f", opposite)
        return actor


def main():
    dependencies = suite.runner.dependencies
    measure = suite.measure
    validate = suite.validate
    measured = {}
    measuring = False

    def entrance(*args, **options):
        scene = MirrorEntrance(*args, **options)
        measured.update(scene.context)
        return scene

    def contextual_measure(*args, **options):
        nonlocal measuring
        measuring = True
        try:
            return measure(*args, **options)
        finally:
            measuring = False

    def contextual_validate(bank, *args, **options):
        if measuring:
            bank["opponent_context"] = dict(measured)
            bank["context_key"] = suite.runner.key(measured)
        validate_context(bank)
        return validate(bank, *args, **options)

    def contextual_dependencies(*args, **options):
        sources = dependencies(*args, **options)
        sources[Path(__file__).name] = suite.runner.filia.digest(Path(__file__))
        sources["intro-opponent-context"] = POLICY
        return sources

    with patch.object(suite.native, "Entrance", side_effect=entrance), \
            patch.object(suite, "measure", side_effect=contextual_measure), \
            patch.object(suite, "validate", side_effect=contextual_validate), \
            patch.object(suite.runner, "dependencies", side_effect=contextual_dependencies):
        return suite.main()


if __name__ == "__main__":
    sys.exit(main())
