"""Run the Silver/Gold SQL against local CSV snapshots. Python 3.9+, no credentials."""
import tempfile, csv, sqlite3, math, re, statistics
from pathlib import Path
from collections import Counter
ROOT = Path(__file__).resolve().parent
P1 = ROOT.parent / 'part1_scientific_content_and_verification'
OUT = None
SOURCES = {'lims__results':'lims_results_extract','lims__sample_worklist':'lims_sample_worklist_extract',
           'benchling__batches':'benchling_batches','veeva__quality_events':'veeva_quality_events'}

def read(path):
    with path.open(encoding='utf8',newline='') as handle:
        return list(csv.DictReader(handle))

def write(name, rows):
    with (OUT / (name+'.csv')).open('w',newline='',encoding='utf8') as handle:
        w = csv.DictWriter(handle,fieldnames=list(rows[0].keys()),lineterminator='\n')
        w.writeheader()
        w.writerows(map(dict,rows))

def sql(path):
    return re.sub(r"\{\{ ref\('([a-z_]+)'\) \}\}",r"\1",path.read_text())

def build(before=True):
    db = sqlite3.connect(':memory:')
    db.row_factory = sqlite3.Row
    db.create_function('power',2,pow)
    db.create_function('floor',1,math.floor)
    db.create_function('log',2,lambda b,x: math.log10(x))
    for key, name in SOURCES.items():
        path = ROOT/'data_sources'/(name+'.csv')
        if before and key=='lims__results':
            path = P1/'4_production_verification/lims_extract/lims_results_extract.csv'
        rows = read(path)
        cols = list(rows[0].keys())
        types = {'source_version':'INTEGER','reported_value':'REAL'}
        fields = ','.join(c+' '+types.get(c,'TEXT') for c in cols)
        db.execute(f'create table raw_{key} ({fields})')
        db.executemany(f'insert into raw_{key} values ('+','.join('?' for c in cols)+')',
                       [[v or None for v in row.values()] for row in rows])
        where = " where result_status='Active'" if key=='lims__results' else ''
        db.execute(f'create view stg_{key} as select * from raw_{key}'+where)
    for model in ['silver/dim_batch','silver/fct_requests','silver/fct_active_results',
                  'gold/qc_reporting','gold/qc_summary','gold/quality_events']:
        path = ROOT/'dbt/models'/(model+'.sql')
        db.execute('create view '+path.stem+' as '+sql(path))
    return db

def run():
    global OUT
    OUT = Path(tempfile.mkdtemp(prefix='qc-run-',dir=ROOT))
    print('Report directory:',OUT)
    after = build(False)
    write('after_correction',after.execute('select * from qc_summary order by 1,2').fetchall())
    db = build()
    for view in ['qc_reporting','qc_summary','quality_events']:
        write(view,db.execute('select * from '+view+' order by 1,2').fetchall())
    checks = []
    for path in sorted((ROOT/'dbt/tests').glob('*.sql')):
        n = len(db.execute(sql(path)).fetchall())
        checks.append(dict(check=path.stem,exception_rows=n))
    write('test_counts',checks)
    print(checks)
    recon = {(r['sample_id'],r['test_code']):r['status'] for r in
             read(P1/'4_production_verification/output/reconciliation_report.csv')}
    review = {(r['sample_id'],r['test_code']):r['rbe_decision'] for r in
              read(P1/'5_control_limits_and_rbe/output/rbe_decisions.csv')}
    rows = []
    for r in db.execute('select * from qc_reporting order by sample_id,test_code'):
        k = r['sample_id'],r['test_code']
        rows.append(dict(r,transfer_check=recon.get(k,'Unverified'),review_route=review.get(k,'No active result')))
    write('qc_dashboard',rows)
    print(Counter(r['receipt_status'] for r in rows),Counter(r['review_route'] for r in rows))
    controls = read(P1/'5_control_limits_and_rbe/output/assay_control_limits.csv')
    for name in sorted(set(r['control'] for r in controls)):
        group = sorted([r for r in controls if r['control']==name],key=lambda r:r['run_date'])
        base = [float(r['value']) for r in group[:6]]
        for r in group:
            z=(float(r['value'])-statistics.mean(base))/statistics.stdev(base)
            r['baseline_z']=round(z,4)
            r['outside_3sd']=abs(z)>3
    write('control_trends',controls)
    print('Outside limits:',[(r['control'],r['run_date']) for r in controls if r['outside_3sd']])

if __name__=='__main__':
    run()
