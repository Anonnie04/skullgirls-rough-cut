"""Guard the fallback reports against lost routes and invented completion."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from roster_destination_audit import Writer,audit_character,describe,operand
from roster_destination_progress import classify_inactive_original,summarize


class DestinationAuditTests(unittest.TestCase):
    def fixture(self):
        condition=dict(window=12,buffer=3,flags=0,reject=None,
                       steps=[dict(directions=[0,1,2],buttons=[0]+[10]*14,
                                   hold=2,invert=False,tests=[])])
        frame=dict(ticks=3,sprites=[0,7,0],flags=1,serialized_flags=0x800002,
                   script=[[1,False,[0x24,0x7fc01234],[0,0],[1,0xad]]],clear_hit=False,
                   hit=None,spawns=[],sounds=[],destroy=False,variants=[])
        target=dict(index=1,name='Immediate',successor=0,script=[],categories=[],
                    transitions=[],tick=None,frames=[frame])
        source=dict(index=0,name='Stand',successor=0,script=[],categories=[],
                    transitions=[dict(target=1,condition=condition),dict(target=1,condition=condition)],
                    tick=None,frames=[copy.deepcopy(frame)])
        table=dict(entity_name='Test',initial=[],entity_scripts=[],moves=[source,target],children=[])
        row=dict(target=1,name='Immediate',route='direct',positive_display_trials=[],
                 positive_target_trials=['successor-only'],immediate_dispatch_unproved=['successor-only'],
                 incoming=[dict(source=0,source_name='Stand',ordinal=i,target=1,condition=condition) for i in (0,1)])
        return table,dict(destinations=[row])

    def test_all_ordinals_retained_without_granting_completion(self):
        table,coverage=self.fixture()
        with tempfile.TemporaryDirectory() as tmp:
            rows=audit_character('test',table,coverage,Path(tmp))
            self.assertEqual([r['ordinal'] for r in rows[0]['incoming']],[0,1])
            self.assertEqual(len({r['condition'] for r in rows[0]['incoming']}),1)
            self.assertFalse(rows[0]['full_acceptance'])
            self.assertIn('Immediate destination',rows[0]['blockers'][0])
            text=(Path(tmp)/rows[0]['pseudocode']).read_text()
            self.assertIn('record[0] duration=3',text)
            self.assertIn('script_flags=0x1',text)
            self.assertIn('word(0x7fc01234)',text)
            raw=json.loads((Path(tmp)/'test/original-table.json').read_text())
            self.assertEqual(raw,table)

    def test_changed_ordered_source_link_is_rejected(self):
        table,coverage=self.fixture();table=copy.deepcopy(table)
        table['moves'][0]['transitions'][1]['target']=0
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError,'Ordered original link changed'):
                audit_character('test',table,coverage,Path(tmp))

    def test_raw_words_and_unknown_operations_stay_explicit(self):
        self.assertEqual(operand([0x24,0xffffffff]),'word(0xffffffff)')
        self.assertIn('bits=0x80000000',operand([0,0x80000000]))
        self.assertIn('UNRESOLVED',describe([0xff,False,[0,0],[0,0],[1,0x7f]]))

    def test_removal_is_not_described_as_removing_authored_categories(self):
        text=describe([0x77,False,[1,0x27],[0x24,0x1234],[1,0x92]])
        self.assertIn('remove_existing',text)
        self.assertIn('dynamic_categories',text)


class DestinationAccountingTests(unittest.TestCase):
    def inactive_candidate(self):
        return dict(character='parasoul',target=66,disposition='unverified',
            prepared_body_evidence=[dict(report='body.json')],
            entry_prerequisite_evidence=dict(report='entry.json',finding='Zero allowance',legal_entry_credit=False))

    def test_inactive_does_not_inflate_gameplay_or_new_implementation_credit(self):
        rows=[self.inactive_candidate(),dict(character='parasoul',target=67,disposition='new_destination_path')]
        classify_inactive_original(rows)
        report=summarize(rows)
        self.assertEqual((report['confirmed'],report['active_total'],report['inactive_original'],report['unresolved'],report['accounted']),
                         (1,1,1,0,2))
        self.assertEqual(report['counts']['new_destination_path'],1)
        self.assertFalse(rows[0]['implementation_missing'])

    def test_missing_evidence_or_unreviewed_destination_stays_open(self):
        for missing in ('prepared_body_evidence','entry_prerequisite_evidence'):
            row=self.inactive_candidate();del row[missing]
            classify_inactive_original([row])
            self.assertEqual(summarize([row])['unresolved'],1)
        row=self.inactive_candidate();row['target']=999
        classify_inactive_original([row])
        self.assertEqual(summarize([row])['unresolved'],1)

    def test_positive_gameplay_evidence_takes_precedence(self):
        row=self.inactive_candidate();row['disposition']='existing_destination_verified'
        classify_inactive_original([row])
        self.assertEqual(summarize([row])['confirmed'],1)
        self.assertEqual(summarize([row])['inactive_original'],0)


if __name__=='__main__':unittest.main()
