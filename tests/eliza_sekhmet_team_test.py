"""Reject false Sekhmet/tag success and preserve resource disagreements."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
import eliza_sekhmet_team as suite


def original():
    rows = [dict(tick=t, active=0, move=21, role=1, life=15500 if t<30 else 15098,
                 partner_role=0, selections=[], children=[]) for t in range(892)]
    rows[30].update(move=217, selections=[218, 220], children=[[42, 1, 1, 1200, 0]])
    rows[40]["move"] = 259
    rows[90]["move"] = 295
    for row in rows[190:440]:
        row.update(active=1, role=0, partner_role=1)
    rows[791]["move"] = 119
    return dict(id="eliza.p1.sekhmet-0.vs-filia.r", player=1, right=True, kind=0,
                opponent="filia", rows=rows, created=[42, 34],
                handoffs=[dict(old_slot=0, new_slot=1, tick=190),
                          dict(old_slot=1, new_slot=0, tick=440)],
                status="confirmed", confirmed=True)


def host(earned=15098, restored=1):
    lines = [f"ELIZA_TEAM 1 1 0 filia {earned} 15098 1 892 1 {restored}",
             "TRACE_BEGIN 1 1 0 filia"]
    for tick in range(190, 892):
        active = int(tick<440)
        values = [tick, active, 0, 0, 0, 0, 15098, 500, -1 if active else 21,
                  0, 0, 1200, 0, 0, 0, 0, 15500]
        lines.append(" ".join(map(str, values)))
    return "\n".join(lines+["TRACE_END"])


class SekhmetTeamTests(unittest.TestCase):
    def test_positive_requires_native_entry_return_roles_and_fresh_input(self):
        row = original()
        self.assertTrue(suite.positive(row))
        for changed in (lambda r:r["rows"][30].update(selections=[]),
                        lambda r:r["rows"][90].update(move=21),
                        lambda r:r["rows"][200].update(role=1),
                        lambda r:r["rows"][791].update(move=21),
                        lambda r:r["created"].remove(42),
                        lambda r:r["rows"][850].update(children=[[34, 1, 1, 0, 0]])):
            other = deepcopy(row)
            changed(other)
            self.assertFalse(suite.positive(other))

    def test_report_does_not_promote_missing_matrix_or_false_native_grade(self):
        row = original()
        report = dict(sources={}, results=[row], cases=1, ticks=892,
                      full_panel=False, counts={"confirmed":1})
        self.assertEqual(suite.validate(report, {}, full=False), [row])
        with self.assertRaises(ValueError):
            suite.validate(report, {})
        row["rows"][791]["move"] = 21
        with self.assertRaises(ValueError):
            suite.validate(report, {}, full=False)

    def test_full_host_and_restore_are_required_for_comparison(self):
        row = original()
        self.assertEqual(suite.compare([row], host(), 0)[0]["status"], "matched")
        for text in (host().replace("891 0", "890 0"), host(restored=0),
                     host()+"\nELIZA_TEAM 1 1 0 filia 15098 15098 1 892 1 1"):
            with self.assertRaises(ValueError):
                suite.compare([row], text, 0)

    def test_resource_difference_is_kept_even_if_host_structural_checks_pass(self):
        row = suite.compare([original()], host(earned=15101), 0)[0]
        self.assertEqual(row["status"], "different")
        self.assertEqual(row["differences"], {"earned":[15098,15101]})


if __name__ == "__main__":
    unittest.main()
