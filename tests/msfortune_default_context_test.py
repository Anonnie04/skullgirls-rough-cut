"""Keep original head setup, facing and command acceptance requirements explicit."""
import copy
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import msfortune_default_context as suite


def result(case):
    count=len(case["frames"])
    rows=[dict(owner_move=21,headless=1,head_move=16) for _ in range(count)]
    rows[22 if case["route"]=="spike" else 6]["owner_move"]=167 if case["route"]=="spike" else 164
    rows[212]["owner_move"]=160
    rows[-1].update(headless=0,head_move=0)
    prefix="" if case["player"]==1 else "p2_"
    return dict(witness=rows,frames=[{prefix+"facing":int(case["right"])} for _ in rows])


class DefaultContext(unittest.TestCase):
    def test_bilateral_route_matrix(self):
        cases=list(suite.cases())
        self.assertEqual(len(cases),8)
        self.assertEqual({(c["route"],c["player"],c["right"]) for c in cases},
                         {(route,player,right) for route in ("spike","bowl") for player in (1,2) for right in (False,True)})
        self.assertEqual(sum(len(c["frames"]) for c in cases),3696)

    def test_inputs_require_legal_opener_and_recall(self):
        for case in suite.cases():
            self.assertNotIn("setup",case)
            own=case["player"]-1
            keys=[frame[own] for frame in case["frames"]]
            if not case["right"]:keys=list(map(suite.head.mirror,keys))
            self.assertFalse(any(frame[1-own] for frame in case["frames"]))
            if case["route"]=="spike":
                self.assertEqual(keys[4:8],[suite.U]*4)
                self.assertEqual(keys[20:23],[suite.head.D,suite.head.D|suite.head.B,suite.head.B|suite.HP])
            self.assertEqual(keys[210:213],[suite.head.D,suite.head.D|suite.head.B,suite.head.B|suite.head.LP])

    def test_reversed_recovery_facing_cannot_earn_credit(self):
        for case in suite.cases():
            native=result(case)
            self.assertIsNone(suite.outcome(case,native))
            prefix="" if case["player"]==1 else "p2_"
            native["frames"][209][prefix+"facing"]=int(not case["right"])
            self.assertIsNotNone(suite.outcome(case,native))

    def test_missing_detach_or_reattach_cannot_earn_credit(self):
        case=next(suite.cases())
        native=result(case);native["witness"][209]["headless"]=0
        self.assertIsNotNone(suite.outcome(case,native))
        native=result(case);native["witness"][-1]["headless"]=1
        self.assertIsNotNone(suite.outcome(case,native))

    def test_wrong_command_tick_cannot_earn_credit(self):
        case=next(suite.cases());native=result(case)
        native["witness"][212]["owner_move"]=182
        self.assertIsNotNone(suite.outcome(case,native))


if __name__=="__main__":unittest.main()
