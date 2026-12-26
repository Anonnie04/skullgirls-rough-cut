"""Keep corrected original mirror context explicit and independently verifiable."""

from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from peacock_intro_context import POLICY, suite, validate_context


class PeacockIntroContextTest(unittest.TestCase):
    def setUp(self):
        entries = [dict(index=index, name=f"Intro_{name}_ForReal", categories=[index])
                   for index, name in ((541, "Teleport"), (543, "Paint"), (545, "Eye"), (547, "Car"))]
        self.context = dict(policy=POLICY, cycle=0, query_tick=7, entries=entries, native_windows=[
            dict(side=side, right=right, opponent_slot=1 - side, entry=entries[1 - side],
                 moves=[entries[1 - side]["index"]] * 8)
            for side in (0, 1) for right in (1, 0)])

    def bank(self, context=None):
        context = self.context if context is None else context
        return dict(opponent_context=context, context_key=suite.runner.key(context))

    def test_complete_native_windows_are_accepted(self):
        validate_context(self.bank())

    def test_context_cannot_be_missing_or_silently_altered(self):
        with self.assertRaisesRegex(ValueError, "mirror context"):
            validate_context({})
        bank = self.bank(deepcopy(self.context))
        bank["opponent_context"]["cycle"] = 1
        with self.assertRaisesRegex(ValueError, "mirror context"):
            validate_context(bank)

    def test_rekeying_cannot_change_declared_mirror_assignment(self):
        self.context["native_windows"][0]["opponent_slot"] = 0
        with self.assertRaisesRegex(ValueError, "before selector query"):
            validate_context(self.bank())

    def test_native_window_cannot_stop_early_or_change_move(self):
        self.context["native_windows"][1]["moves"].pop()
        with self.assertRaisesRegex(ValueError, "before selector query"):
            validate_context(self.bank())
        self.context["native_windows"][1]["moves"].append(20)
        with self.assertRaisesRegex(ValueError, "before selector query"):
            validate_context(self.bank())


if __name__ == "__main__":
    unittest.main()
