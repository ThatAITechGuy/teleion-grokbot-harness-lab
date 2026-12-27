import json,re,hashlib,sqlite3,collections,csv
from pathlib import Path
from urllib.parse import urlsplit
def load(p):return json.loads(Path(p).read_text())
def save(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=1))
home=Path.home()
old=home/'Grokbot-Recovery-20261226'
db=sqlite3.connect((old/'private/index.sqlite').as_uri()+'?mode=ro&immutable=1',uri=True)
digests={}
def source(s):
 if s in digests:return digests[s]
 if s.startswith('archive:'):
  row=db.execute('select body from archive where id=?',(s[8:],)).fetchone()
  assert row,s
  h=hashlib.sha256(row[0].encode()).hexdigest()
 else:
  with open(s,'rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 digests[s]=h;return h
a=[];kit=load('components/report.json');creative={x['card']:x for x in load('creative/results.json')['results']};jobs=[json.loads(l) for l in open('operations/results.jsonl')]
for d,group in [('experiments','Swarm'),('components','Kits'),('operations','Operations'),('civic','Civic data'),('creative','Creative'),('guardrails','Guardrails'),('evidence','Upstream')]:
 for j,x in enumerate(load(d+'/cards.json'),1):
  key=d+'-'+str(j).zfill(2);s=x['source']
  x.update(id=key,group=group,hash=source(s),status='Proposed',folder=d)
  if d=='civic':
   r=load('civic/evidence.json')['rows'][j-1];assert r['title']==x['title'];x.update(status='Measured',details=r)
  if d=='operations' and j==1:x.update(status='Synthetic',details=[{k:v for k,v in row.items() if k!='trace'} for row in jobs])
  if d=='creative' and j in creative:
   assert x['title']==creative[j]['title'];x.update(status='Synthetic',details=creative[j])
  if d=='guardrails':
   r=load('guardrails/evidence.json')['cases'][x['title'][:3]];assert r['passed'];x.update(status='Synthetic',details=r)
  if d=='components':x.update(status='Measured',details=kit['thresholds'] if j<=4 else list(kit['operations'].values())[j-5])
  if d=='experiments':
   x.update(status='Synthetic',details=x.get('fixture') or {'grid':'config/mutation_swarm_grid.json','controls':17,'rotations':6,'baseline_width':4,'alternate_width':6},folder='experiments/swarm',url='https://github.com/Amarel-Taylor-Scott/idea-mutation-swarm-harness/tree/9d3453458a4890801c0ac1e7968dc270d0a0cb16')
  if d=='evidence':
   g=load(s);b=g['content'].encode()
   if hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()!=g['sha']:print('Snapshot has different serialization',s)
  a.append(x)
a.insert(1,dict(id='probe-01',group='Operations',status='Synthetic',folder='forks/silent-recovery',
 title='A slower recovery probe can win at the cutoff',
 text='In 12 synthetic return times, a five-minute check resumed 10 jobs by minute 12. Six-minute checks resumed all 12 because one landed exactly at the deadline. A notification-only pause resumed none.',
 mutation='Shift the deadline to minute 13 and vary the first probe offset. Hold the recovery times fixed.',
 metric='On-time recoveries, elapsed delay and total status checks. The horizon changes the ranking.',
 verify='Run python3 -B probe.py from forks/silent-recovery. Compare recovery at minute 11 against the final scheduled check.',
 details=Path('forks/silent-recovery/probe.txt').read_text().splitlines(),source='forks/silent-recovery/probe-results.json',hash=source('forks/silent-recovery/probe-results.json')))
prior=load(old/'public/submitted.json')
norm=lambda t:re.sub(r'[^a-z0-9]','',t.casefold())
assert len(set(norm(x['title']) for x in a))==len(a)
assert not set(norm(x['title']) for x in a)&{norm(x['bit']['title']) for x in prior}
save('cards.json',a)
with open('cards.jsonl','w') as f:
 for x in a:print(json.dumps(dict(id=x['id'],title=x['title'],text=x['text'],topic=x['group'],kind='note',attributes={k:x[k] for k in ('source','hash','verify','mutation','metric','status')}),ensure_ascii=False),file=f)
with open('review.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames='id group status title text mutation metric verify source hash'.split(),extrasaction='ignore');w.writeheader();w.writerows(a)
hits={}
for n in 'harness-mutation replay-validation human-review data-quality evidence-routing grok-bot-automation fork-workflow claim-verification agent-incident duplicate-evidence idempotency procedural-generation'.split():
 for x in load('evidence/'+n+'.json')['items']:
  if x['id'] not in hits:
   hits[x['id']]=dict(id='hit-'+x['id'],group='Intel leads',title=x['title'],text=x.get('short') or x['title'],source=x['source'],url=x['page'],status='Lead',verify='Open the indexed source and check its scope, version and evidence before relying on the claim.',mutation='Identify one condition that could change this finding. Change just that condition in a local fork.',metric='Define an observable result and a rejection threshold before testing.',queries=[])
  hits[x['id']]['queries'].append(n.replace('-',' '))
save('evidence/leads.json',list(hits.values()))
panels={}
for w in range(2,7):
 for d in range(1,4):
  f=load('evidence/panel-%s-%s.json'%(w,d));rows=[x for x in f['panel'] if x['omitted'] not in (None,'ALL')]
  panels[str(w)+str(d)]=[sum(x['upstream_all_pass'] for x in rows),sum(x['upstream_paths'] for x in rows),sum(x['variant_paths'] for x in rows)]
result=dict(generation=load('evidence/generation.json'),cards=a,leads=list(hits.values()),panels=panels,thresholds=kit['thresholds'],pages=load('evidence/public-pages.json'))
print(len(a),collections.Counter(x['status'] for x in a),len(hits),len(digests),panels['42'])
save('evidence/source-checks.json',digests)
if Path('template.html').exists():
 data=json.dumps(result,ensure_ascii=True,separators=(',',':')).replace('<','\\u003c')
 Path('Open.html').write_text(Path('template.html').read_text().replace('LAB_DATA',data))
