"""Run paired, aggregate-only checks against two local read-only historical snapshots."""
import argparse,hashlib,json,sqlite3,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=Path.home()/'Downloads/Grok-Bot-Recovery-2026-12-25/Continuation'
sources={'m':'Municipal/Municipal.sqlite','v':'Chicago/Chicago.sqlite'}
cases=[]
def case(key,title,scope,first,second,explain,mutation,query,db='m'):
 cases.append(dict(id=key,title=title,scope=scope,baseline=first,variant=second,interpretation=explain,mutation=mutation,sql=query,db=db))
def permits(key,title,city,first,second,explain,mutation,expr,condition='1'):
 assert city in {'Chicago','San Francisco','New York','Seattle','Austin'}
 case(key,title,city+' permit snapshot',first,second,explain,mutation,f"SELECT {expr} FROM permits WHERE city='{city}' AND ({condition})")
def chi(*a):permits(a[0],a[1],'Chicago',*a[2:])
def ny(*a):permits(a[0],a[1],'New York',*a[2:])
def sf(*a):permits(a[0],a[1],'San Francisco',*a[2:])
def violation(key,title,first,second,explain,mutation,sql):
 case(key,title,'Chicago historical citation sample',first,second,explain,mutation,sql,'v')
wh="building_class IN ('E1','E2','E7','E9')"
def lot(key,title,first,second,explain,mutation,expr,condition='1',links=False):
 table='permits JOIN lots ON tax_lot=bbl' if links else 'lots'
 case(key,title,'New York PLUTO extract'+(' joined to permit rows' if links else ''),first,second,explain,mutation,f"SELECT {expr} FROM {table} WHERE ({condition})")
