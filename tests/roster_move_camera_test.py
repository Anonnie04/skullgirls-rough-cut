"""Independent original point checks for ground capture bounds and flight height."""

import importlib
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from filia_original import options

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import roster_air_camera
import roster_move_camera as camera

runner = importlib.import_module("compare-roster")


def trial(name, events, length, gap=780):
    pairs = [(events.get(tick, 0), 0) for tick in range(length)]
    return dict(character=name, opponent=name, player=1, gap=gap, facing_right=True, frames=pairs)


class MoveCamera(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        a = cls.args
        runner.init_oracle(a.exe, a.dump, a.data, a.modules, True)
        cls.game = runner.oracle
        roster_air_camera.configure(cls.game)
        camera.configure(cls.game)

    def observe(self, case):
        scene = self.game.collision
        create = scene.participants
        actor = None

        def participants(*args):
            nonlocal actor
            pair = create(*args)
            actor = pair[0]
            return pair

        samples = []
        with patch.object(scene, "participants", participants):
            for row in self.game.run_case(case):
                # Capture the source viewport and actor slots independently
                # of the row's position and record fields.
                view = actor.viewport
                limits = view.get(view.base + 0x23c, "4f")
                samples.append((row, (actor.slot(15), actor.slot(16), actor.slot(17)), limits))
        return samples

    def test_scope(self):
        case = dict(character="beowulf", opponent="filia", player=2)
        for entry in (169, 170, 171):
            self.assertTrue(camera.affects(dict(case, expected_move=entry), [{"p2_move": 21}]))
        for other in (176, 178, 179, 229, 230):
            self.assertFalse(camera.affects(case, [{"move": 170, "p2_move": other}]))
        self.assertFalse(camera.affects(dict(case, expected_move=229), [{"p2_move": 169}]))
        self.assertTrue(camera.affects(case, [{"p2_move": 170}]))
        self.assertFalse(camera.affects(dict(character="filia")))

    def test_ground_capture(self):
        for name, tick, move, x, target in (("beowulf", 26, 267, 1461, 1672),
                                             ("blackdahlia", 14, 139, 1534, 1647)):
            for throw in (144, 145):
                samples = self.observe(trial(name, {4: throw}, tick + 1, gap=95))
                row, bounds, limits = samples[tick]
                self.assertEqual((row["move"], row["holding"], row["x"], row["p2_x"]),
                                 (move, 1, x, target))
                self.assertEqual(bounds[:2], limits[:2])
                self.assertLess(bounds[0], x)
                self.assertGreater(bounds[1], target)

    def test_flight_and_timpani(self):
        jump = {4: 8, 5: 8, 6: 8, 7: 8, 12: 4}
        grounded = self.observe(trial("painwheel", {4: 4, 5: 5, 6: 129}, 16))
        airborne = self.observe(trial("painwheel", dict(jump) | {13: 5, 14: 129}, 30))
        drums = self.observe(trial("bigband", dict(jump) | {13: 6, 14: 386}, 209))
        for samples, tick, move, height in ((grounded, 7, 200, 22.0),
                                             (airborne, 14, 201, 183.5),
                                             (drums, 88, 211, 182.5),
                                             (drums, 208, 212, 182.5)):
            row, bounds, limits = samples[tick]
            self.assertEqual((row["move"], row["y"]), (move, height))
            self.assertEqual(bounds[2], limits[3])
            self.assertGreater(bounds[2], 0)
        self.assertEqual((airborne[14][1][2], airborne[25][1][2]), (720, 738))


if __name__ == "__main__":
    MoveCamera.args, rest = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *rest])
