"""Guard native draw order and same-child serial order across intro continuation files."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from roster_intro_beowulf import merge, runner, verify


class SeedControl(unittest.TestCase):
    def test_reject_discarded_partner_draw(self):
        old = dict(rows=[{"body": [0] * 11} for _ in range(40)], reason=None)
        current = dict(rows=[row.copy() for row in old["rows"]], reason=None)
        old["rows"][30]["28.0"] = []
        current["rows"][32]["28.0"] = []
        draws = [[0, 1, 1000, 1], [29, 0, 12, 1103527590]]
        key = "beowulf.1.0.1"
        self.assertEqual(verify(key, old, current, draws), 30)
        with self.assertRaisesRegex(ValueError, "random draw"):
            verify(key, old, current, [draws[0], [29, 0, 12, 1]])
        with self.assertRaisesRegex(ValueError, "Wall draw"):
            verify(key, old, current, [[29, 0, 12, 1]])

    def test_preserve_serial_nine_before_ten(self):
        key = "annie.1.0.1"
        row = {"body": [0] * 11, "30.9": [1, 3], "30.10": [1, 1]}
        earlier = {key: dict(rows=[row], reason="shared prop 65535")}
        later = {key: dict(rows=[row, row], reason=None)}
        baseline = dict(host="abc", original=runner.key(earlier))
        common = dict(host="abc", sources={})
        result = dict(id=key, prefix=1, previous_stop=earlier[key]["reason"], events=[dict(rejected=65535)])
        report = dict(**common, baseline=baseline["original"], original=runner.key(later),
                      character="annie", results=[result])
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "report.json").write_bytes(runner.encode(report))
            (root / "native.z").write_bytes(zlib.compress(runner.encode(later)))
            loaded, _ = merge.extended_bank(root, "annie", common, baseline, earlier, {})
        for sample in loaded[key]["rows"]:
            self.assertEqual(list(sample), ["body", "30.9", "30.10"])


if __name__ == "__main__":
    unittest.main()

