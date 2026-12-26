"""Protect Hype coverage, exact float comparisons and intended-action grading."""
from copy import deepcopy
from itertools import product
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import beowulf_hype as suite


class HypeEvidenceTests(unittest.TestCase):
    def test_all_declared_assignments_use_only_legal_inputs(self):
        cases=list(suite.cases())
        expected=set(product(suite.HOLDS,("beowulf","filia"),(1,2),(False,True)))
        actual={(c["hold"],c["opponent"],c["player"],c["facing_right"]==(c["player"]==1)) for c in cases}
        self.assertEqual(actual,expected)
        self.assertEqual(len(cases),len({c["id"] for c in cases}),64)
        for case in cases:
            actor=case["player"]-1
            self.assertEqual([row[actor] for row in case["frames"]],
                             [0]*4+[16]*case["hold"]+[0]*80)
            self.assertTrue(all(row[1-actor]==0 for row in case["frames"]))
            self.assertEqual(case["meter"],[0,0])
            self.assertNotIn("setup",case)

    def fixture(self):
        case=next(c for c in suite.cases() if c["hold"]==17 and c["player"]==1)
        increment=struct.unpack("<f",struct.pack("<f",1/35))[0]
        rows=[]
        for tick in range(len(case["frames"])):
            row=dict.fromkeys(suite.FIELDS,0)
            row.update(tick=tick,life=15500,p2_life=15500,
                       move=21 if tick<4 or tick>=27 else 112 if tick<20 else 113 if tick==20 else 114,
                       hype=increment if tick>=20 else 0)
            rows.append(row)
        return case,rows

    def test_one_binary32_step_and_restoration_difference_remain_failures(self):
        case,original=self.fixture()
        host=deepcopy(original)
        bits=struct.unpack("<I",struct.pack("<f",host[20]["hype"]))[0]
        host[20]["hype"]=struct.unpack("<f",struct.pack("<I",bits+1))[0]
        result=suite.compare(case,original,host,host)
        self.assertEqual(result["status"],"different")
        self.assertEqual(result["first"]["tick"],20)
        changed=deepcopy(original);changed[20]["checksum"]=1
        self.assertEqual(suite.compare(case,original,original,changed)["status"],"different")

    def test_equal_original_miss_has_no_positive_credit(self):
        case,rows=self.fixture()
        self.assertIsNone(suite.outcome(case,rows))
        for row in rows[20:]:row["hype"]=0
        result=suite.compare(case,rows,rows,rows)
        self.assertEqual(result["status"],"unreached")
        self.assertIn("first authored Hype",result["outcome_error"])
        changed=deepcopy(rows);changed[20]["pose"]=1
        self.assertEqual(suite.compare(case,rows,changed,changed)["status"],"different")


if __name__=="__main__":unittest.main()
