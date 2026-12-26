"""Reject missing legal charge/tag inputs and invented resource success grades."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
import squigly_team_charge as suite


def panel():
    rows = []
    for player in (1, 2):
        for right in (False, True):
            for kind in range(4):
                resource = dict(flags=kind, dragon_counter=40 if kind & 1 else 0,
                                whip_counter=40 if kind & 2 else 0)
                keys = suite.roundtrip_keys(kind, right)
                tag = len(suite.charge_keys(kind))
                frames = [dict(tick=i, active=int(tag <= i < tag+250), move=21,
                               **(resource if i else dict(flags=0, dragon_counter=0, whip_counter=0)))
                          for i in range(len(keys))]
                rows.append(dict(id=f"{player}.{right}.{kind}", player=player, right=right, kind=kind,
                                 confirmed=True, status="confirmed", keys=keys, first_tag=tag,
                                 loaded=dict(move=21, **resource), final=resource,
                                 flame_children=[56] if kind & 1 else [], flame_updates=int(bool(kind & 1)),
                                 handoffs=[dict(old_slot=0,new_slot=1,resource=deepcopy(resource)),
                                           dict(old_slot=1,new_slot=0,resource=deepcopy(resource))], rows=frames))
    return dict(sources={"fixture":"pinned"}, cases=16, full_panel=True, counts={"confirmed":16},
                ticks=sum(len(r["rows"]) for r in rows), results=rows)


class ChargeTeamEvidenceTests(unittest.TestCase):
    def test_complete_matrix_dependencies_and_actual_input_masks_are_required(self):
        bank = panel()
        self.assertEqual(len(suite.validate_original(bank, bank["sources"])),16)
        with self.assertRaises(ValueError):
            suite.validate_original(bank,{"fixture":"other"})
        bank["results"][0]["keys"][bank["results"][0]["first_tag"]]=0
        with self.assertRaises(ValueError):
            suite.validate_original(bank,bank["sources"])
        bank=panel();bank["results"].pop();bank.update(cases=15,full_panel=False,counts={"confirmed":15})
        bank["ticks"]=sum(len(r["rows"]) for r in bank["results"])
        with self.assertRaises(ValueError):
            suite.validate_original(bank,bank["sources"])

    def test_initial_charge_stage_transfer_and_flame_execution_cannot_be_forged(self):
        for alter in (lambda r:r["rows"][0].update(flags=1),
                      lambda r:r["loaded"].update(dragon_counter=0),
                      lambda r:r["handoffs"][1]["resource"].update(dragon_counter=0),
                      lambda r:r["rows"][-1].update(active=1),
                      lambda r:r.update(flame_children=[])):
            bank=panel();row=bank["results"][1];alter(row)
            with self.assertRaises(ValueError):
                suite.validate_original(bank,bank["sources"])

    def test_host_restoration_and_actual_return_counters_are_required(self):
        source=panel()["results"]
        lines=[]
        for r in source:
            value=r["final"]
            lines.append(f"CHARGE_TEAM {r['player']} {int(r['right'])} {r['kind']} "
                         f"{value['flags']} {value['dragon_counter']} {value['whip_counter']} "
                         f"{value['flags']} {value['dragon_counter']} {value['whip_counter']} 1 1 900")
        log="\n".join(lines)
        self.assertEqual(Counter(r["status"] for r in suite.compare_host(source,log,0)),{"matched":16})
        missing=suite.compare_host(source,"\n".join(lines[1:]),2)
        self.assertEqual(missing[0]["status"],"error")
        altered=log.replace("1 40 0 1 40 0 1 1 900","1 40 0 1 0 0 0 1 900",1)
        changed=suite.compare_host(source,altered,1)
        self.assertEqual(changed[1]["differences"],{"returned_dragon":[40,0]})
        with self.assertRaises(ValueError):
            suite.compare_host(source,altered,0)
        with self.assertRaises(ValueError):
            suite.compare_host(source,log.replace("1 1 900","1 0 900",1),0)

    def test_duplicate_and_false_host_grades_are_rejected(self):
        source=panel()["results"][:1]
        line="CHARGE_TEAM 1 0 0 0 0 0 0 0 0 1 1 900"
        with self.assertRaises(ValueError):
            suite.compare_host(source,line+"\n"+line,0)
        with self.assertRaises(ValueError):
            suite.compare_host(source,line.replace("1 1 900","0 1 900"),1)


if __name__=="__main__":
    unittest.main()
