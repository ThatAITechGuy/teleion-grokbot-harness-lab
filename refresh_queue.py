from pathlib import Path
import json,urllib.request,urllib.error,datetime
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args):return None
k=json.loads((Path.home()/'.config/teleion-intel/grokbot-recovery.json').read_text())['key']
req=urllib.request.Request('https://intel.teleionlabs.com/mine.json',headers={'Authorization':'Bearer '+k})
try:
 with urllib.request.build_opener(NoRedirect).open(req,timeout=12) as r:
  x=json.load(r); p=Path('evidence/latest.json');p.write_text(json.dumps(x,indent=1));print(x['limit'],x['queue_room'])
except urllib.error.HTTPError as e:print(e.code,'earlier read remains on disk')
