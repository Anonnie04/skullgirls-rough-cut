"""Reject invented vial/tag outcome credit and incomplete host observations."""
from collections import Counter
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import valentine_team_vials as suite


def panel():
    rows = []
    for player in (1, 2):
        for right in (False, True):
            for kind in range(3):
                for level in (1, 2, 3):
                    flags = [int(i == kind) for i in range(3)]
                    resource = dict(level=level, flags=flags)
                    births = []
                    for n in range(level):
                        births.extend([dict(child=32, before=n, after=n),
                                       dict(child=33, before=n, after=n+1)])
                    births.append(dict(owner_move=176, child=35, before=level, after=0, child_level=level))
                    rows.append(dict(id=f"{player}.{right}.{kind}.{level}", player=player, right=right,
                                     kind=kind, level=level, status="confirmed", confirmed=True,
                                     loaded=dict(resource, move=20), keys=[0, 0, 0],
                                     handoffs=[dict(old_slot=0, new_slot=1, resource=resource),
                                               dict(old_slot=1, new_slot=0, resource=resource)], births=births,
                                     rows=[dict(tick=0, active=0, level=level, move=20),
                                           dict(tick=1, active=1, level=level, move=524),
                                           dict(tick=2, active=0, level=0, move=20)], final_flags=[0, 0, 0]))
    return dict(sources={"fixture": "pinned"}, cases=36, full_panel=True,
                counts={"confirmed": 36}, ticks=108, results=rows)


class VialTeamEvidenceTests(unittest.TestCase):
    def test_complete_matrix_and_source_identity_are_required(self):
        bank = panel()
        self.assertEqual(len(suite.validate_original(bank, bank["sources"])), 36)
        with self.assertRaises(ValueError):
            suite.validate_original(bank, {"fixture": "other"})
        bank["results"].pop()
        bank.update(cases=35, full_panel=False, counts={"confirmed": 35}, ticks=105)
        with self.assertRaises(ValueError):
            suite.validate_original(bank, bank["sources"])

    def test_birth_and_handoff_resources_cannot_be_invented(self):
        for alter in (lambda r: r["loaded"].update(level=0),
                      lambda r: r["handoffs"][1]["resource"].update(level=0),
                      lambda r: r["births"][-1].update(child_level=0),
                      lambda r: r["rows"][1].update(level=0),
                      lambda r: r.update(final_flags=[1, 0, 0])):
            bank = panel()
            alter(bank["results"][0])
            with self.assertRaises(ValueError):
                suite.validate_original(bank, bank["sources"])

    def test_missing_and_different_host_cases_remain_open(self):
        source = panel()["results"]
        log = "\n".join(f"VIAL_TEAM {r['player']} {int(r['right'])} {r['kind']} {r['level']} "
                        f"{r['level']} {1 << r['kind']} {r['level']} {1 << r['kind']} 0 0 1 900"
                        for r in source)
        rows = suite.compare_host(source, log, 0)
        self.assertEqual(Counter(r["status"] for r in rows), {"matched": 36})
        missing = suite.compare_host(source, "\n".join(log.splitlines()[1:]), 2)
        self.assertEqual(missing[0]["status"], "error")
        different = log.replace("1 1 1 1 0 0 1 900", "1 1 0 1 0 0 0 900", 1)
        rows = suite.compare_host(source, different, 1)
        self.assertEqual(rows[0]["status"], "different")
        self.assertEqual(rows[0]["differences"], {"returned": [1, 0]})
        with self.assertRaises(ValueError):
            suite.compare_host(source, different, 0)

    def test_false_host_grade_and_duplicate_input_are_rejected(self):
        source = panel()["results"][:1]
        with self.assertRaises(ValueError):
            suite.compare_host(source, "VIAL_TEAM 1 0 0 1 1 1 0 1 0 0 1 900", 0)
        line = "VIAL_TEAM 1 0 0 1 1 1 1 1 0 0 1 900"
        with self.assertRaises(ValueError):
            suite.compare_host(source, line + "\n" + line, 0)


if __name__ == "__main__":
    unittest.main()
