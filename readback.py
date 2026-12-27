from pathlib import Path
import json,urllib.parse,subprocess,re,time
a=json.load(open('../Grokbot-Recovery-20261226/public/ledger.json'))['bits']
out=Path('evidence/public-pages.json')
def norm(s):return re.sub(r'[^a-z0-9]+',' ',s.lower()).strip()
expect={norm(x['title']):x for x in a}
found={}
for x in a[::-1]:
 if x['id'] in found:continue
 words=sorted([w for w in norm(x['title']).split() if len(w)>3],key=len,reverse=True)
 q=' '.join(words[:3]);url='https://intel.teleionlabs.com/items.json?sort=newest&limit=60&q='+urllib.parse.quote_plus(q)
 r=subprocess.run(['curl','-fsS','--max-time','10',url],capture_output=True)
 if r.returncode:continue
 for hit in json.loads(r.stdout).get('items',[]):
  y=expect.get(norm(hit['title']))
  if y and hit.get('source','').rstrip('/')==y['link'].rstrip('/'):
   found[y['id']]={'id':y['id'],'title':y['title'],'url':hit['page'],'source':hit['source']}
 out.write_text(json.dumps(list(found.values()),indent=2))
 if len(found)>=json.load(open('evidence/queue.json'))['limit']['shown']:break
 time.sleep(.35)
print(len(found))
