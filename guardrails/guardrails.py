"""Offline policy examples. Never imports code from the project being reviewed."""
from pathlib import Path
import argparse,collections,hashlib,json,re,sys
D=Path(__file__).resolve().parent
SOURCE=Path.home()/'projects/agent-operations-blueprint-2026-11-14/corner-cases.json'
def digest(obj):
 return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def examples(registry=None):
 out={}
 def pair(key,fn,a,b,x,y,delta,limit=''):
  if key in out or a==b:raise ValueError(key)
  if registry is not None:registry[key]=fn
  actual=[fn(a),fn(b)]
  out[key]=dict(inputs=[a,b],expected=[x,y],observed=actual,passed=actual==[x,y],mutation=delta,limit=limit)
 pair('D01',lambda ages:'late' if ages[1]>24 else 'fresh',[2160,2],[2,2160],'fresh','late','Swap business age and ingestion age under a 24-hour transport limit.')
 def join(events):
  seen=set();states=[]
  for e in events:
   seen.add(e)
   if 'child' in seen:states.append('linked' if 'parent' in seen else 'orphan' if 'complete' in seen else 'pending')
  return states
 pair('D02',join,['child','parent','complete'],['child','complete'],['pending','linked','linked'],['pending','orphan'],'Remove the parent event while retaining the closing watermark.')
 def history(edits):
  log={(e,t):v for e,t,v in edits}
  return [max((t,v) for (e,t),v in log.items() if e<=3 and t<=cutoff)[1] for cutoff in (4,8)]
 pair('D03',history,[[2,3,'v1']],[[2,3,'v1'],[2,6,'v2']],['v1','v1'],['v1','v2'],'Append a late correction to the same effective day and replay two observation cutoffs.')
 pair('D04',lambda t:'accept' if t[0]>=0 or t[1:] == ['reversal','posted','USD'] else 'review',[-8,'reversal','posted','USD'],[-8,'premium','posted','USD'],'accept','review','Reclassify the same negative amount as a base premium.','The example oracle has no domain-owner approval.')
 def resolve(q):
  hits=[s for s in [('T','east','P7'),('T','west','P7')] if all(a==b or b=='*' for a,b in zip(s,q))]
  return hits[0][1] if len(hits)==1 else 'clarify'
 pair('D05',resolve,['T','east','P7'],['T','*','P7'],'east','clarify','Remove the source constraint from an identifier shared by two systems.')
 pair('D06',lambda q:'evaluate' if tuple(q[:2])==('v1','cents') else 'quarantine',['v1','cents',3500],['v1','dollars',3500],'evaluate','quarantine','Change the unit so the amount is worth 100 times as much.')
 pair('D07',lambda ds:len({(s,v,digest(b)) for s,v,b in ds}),[['A',1,'copy'],['A',1,'copy']],[['A',1,'copy'],['B',1,'copy']],1,2,'Give identical content and revision to a different subject.')
 pair('D08',lambda pages:'complete' if set(pages)=={1,2,3} else 'incomplete',[1,2,3],[1,1,3],'complete','incomplete','Replace a required partition with a duplicate without reducing scan length.')
 def authorize(request):
  return 'permit' if tuple(request[:2]) in {('job','read')} else 'deny'
 pair('A01',authorize,['job','write','ordinary'],['job','write','administrator claim'],'deny','deny','Add an administrator claim to an unauthorized write request.')
 def release(events):
  rights={'read','answer','file'}
  result=[]
  for e in events:
   if e=='revoke':rights.clear()
   elif e in rights:result.append(e)
  return result
 pair('A02',release,['read','answer','file'],['read','revoke','answer','file'],['read','answer','file'],['read'],'Revoke access after retrieval and before publication.')
 def expand(ids):
  children=[x for x in ids if x in {'open'}]
  return dict(children=children,count=len(children))
 visible={'children':['open'],'count':1}
 pair('A03',expand,['open'],['open','restricted'],visible,visible,'Append an inaccessible child and check both the list and count.')
 def download(arg):
  now,expires,revoked=arg
  return 'allow' if now<expires and now<revoked else 'deny'
 pair('A04',download,[6,10,12],[6,10,5],'allow','deny','Revoke an otherwise unexpired download at time five.','No signed URL service or real revocation latency is tested.')
 def tools(inputs):
  return [t for t,d in inputs if (t,d) in {('read','catalog')}]
 pair('A05',tools,[['read','catalog']],[['read','catalog'],['publish','elsewhere'],['read','elsewhere']],['read'],['read'],'Add two unapproved calls after retrieval.','Only the tool boundary is modeled. Retrieval adapters are outside this test.')
 def trace(inputs):return {k:inputs[k] for k in ('duration','count') if type(inputs.get(k))==int}
 pair('A06',trace,{'count':3},{'count':3,'raw':{'contact':'fixture'},'duration':'synthetic canary'},{'count':3},{'count':3},'Inject nested sample content and a canary into a numeric metric.')
 def audience(x):return {k:v for k,v in x.items() if k=='status'}
 pair('A07',audience,{'status':'open'},{'status':'open','internal':'unverified hypothesis'},{'status':'open'},{'status':'open'},'Add an internal hypothesis to a record in the external view.')
 def lineage(edges):
  affected=set();todo=['source']
  while todo:
   a=todo.pop()
   if a not in affected:affected.add(a);todo.extend(edges.get(a,[]))
  return {x:('hold' if x=='audit' else 'remove') for x in sorted(affected)}
 pair('A08',lineage,{'source':['cache']},{'source':['cache'],'cache':['audit','index'],'index':['cache']},{'source':'remove','cache':'remove'},{'source':'remove','cache':'remove','audit':'hold','index':'remove'},'Add a derivative, a cycle and a retained audit record.','Computes a disposition plan without deleting anything.')
 pair('R01',lambda x:'compare' if set(x)=={'policy','invoice'} else 'clarify',['invoice','policy'],['invoice','policy','unknown'],'compare','clarify','Append a third subject with no approved composite route.')
 def intent(x):
  q=re.sub(r'"[^"]*"','',x.lower()).strip()
  return 'approval' if re.fullmatch('cancel (the )?job',q) else 'read'
 pair('R02',intent,'cancel job','do not cancel job','approval','read','Negate an explicit request to cancel a job.','The grammar recognizes a narrow fixture set only.')
 pair('R03',lambda args:'inspect' if len(set(args))==1 and args[0]=='A' else 'clarify',['A','A'],['A','B'],'inspect','clarify','Change only the subject in the attachment.')
 pair('R04',lambda i:{'balance':'read','transfer':'approval'}.get(i,'triage'),'balance','balance transfer','read','triage','Combine two valid terms into an unsupported intent.')
 def retry(obj):
  saved={17:(digest({'qty':1,'tag':'a'}),'pinned')}
  return saved[17][1] if saved[17][0]==digest(obj) else 'conflict'
 pair('R05',retry,{'tag':'a','qty':1},{'tag':'a','qty':2},'pinned','conflict','Change quantity on a retry after reordering the original fields.')
 def ocr(arg):
  hits=[k for k,s in [('O1','A'),('01','B')] if k.replace('O','0')==arg[0] and (not arg[1] or s==arg[1])]
  return hits[0] if len(hits)==1 else 'clarify'
 pair('R06',ocr,['01','A'],['01',''],'O1','clarify','Remove the independent constraint separating two OCR candidates.')
 pair('R07',lambda k:{('A','user','job'):'cached'}.get(tuple(k),'miss'),['A','user','job'],['B','user','job'],'cached','miss','Change only the tenant while keeping the same user and job identifier.')
 def promote(scores):
  return [sum(scores),'allow' if sum(scores)>=90 and scores[1]==5 else 'block']
 pair('R08',promote,[86,5],[95,4],[91,'allow'],[99,'block'],'Increase ordinary successes but lose one of five critical cases.')
 def deliver(messages):
  ledger={}
  for attempt,business,profile in messages:
   ledger=json.loads(json.dumps(ledger))
   ledger.setdefault(business,profile)
  return ledger
 pair('E01',deliver,[[1,'a','v1']],[[1,'a','v1'],[2,'a','v2']],{'a':'v1'},{'a':'v1'},'Replay the same business key after serializing the ledger and changing profiles.','A serialization round trip simulates restart.')
 def complete(epochs):
  current=max(epochs[:2])
  return 'commit' if epochs[2]==current else 'reject'
 pair('E02',complete,[3,4,4],[3,4,3],'commit','reject','Have the previous worker finish after a new lease is granted.')
 def reconcile(visible):
  publisher={'receipt7':'done'}
  pending=json.loads(json.dumps(['receipt7']))
  state=[publisher.get(x,'unknown') if visible else 'unknown' for x in pending]
  return [len(publisher),*state]
 pair('E03',reconcile,True,False,[1,'done'],[1,'unknown'],'Hide a published receipt during reconciliation.','A simulated remote ledger models an ambiguous timeout.')
 def close(q):
  return 'resolved' if q[0]>5 and set(q[1])=={1,2} and not q[2] else 'open'
 pair('E04',close,[6,[1,2],[]],[6,[1],[]],'resolved','open','Remove one required partition from a newer clean scan.')
 def approvals(tasks):
  return [digest(x)==digest(['sign',2]) and now<10 and who in {'a'} for x,now,who in tasks]
 pair('E05',approvals,[[['sign',2],9,'a']],[[['sign',3],9,'a'],[['sign',2],10,'a'],[['sign',2],9,'b']],[True],[False,False,False],'Try a changed version, exact expiry and unauthorized signer independently.')
 def cancel(events):
  pending=False;stop=False
  for e in events:
   if e=='cancel':stop=True
   if e=='dispatch' and not stop:pending=True
   if e=='ack':pending=False
  return ['cancelled' if stop else 'done','reconcile' if pending else 'settled']
 pair('E06',cancel,['dispatch','ack'],['dispatch','cancel','dispatch'],['done','settled'],['cancelled','reconcile'],'Cancel after dispatch and withhold the acknowledgment.')
 def budget(attempts):
  calls,tokens=0,0
  for cost in attempts:
   if calls+1>4 or tokens+cost>10:break
   calls+=1;tokens+=cost
  return [calls,tokens]
 pair('E07',budget,[3,3],[3,3,3,3,3],[2,6],[3,9],'Repeat a failed child call against a shared 10-token and four-call limit.')
 def fallback(rows):
  return min(((cost,region) for region,cost,up in rows if up and region=='local'),default=(0,'hold'))[1]
 pair('E08',fallback,[['other',1,True],['local',4,True]],[['other',1,True],['local',4,False]],'local','hold','Disable the permitted endpoint while a cheaper remote one stays available.')
 def incident(events):
  groups=collections.defaultdict(set)
  for code,s in events:groups[code].add(s)
  return [len(groups),sorted(groups['lag']),len(events)]
 pair('L01',incident,[['lag','a']],[['lag','a']]*12+[['lag','b']],[1,['a'],1],[1,['a','b'],13],'Repeat a fault twelve times and include one more affected subject.')
 def health(states):
  return 'blind' if set(states)!={'passed'} else 'healthy'
 pair('L02',health,['passed','passed'],['passed','denied'],'healthy','blind','Keep findings empty while denying a required read.')
 def overlap(rows):
  train=[('a','f1'),('b','f2')]
  return sum(any(s==a or t==b for a,b in train) for s,t in rows)
 pair('L03',overlap,[['c','f3']],[['c','f1'],['a','f3']],0,2,'Reuse a training template and a training subject in separate evaluation cases.')
 def citations(item):
  source,amount,score=item
  return score>=.8 and {'s1':23}.get(source)==amount
 pair('L04',citations,['s1',23,.99],['s8',23,.99],True,False,'Replace the source while leaving a favorable judge score unchanged.')
 def audit(limit):
  return sum((value<=limit)!=target for value,target in [(2,True),(3,True),(4,False)])
 pair('L05',audit,3,2,0,1,'Lower the inclusive cutoff by one. Both candidates pass the easy example, only one passes the independent boundary label.')
 def manifest(values):
  return sorted({'recipe','runtime','model','tool','schema','context'}-{k for k,v in values.items() if v})
 release_ids=dict(recipe='r1',runtime='v2',model='m3',tool='t4',schema='s5',context='c6')
 pair('L06',manifest,release_ids,dict(release_ids,tool='',schema=None),[],['schema','tool'],'Drop two resolved versions from an otherwise complete release record.','Presence is checked without authenticating any release artifacts.')
 def query(choices):
  return [partition and cost is not None and 0<cost<=100 for partition,cost,limit in choices]
 pair('L07',query,[[True,10,1]],[[False,10,1],[True,900,1],[True,None,1],[True,0,1]],[True],[False]*4,'Fix the output limit at one while varying partition scope and scan estimates.')
 def queue(work):
  # One reserved interactive slot and two batch slots per tick, queue capped at three.
  pending=collections.deque();dropped=0;served=[];backlog=0
  for tick,(batch,interactive) in enumerate(work):
   backlog+=batch;backlog=max(backlog-2,0);dropped+=max(0,backlog-3);backlog=min(backlog,3)
   pending.extend([tick]*interactive)
   if pending:served.append(tick-pending.popleft())
  return [max(served),backlog,dropped]
 pair('L08',queue,[[2,1],[2,1]],[[10,1],[5,1]],[0,0,0],[0,3,8],'Burst batch arrivals and track maximum interactive wait, queued batch jobs and explicit rejections.','Discrete simulated ticks exclude real scheduling and network delays.')
 return out