chi('status','Chicago completion reporting depends on which statuses are visible','rows with an issue date','rows with a populated status','A completion dashboard needs a separate unknown bucket. An issue date cannot stand in for completion.','Compare the coverage of two fields before choosing the workflow trigger.',"COUNT(issued),COUNT(NULLIF(status,''))")
chi('elevator','A status filter removes the entire Chicago elevator sample','elevator records','elevator records with a known status','Do not interpret the filtered count as a lack of elevator work. Keep a separate missing-status queue.','Require a populated status on the same elevator equipment cohort.',"COUNT(*),COUNT(NULLIF(status,''))","kind LIKE '%ELEVATOR EQUIPMENT'")
chi('signs','Ward assignment loses some Chicago sign records','sign permits','sign permits mapped to a ward','Keep the unmapped balance in territory totals instead of allocating it to a nearby ward.','Require a nonempty ward for sign permits.',"COUNT(*),COUNT(NULLIF(ward_or_zip,''))","kind LIKE '%SIGNS'")
chi('scaffold','Ward 42 changes the apparent size of Chicago scaffolding activity','all scaffold records','scaffold records outside Ward 42 with a known ward','Check whether one area dominates a branch estimate before forecasting citywide demand.','Exclude Ward 42 and missing ward codes.',"COUNT(*),SUM(COALESCE(ward_or_zip,'') NOT IN ('','42'))","kind LIKE '%SCAFFOLDING'")
chi('demolition','Chicago demolition rows are concentrated in older years','all demolition records','records issued from 2020 onward','A historical count cannot size current demolition demand. The narrow result may reflect the archive extract.','Apply a 2020 floor to issuance dates.',"COUNT(*),SUM(issued>='2020-01-01')","kind LIKE '%WRECKING/DEMOLITION'")
chi('construction','Chicago new construction has a distinct completion subset','new construction records','records marked COMPLETE','Keep issuance and recorded completion as separate stages in a builder pipeline. Remaining rows need their own status review.','Restrict the same category to COMPLETE.',"COUNT(*),SUM(status='COMPLETE')","kind LIKE '%NEW CONSTRUCTION'")
chi('renovation','The choice of Chicago source page changes the renovation count','renovation rows on page 13','renovation rows on page 41','Each source page contains 20,000 rows. Their differing mix makes a single page unreliable for estimating a renovation share.','Swap the source part while holding its size constant. Part numbers are archive identifiers, not dates.',"SUM(part=13),SUM(part=41)","kind LIKE '%RENOVATION/ALTERATION'")
chi('separation','Keep the Chicago Easy and Express categories distinct','Easy Permit Process records','Easy plus Express records','Combining these labels silently broadens the cohort. Preserve the raw permit type when comparing intake processes.','Include the separately labeled Express Permit Program.',"SUM(kind LIKE '%EASY PERMIT PROCESS'),SUM(kind LIKE '%EASY PERMIT PROCESS' OR kind LIKE '%EXPRESS PERMIT PROGRAM')")
chi('spelling','A punctuation filter can drop Chicago Express records','records matching the literal ASCII prefix','records matched after normalizing the dash','Retain both original and normalized permit labels so a formatting change can be audited.','Normalize the en dash only before matching the permit prefix.',"SUM(kind LIKE 'PERMIT - %'),SUM(REPLACE(kind,'–','-') LIKE 'PERMIT - %')")
violation('dockets','Chicago docket count differs from citation count','distinct violation keys','distinct docket keys','Use a docket for hearing workload and a citation for violation review. Multiple citations can share a docket.','Change the grouping key and hold the historical sample fixed.',"SELECT COUNT(DISTINCT violation_key),COUNT(DISTINCT docket_key) FROM violations")
violation('repeats','A repeat threshold changes Chicago location review volume','anonymous location keys with at least two citations','keys with at least five citations','The location keys represent normalized strings. The counts cannot establish building identities, present vacancy or wrongdoing.','Raise the citation threshold from two to five per anonymous key.',"SELECT SUM(n>=2),SUM(n>=5) FROM (SELECT location_key,COUNT(DISTINCT violation_key) n FROM links GROUP BY location_key)")
violation('hearing','Hearing interval review is sensitive to the cutoff','citation intervals of at least 90 days','intervals of at least 180 days','Intervals run from issuance to the last recorded hearing. They do not measure time to resolution.','Double the lower bound and exclude dates preceding issuance.',"SELECT SUM(n>=90),SUM(n>=180) FROM (SELECT JULIANDAY(last_hearing_date)-JULIANDAY(issued_date) n FROM violations WHERE hearing_before_issue=0)")
violation('bothcodes','Counting a code alone misses most paired Chicago citations','citations listing only 13-12-125','citations listing 13-12-125 alone or paired','An exact match and a code membership check answer different questions. Keep one citation per key when measuring overlap.','Include mixed-code records without double counting citations.',"SELECT SUM(code_group='13-12-125'),SUM(code_group IN ('13-12-125','13-12-125+13-12-140')) FROM violations")
violation('outcome','Chicago enforcement review changes when non-suits are separated','citation records','records outside the City non-suit label','Other dispositions can still include dismissals or findings of no liability. Use this only for administrative review.','Exclude the exact disposition label City non-suit.',"SELECT COUNT(*),SUM(disposition!='City non-suit') FROM violations")
ny('job','Job counts differ from New York permit-row counts','dated permit rows','distinct job numbers on those rows','Deduplicate at the job level when sizing a job review queue. One job number can refer to multiple permit rows.','Replace row counting with distinct populated job keys.',"COUNT(*),COUNT(DISTINCT NULLIF(local_key,''))","issued IS NOT NULL")
ny('freshness','A New York issue-date floor removes older inventory','dated records','dated records since 2000','This historical archive spans decades. Set a date floor before using it for activity comparisons.','Exclude observations before January 2000.',"COUNT(issued),SUM(issued>='2000-01-01')")
ny('inprocess','New York in-process status can coexist with an issue date','IN PROCESS rows','IN PROCESS rows with a date','Do not infer a permit was released solely from a nonempty issue date. Send conflicts for review.','Apply an issue-date requirement within the in-process group.',"COUNT(*),COUNT(issued)","status='IN PROCESS'")
lot('warehouse','A storage-area requirement changes the New York warehouse cohort','warehouse-class lots','warehouse-class lots with positive storage area','A missing or zero area can reflect reporting conventions. Preserve the class-only baseline when filtering for measured space.','Require positive reported storage square footage.',"COUNT(*),SUM(COALESCE(storage_sqft,0)>0)",wh)
lot('industrial','Warehouse screening omits other industrial lots','industrial land-use lots','industrial lots in the warehouse classes','Check whether the request includes manufacturing uses before narrowing the search to warehouse classes.','Intersect land use 06 with classes E1, E2, E7 and E9.',f"COUNT(*),SUM({wh})","land_use='06'")
lot('borough','Brooklyn dominates this historical warehouse extract','warehouse-class lots','warehouse-class lots outside Brooklyn','The extract has uneven borough coverage. Do not extrapolate these ratios to the entire city.','Repeat the classification with BK excluded.',"COUNT(*),SUM(borough!='BK')",wh)
lot('join','Warehouse joins create more permit rows than distinct lots','permit-to-lot joins','unique lots represented','Count linked lots once for property coverage. Tax classification and permit dates may reflect different periods.','Deduplicate matched rows by full borough, block and lot key.',"COUNT(*),COUNT(DISTINCT bbl)",wh+" AND city='New York'",True)
lot('recentjoin','Few linked New York warehouse records have recent issue dates','all warehouse permit links','links dated from 2020 onward','Do not treat a match to a current-looking class label as evidence of a recent permit.','Restrict permit dates after joining on the exact lot key.',"COUNT(*),SUM(issued>='2020-01-01')",wh+" AND city='New York'",True)
sf('cancelled','An issue date survives on some cancelled San Francisco records','cancelled rows','cancelled rows with an issue date','A dated row is insufficient for a list of active work. Test current recorded status independently.','Find the overlap of cancelled status and a populated date.',"COUNT(*),COUNT(issued)","status='cancelled'")
sf('alterations','Two San Francisco alteration categories give different market sizes','dated additions, alterations or repairs','dated records also including OTC alterations','Choose the service scope before measuring the extract. Retain the permit type for routing.','Add the separate OTC alterations category to the dated cohort.',"SUM(kind='additions alterations or repairs'),SUM(kind IN ('additions alterations or repairs','otc alterations permit'))","issued IS NOT NULL")
sf('wood','San Francisco wood-frame construction changes a generic category search','dated records labeled new construction','dated records including the wood-frame category','Exact label searches can leave out a major construction category. Compare both scopes before setting a materials forecast.','Include the separately classified wood-frame permits.',"SUM(kind='new construction'),SUM(kind IN ('new construction','new construction wood frame'))","issued IS NOT NULL")

