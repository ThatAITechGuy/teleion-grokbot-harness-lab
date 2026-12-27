"""Read-only checks of historical Baltor archive bytes and score sensitivity."""
import json,sqlite3,tarfile,collections,hashlib,sys
from pathlib import Path
root=Path.home()/'projects/baltor/agent-kits'
out=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(db):return sqlite3.connect((root/db).as_uri()+'?mode=ro',uri=True)
def audit():
 c=read('kits.sqlite3');r=read('relevance-overlay.sqlite3')
 for db in (c,r):
  if db.execute('pragma integrity_check').fetchone()!=('ok',) or db.execute('pragma foreign_key_check').fetchone():raise ValueError('Database failed integrity checks')
 ix={i:(op,s,h) for i,op,s,h in c.execute('select id,operation,source_id,manifest_sha256 from kits')}
 sub={i:(op,s,t,v) for i,op,s,t,v in r.execute('select kit_id,operation,source_id,tier,score from kits')}
 assert set(ix)==set(sub) and all(ix[i][:2]==sub[i][:2] for i in ix)
 files=collections.Counter();checks=[];seen=set();ops=collections.defaultdict(list)
 for p,h,k in c.execute('select path,sha256,kits from shards order by path'):
  f=root/p
  if sha(f.read_bytes())!=h:raise ValueError('Shard mismatch '+p)
  raw=collections.defaultdict(dict)
  with tarfile.open(f,'r:gz') as t:
   for m in t:
    if not m.isfile():continue
    i,name=m.name.split('/',1)
    if name in raw[i] or m.size>2000000:raise ValueError(m.name)
    raw[i][name]=t.extractfile(m).read()
  assert len(raw)==k
  for i,d in raw.items():
   assert i not in seen;seen.add(i)
   assert sha(d['manifest.json'])==ix[i][2]
   declared=json.loads(d['manifest.json'])['files']
   assert set(d)==set(declared)|{'manifest.json'}
   for name,v in declared.items():
    if len(d[name])!=v['bytes'] or sha(d[name])!=v['sha256']:raise ValueError(name)
   files.update(d.keys())
   op,s,t,v=sub[i];ops[op].append(dict(tier=t,score=v,source=s,fixture=sha(d['fixtures/input.json']),expected=sha(d['fixtures/expected.json']),invalid=sha(d['fixtures/invalid.json']),runtime=sha(d['runtime.py'])))
  checks.append(dict(shard=p,kits=k,sha256=h))
 assert set(ix)==seen
 rows={}
 for op,a in sorted(ops.items()):
  rows[op]={'kits':len(a),'tier':dict(collections.Counter(x['tier'] for x in a)),**{k:len(set(x[k] for x in a)) for k in ['fixture','source','runtime','invalid','expected']}}
 allrows=sum(ops.values(),[])
 def select(q):
  a=[x for x in allrows if x['score']>=q]
  return dict(threshold=q,total=len(a),distinct_sources=len({x['source'] for x in a}),direct=sum(x['tier']=='direct_task_evidence' for x in a))
 return dict(archives=checks,files=sum(files.values()),kits=len(seen),sources=len(set(x['source'] for x in allrows)),runtimes=len(set(x['runtime'] for x in allrows)),input_sets=len(set(x['fixture'] for x in allrows)),operations=rows,thresholds=[select(q) for q in [0,.04,.34,.45,.46,.82,.83,.90,.91]])
if __name__=='__main__':
 report=audit()
 f=out/'report.json'
 if '--verify' in sys.argv:
  if report!=json.loads(f.read_text()):raise ValueError('results changed')
 else:f.write_text(json.dumps(report,indent=2))
 print({k:v for k,v in report.items() if k not in ('archives','operations')})