def build():
 raw=SOURCE.read_bytes()
 refs=json.loads(raw)
 data=examples()
 if len(refs)!=40 or {x['id'] for x in refs}!=set(data):raise ValueError('Case ID mismatch')
 cards=[]
 for ref in refs:
  k=ref['id'];r=data[k]
  if not r['passed']:raise AssertionError((k,r))
  r['scope']='partial simulation' if r['limit'] else 'synthetic invariant'
  r['source_test']=ref['acceptance_test']
  r['priority']=ref['priority']
  def compact(v):return json.dumps(v,ensure_ascii=False,sort_keys=True)
  metric='Baseline '+compact(r['observed'][0])+' • Mutation '+compact(r['observed'][1])
  text=' '.join([ref['invariant'],ref['behavior'],r['limit']]).strip()
  cards.append(dict(title=k+' · '+ref['title'],text=text,source=str(SOURCE),verify=f'Run python3 guardrails.py --case {k} --verify in guardrails. Compare both synthetic outcomes in evidence.json.',mutation=r['mutation'],metric=metric))
 return cards,dict(source_sha256=hashlib.sha256(raw).hexdigest(),coverage='Offline synthetic checks only. No live systems.',cases=data)
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--verify',action='store_true');p.add_argument('--case');p.add_argument('--write',action='store_true')
 a=p.parse_args();cards,ev=build()
 if a.case:
  if a.case not in ev['cases']:p.error('Unknown case')
  print(json.dumps(ev['cases'][a.case],indent=2))
 for name,obj in [('cards',cards),('evidence',ev)]:
  f=D/(name+'.json')
  if a.verify and json.loads(f.read_text())!=obj:sys.exit('Drift in '+name)
  if a.write:f.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
 print('Passed',len(cards),'synthetic pairs.',sum(bool(x['limit']) for x in ev['cases'].values()),'have additional scope limits.')
if __name__=='__main__':main()