def dbfile(root,key):return (root/sources[key]).resolve()
def read_only(p):
 c=sqlite3.connect(p.as_uri()+'?mode=ro&immutable=1',uri=True)
 c.execute('PRAGMA query_only=ON')
 c.execute('PRAGMA trusted_schema=OFF')
 return c
def compare(c,scenario):
 a,b=c.execute(scenario['sql']).fetchone()
 if not all(type(n)==int and n>=0 for n in (a,b)):raise ValueError('Invalid aggregate count')
 return dict(**scenario,base_count=a,variant_count=b,difference=b-a)
def card(r,root):
 a,b=r['base_count'],r['variant_count']
 return dict(title=r['title'],text=f"{r['scope']}. The extract contains {a:,} {r['baseline']} and {b:,} {r['variant']}. {r['interpretation']}",source=str(dbfile(root,r['db'])),verify=f"From the civic folder run python3 civic.py --case {r['id']} --verify. Inspect both counts and the saved SQL in evidence.json.",mutation=r['mutation'],metric=f"{r['baseline']} = {a:,} | {r['variant']} = {b:,} | difference {b-a:+,}")
def run(root,which=None):
 cs={};rows=[]
 try:
  for scenario in cases:
   if which and scenario['id']!=which:continue
   k=scenario['db']
   if k not in cs:cs[k]=read_only(dbfile(root,k))
   rows.append(compare(cs[k],scenario))
 finally:
  for db in cs.values():db.close()
 return rows
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('--root',type=Path,default=ROOT)
 ap.add_argument('--case',choices=[x['id'] for x in cases])
 ap.add_argument('--verify',action='store_true')
 ap.add_argument('--output',type=Path)
 opt=ap.parse_args()
 rows=run(opt.root,opt.case)
 for r in rows:print(r['id'],r['base_count'],r['variant_count'],r['difference'],flush=True)
 checks={k:hashlib.sha256(dbfile(opt.root,k).read_bytes()).hexdigest() for k in {r['db'] for r in rows}}
 if opt.verify:
  old=json.loads((HERE/'evidence.json').read_text())
  refs={r['id']:r for r in old['rows']}
  if any(refs.get(x['id'])!=x for x in rows) or any(old['sha256'][k]!=v for k,v in checks.items()):sys.exit('Evidence drift detected')
  print('Verified',len(rows),'paired counts and source fingerprints')
 if opt.output:
  if opt.case and opt.output.resolve()==HERE:sys.exit('Select another output folder for a subset')
  opt.output.mkdir(parents=True,exist_ok=True)
  for fn,obj in [('evidence',dict(sha256=checks,rows=rows)),('cards',[card(r,opt.root) for r in rows])]:
   (opt.output/(fn+'.json')).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':main()
