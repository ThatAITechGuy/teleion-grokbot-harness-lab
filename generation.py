import json,collections,hashlib
from pathlib import Path
def load(f):return json.load(open(f))
source=Path.home()/'projects/teleion-generation/bits/drafts.json'
original=load(source);D=list(original.values());by={x['link']:x for x in D}
refs={r['url']:r for r in load(Path.home()/'projects/generation-research-2026-12-27/repositories.json')}
prior={r['id'] for r in load('../Grokbot-Recovery-20261226/public/ledger.json')['bits']}
receipts={x['link']:x for x in load('evidence/latest.json')['bits'] if x['id'] not in prior}
assert len(by)==len(D)==65 and set(by)==set(receipts)
def graph(items):
 ix={x['link']:x for x in items};errors=[]
 for u,x in ix.items():
  if not x['attributes'].get('inputs') or not x['attributes'].get('outputs'):errors.append('missing IO')
  for edge in x['connections']:
   if edge['to'] not in ix:errors.append('missing target')
   elif u==edge['to']:errors.append('self link')
 return errors
assert not graph(D)
out=[]
for x in D:
 y=x['connections'][0];target=by[y['to']];u=x['link'];a=x['attributes'];t=target['attributes'];receipt=receipts[u];ref=refs.get(u,{})
 name=a.get('repository',u.split('/')[-1]);outputs=a['outputs'];inputs=a['inputs']
 m='Keep all other inputs fixed. Change one setting in '+inputs+' and compare two exports. Confirm a repeat of the baseline is reproducible before attributing a difference to the setting.'
 metric='Baseline repeatability and output differences in '+outputs+'.'
 v=ref.get('consideration','Check the exact version and export options against the project source.')+' Verify the units, supported representation and any conversion before combining tools.'
 out.append(dict(id='gen-'+receipt['id'],title=x['title'],text=x['text'],source=u,url=u,group='Generation',status='Lead',verify=v,mutation=m,metric=metric,related='gen-'+receipts[y['to']]['id'],relatedTitle=target['title'],reason=y['why'],details={'inputs':inputs,'outputs':outputs,'relation':y['kind'],'relatedInputs':t['inputs'],'relatedOutputs':t['outputs'],'receipt':receipt['id'],'receiptState':receipt['state'],'category':ref.get('category','Additional tools'),'origin':'Separate Teleion generation draft. The receipt is matched by URL. Text may differ from the submitted version.'}))
# Every broken link must be caught when its target disappears, one deletion at a time.
misses=[]
for u in by:
 filtered=[x for x in D if x['link']!=u]
 expect=sum(1 for x in filtered for r in x['connections'] if r['to']==u)
 actual=graph(filtered).count('missing target')
 assert expect==actual
 misses.append(dict(removed=u,dangling=actual))
report=dict(tools=len(D),links=sum(len(x['connections']) for x in D),errors=graph(D),deletion_tests=len(misses),targets_with_incoming_links=sum(bool(r['dangling']) for r in misses),largest_blast_radius=max(x['dangling'] for x in misses),cases=misses,source_sha256=hashlib.sha256(source.read_bytes()).hexdigest())
print({k:v for k,v in report.items() if k!='cases'})
for name,value in [('generation',out),('graph-checks',report)]:Path('evidence/'+name+'.json').write_text(json.dumps(value,indent=1,ensure_ascii=False))
