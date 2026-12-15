"""Prove that a different original, modified hooks or stopped actor needs a new trace."""
import importlib
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import roster_spawn_stage as stage
runner = importlib.import_module("compare-roster")


class SpawnCache(unittest.TestCase):
    def test_hooks_hash_current_sources(self):
        for key, (current, previous) in stage.HOOKS.items():
            self.assertNotEqual(current, previous)
            path = Path(stage.__file__).parent / Path(key).name
            self.assertEqual(current, runner.filia.digest(path))

    def test_capture_and_shot_dependencies(self):
        def keys(name):
            return set(stage.hashes(name, lambda path: path.stat().st_size))

        self.assertEqual(keys("filia"), set())
        self.assertIn("spawn/roster_spawn_captures.py", keys("umbrella"))
        self.assertIn("spawn/roster_spawn_shots.py", keys("valentine"))
        self.assertIn("spawn/roster_spawn_scene.py", keys("marie"))
        self.assertIn("spawn/roster_spawn_contacts.py", keys("peacock"))

    def test_first_object_bank_requires_a_complete_original(self):
        case = {"character": "marie", "frames": [[0, 0]]}
        sources = stage.hashes("marie", runner.filia.digest)
        before = dict(sources)
        before["spawn/roster_spawn_stage.py"] = "623d0309e891a39ac38efc46d11854fd629c99715a25ddabb3568b493ebeaf14"
        before["spawn/roster_spawn_scene.py"] = "519e3cab35f4b27bcab14fe69222ec78e7259d2d5f9567672cdabda3da5a593e"

        def lookup(keys):
            return Path(__file__) if keys == before else Path(__file__).parent

        def select(rows, reason, keys=sources):
            return stage.prior_trace(case, keys, lookup, lambda _: (rows, reason))

        self.assertEqual(select([{}], None), Path(__file__))
        self.assertIsNone(select([{}], "tick 21, conditional or capture descriptor in move 117"))
        self.assertIsNone(select([], None))
        self.assertIsNone(select([{}], None, dict(sources, exe="different")))

    def test_remeasure_all_child_boundaries(self):
        source = {"main": "old", "spawn/roster_spawn_stage.py": "new"}
        source.update({k: a for k, (a, b) in stage.HOOKS.items()})
        old = {"main": "old", **{k: b for k, (a, b) in stage.HOOKS.items()}}
        with TemporaryDirectory() as tmp:
            cache = Path(tmp)
            for n, reason in enumerate(("tick 0, umbrella child 64 in move 199",
                                       "tick 0, annie post-contact child 35 in move 207",
                                       "tick 0, nested item child 39",
                                       "tick 0, live tear contact requires child 66",
                                       "tick 0, character callback in test")):
                case = dict(id=n, character="umbrella", category="throw", intent="throw")
                def trace(sources, fresh=False):
                    return runner.trace_path(case, sources, cache, fresh)
                prior = trace(old, True)
                prior.parent.mkdir(exist_ok=True)
                runner.save(prior, zlib.compress(runner.encode([[], reason])))
                if n < 4:
                    self.assertEqual(trace(source), trace(source, True))
                    self.assertNotEqual(trace(source), prior)
                else:
                    self.assertEqual(trace(source), prior)
                    self.assertNotEqual(trace(source, True), prior)
                    self.assertNotEqual(trace(dict(source, main="other")), prior)
                    for name in stage.HOOKS:
                        self.assertNotEqual(trace({**source, name: "unrelated edit"}), prior)
                self.assertEqual(runner.read_trace(prior), ([], reason))


if __name__ == "__main__":
    unittest.main()
