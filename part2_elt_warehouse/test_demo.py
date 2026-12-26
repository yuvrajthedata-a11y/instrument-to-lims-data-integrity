import unittest
from run_demo import build, ROOT, sql

class WarehouseTests(unittest.TestCase):
    def setUp(self):
        self.db=build()
    def test_snapshot(self):
        for before, expected in [(True,{'Missing':2,'Duplicate':2,'Single valid format':86}),
                                 (False,{'Missing':2,'Single valid format':88})]:
            db=build(before)
            self.assertEqual(dict(db.execute('select receipt_status,count(*) from qc_reporting group by receipt_status')),expected)
            self.assertEqual(db.execute("select count(*) from qc_reporting where active_count<>1 and reported_value is not null").fetchone()[0],0)
    def test_exceptions(self):
        counts={p.stem:len(self.db.execute(sql(p)).fetchall()) for p in (ROOT/'dbt/tests').glob('*.sql')}
        self.assertEqual({k:v for k,v in counts.items() if v},{'assert_every_requested_test_received':2,'assert_one_active_result_per_sample_test':2})
    def test_field_rules(self):
        for test,val,txt,expected in [('SEC_MAIN',98.12,None,'Precision'),('SEC_MAIN',None,None,'Missing value'),
                ('SEC_HMW',None,'<0.1','OK'),('SEC_HMW',0.1,'<0.1','Qualifier'),('POTENCY',98.5,None,'Precision'),
                ('VG_TITER',1.234e13,None,'Precision'),('VG_TITER',1.2e13,None,'OK')]:
            self.db.execute('update raw_lims__results set reported_value=?, reported_text=? where test_code=?',(val,txt,test))
            self.assertEqual(self.db.execute('select field_check from fct_active_results where test_code=?',(test,)).fetchone()[0],expected)
if __name__=='__main__':
    unittest.main()
