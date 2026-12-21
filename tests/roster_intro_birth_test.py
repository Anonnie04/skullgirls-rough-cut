"""Check immediate birth order, prefix integrity and motion timing in isolation."""

from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from roster_intro_birth import audit, launch


class MarkerTest(unittest.TestCase):
    def test_draw_order_and_prefix_are_independent(self):
        def frames():
            return dict(rows=[{"body": [0] * 14} for _ in range(35)], reason=None)

        old, new = frames(), frames()
        old["rows"][32]["28.0"] = [2877.0]
        new["rows"][32]["28.0"] = [2900.0]
        key = "beowulf.1.0.1"
        order = [[32, 0, 100, 1], [32, 0, 300, 1103527590], [32, 0, 12, 2524885223]]
        self.assertEqual(audit(key, old, new, order), 32)
        order[0][2], order[2][2] = order[2][2], order[0][2]
        with self.assertRaisesRegex(ValueError, "draw"):
            audit(key, old, new, order)
        new["rows"][31]["body"][0] = 5
        with self.assertRaisesRegex(ValueError, "sample"):
            audit(key, old, new, order)

    def test_clock_runs_once_before_later_motion(self):
        calls = []

        def move(x, y, vx, vy, offset, on_floor):
            calls.append("movement")
            return x + vx, y + vy, vx, vy, on_floor

        obj = SimpleNamespace(native=SimpleNamespace(step=move), x=10, y=20, slot=lambda _: 1)
        obj.set = lambda *_: None
        obj.dispatch = lambda _: calls.append("spawn")

        def frame():
            calls.append("marker")
            obj.native.step(obj.x, obj.y, 1, 2, 0, 0)
            return [0] * 14

        obj.frame = frame
        launch(obj)
        obj.dispatch([])
        self.assertEqual(calls, ["spawn", "marker"])
        obj.x += 6
        self.assertEqual(obj.frame()[4:6], [17, 22])
        self.assertEqual(calls, ["spawn", "marker", "movement"])
        self.assertIs(obj.frame, frame)
        self.assertIs(obj.native.step, move)


if __name__ == "__main__":
    unittest.main()

