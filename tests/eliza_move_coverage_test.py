"""Keep predicate deduplication separate from authored-link and dispatcher proof."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
from eliza_move_coverage import audit


class CoverageTests(unittest.TestCase):
    def fixture(self, status="matched"):
        condition = dict(window=1, buffer=0, flags=0, reject=None,
                         steps=[dict(directions=[9,10,10], buttons=[2]+[10]*14,
                                     hold=0, invert=False, tests=[])])
        table = dict(moves=[
            dict(index=0, name="Stand", successor=0, frames=[dict(script=[])],
                 transitions=[dict(target=1, condition=condition),
                              dict(target=1, condition=condition),
                              dict(target=2, condition=condition)]),
            dict(index=1, name="s.WP_Branch", successor=2, transitions=[],
                 frames=[dict(script=[[1,False,[0,0x3f800000],[0,0],[1,0x3a]]])]),
            dict(index=2, name="s.WP", successor=0, transitions=[], frames=[dict(script=[])])])
        cases = [dict(id="test", primary_target=1)]
        report = dict(results=[dict(id="test", status=status, reference_moves=[2])])
        return audit(table, cases, report, {})

    def test_duplicate_predicates_do_not_merge_ordinals_or_prove_them(self):
        result = self.fixture()
        self.assertEqual(result["counts"]["unique_conditions"], 1)
        self.assertEqual(result["counts"]["ordered_input_links"], 3)
        self.assertEqual(result["counts"]["duplicate_condition_sites"], 2)
        branch = result["destinations"][0]
        self.assertEqual([link["ordinal"] for link in branch["incoming"]], [0,1])
        self.assertEqual(branch["ordered_links_proved"], [])

    def test_visible_successor_is_not_immediate_dispatch_proof(self):
        result = self.fixture()
        branch, visible = result["destinations"]
        self.assertEqual(branch["positive_target_trials"], ["test"])
        self.assertEqual(branch["positive_display_trials"], [])
        self.assertEqual(branch["immediate_dispatch_unproved"], ["test"])
        self.assertEqual(branch["visible_successor"], 2)
        self.assertEqual(visible["positive_display_trials"], ["test"])

    def test_equal_original_miss_never_earns_positive_coverage(self):
        result = self.fixture("unreached")
        self.assertEqual(result["counts"]["explicit_positive_targets"], 0)
        self.assertEqual(result["counts"]["displayed_on_positive_trials"], 0)


if __name__ == "__main__":
    unittest.main()
