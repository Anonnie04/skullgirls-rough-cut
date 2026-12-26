"""Regressions for authentic Headrone acquisition, tag and spend evidence."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import robofortune_team_heads as probe
import robofortune_team_heads_compare as comparison


def positive():
    keys,first,second,spend=probe.keys_for(1)
    frames=[]
    for tick in range(len(keys)):
        loaded=tick>=40
        consumed=tick>=spend+100
        heads=int(loaded and not consumed)
        frames.append(dict(tick=tick,active=int(first<=tick<second),move=21,point=1,
            free=4-heads,heads=heads,children=[[2,14 if tick==spend+10 else 1]] if heads else [],
            head_moves=[14 if tick==spend+10 else 1] if heads else [],head_owner_links=[True]*heads))
    resource={k:deepcopy(frames[first-1][k]) for k in ("free","heads","children","head_moves","head_owner_links")}
    row=dict(id="test",player=1,right=True,heads=1,opponent="filia",keys=keys,first_tag=first,
        second_tag=second,spend=spend,loaded=dict(move=21,**resource),returned=dict(move=21,**resource),
        handoffs=[dict(old_slot=0,new_slot=1,resource=deepcopy(resource)),dict(old_slot=1,new_slot=0,resource=deepcopy(resource))],
        rows=frames,selections=[[spend,True,24,169]],contacts=[dict(tick=spend+90,hits=1,blocks=0,life=14650)],
        final={k:deepcopy(frames[-1][k]) for k in resource},status="confirmed")
    return row


class HeadroneEvidence(unittest.TestCase):
    def test_full_assignment_matrix(self):
        values=probe.matrix()
        self.assertEqual(len(values),24)
        self.assertEqual(len(set(values)),24)
        for h in (0,1,3):self.assertEqual(sum(v[2]==h for v in values),8)

    def test_requires_actual_spending_and_complete_recovery(self):
        row=positive()
        self.assertIsNone(probe.original_problem(row))
        row["rows"][-1]["move"]=175
        self.assertIsNotNone(probe.original_problem(row))

    def test_rejects_bench_resource_loss(self):
        row=positive();row["rows"][row["first_tag"]+20]["free"]=4
        self.assertIsNotNone(probe.original_problem(row))

    def test_rejects_owner_rebinding(self):
        row=positive();row["rows"][row["second_tag"]]["head_owner_links"]=[False]
        self.assertIsNotNone(probe.original_problem(row))

    def test_rejects_missing_native_command_and_contact(self):
        for field in ("selections","contacts"):
            row=positive();row[field]=[]
            self.assertIsNotNone(probe.original_problem(row))

    def test_rejects_missing_host_end_and_duplicate_id(self):
        with self.assertRaises(ValueError):probe.parse_host("RHEAD_BEGIN a 1 0 0\n")
        with self.assertRaises(ValueError):probe.parse_host("RHEAD_BEGIN a 1 0 0\nRHEAD_END a\nRHEAD_BEGIN a 1 0 0\n")

    def test_resource_summary_keeps_object_clock_difference(self):
        row=positive();lines=[f"RHEAD_BEGIN test {len(row['rows'])} {row['first_tag']} 0"]
        for frame in row['rows']:
            heads=0 if frame['tick']==row['spend']+99 else frame['heads']
            branches=sum(1<<m for m in frame['head_moves'])
            lines.append(f"RHEAD {frame['tick']} {frame['active']} 1 21 {frame['free']} {heads} {branches} 123")
        lines.append("RHEAD_END test")
        result,=comparison.compare([row],"\n".join(lines),0)
        self.assertTrue(result['resource_roundtrip'])
        self.assertEqual(result['status'],'different')
        self.assertEqual(result['first']['tick'],row['spend']+99)


if __name__=="__main__":unittest.main()
