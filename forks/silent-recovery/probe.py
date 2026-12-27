"""Use one read-only capacity probe for the affected account at a bounded cadence."""
from replay import Event,replay
import json
from pathlib import Path
def run(wait,recovery,probe_ok=True):
 if wait is not None and (type(wait) is not int or wait<1):raise ValueError('positive integer wait required')
 events=[Event(0,'A','sync','payer_empty'),Event(0,'B','reply','reported_complete',True)]
 probes=0;held=True
 for minute in range(1,13):
  ready=minute>=recovery
  if held and wait and minute%wait==0:
   probes+=1
   if ready and probe_ok:
    held=False
    events.append(Event(minute,'A','-','capacity_confirmed'))
  events.append(Event(minute,'A','sync','reported_complete' if ready else 'payer_empty',ready))
 r=replay(events,'scoped')
 completed=[x['minute'] for x in r['trace'] if x['decision']=='delivered' and x['scope']=='A']
 return dict(interval=wait,recovery=recovery,probes=probes,delay=completed[0]-recovery if completed else None,other_account_delivered=any(x['decision']=='delivered' and x['scope']=='B' for x in r['trace']),unique=r['unique_deliveries'],denials=r['payer_denials'])
if __name__=='__main__':
 rows=[run(w,t) for w in [None,1,2,3,4,5,6] for t in range(1,13)]
 assert all(x['denials']==1 and x['other_account_delivered'] for x in rows)
 assert run(2,3,False)['unique']==1
 for w in [None,1,2,3,4,5,6]:
  a=[x for x in rows if x['interval']==w]
  print(w,'probes',sum(x['probes'] for x in a),'completed',sum(x['unique']==2 for x in a),'max delay',max((x['delay'] for x in a if x['delay']!=None),default=None))
 Path(__file__).with_name('probe-results.json').write_text(json.dumps(rows,indent=1))
