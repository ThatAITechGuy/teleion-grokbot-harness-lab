from pathlib import Path
import urllib.request as req, json,urllib.parse as u, time,collections
p=Path('evidence')
root=Path.home()/'Grokbot-Recovery-20261226'
class Strict(req.HTTPRedirectHandler):
 def redirect_request(self,*args):return None
def get(endpoint,out):
 h={}
 if endpoint=='mine.json':h={'Authorization':'Bearer '+json.loads((Path.home()/'.config/teleion-intel/grokbot-recovery.json').read_text())['key']}
 for n in range(3):
  try:
   r=req.build_opener(Strict).open(req.Request('https://intel.teleionlabs.com/'+endpoint,headers=h),timeout=12); d=json.load(r);break
  except Exception as e:
   if n==2:print(out,str(e));return
   time.sleep(int(getattr(e,'headers',{}).get('Retry-After','3')))
 if h:print(d['limit'],d.get('queue_room'),collections.Counter(x['state'] for x in d['bits']))
 else:print(out,len(d['items']),[x['title'][:78] for x in d['items'][:3]])
 (p/(out+'.json')).write_text(json.dumps(d,indent=1))
get('mine.json','queue')
for s in ['harness mutation','replay validation','human review','data quality','evidence routing','grok bot automation','fork workflow','claim verification','agent incident','duplicate evidence','idempotency','procedural generation']:
 get('items.json?q='+u.quote_plus(s)+'&sort=newest&limit=30',s.replace(' ','-'))
