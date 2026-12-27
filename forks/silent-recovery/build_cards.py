"""Create local review cards and check cited counts against the read-only archive."""
import hashlib,json,re,sqlite3,collections,os
from pathlib import Path
os.umask(0o077)
root=Path(__file__).resolve().parent
dbfile=Path.home()/'Grokbot-Recovery-20261226/private/index.sqlite'
c=sqlite3.connect(dbfile.as_uri()+'?mode=ro&immutable=1',uri=True)
c.execute('pragma query_only=ON')
cards=[];evidence=[]
for line in (root/'cases.psv').read_text().splitlines():
    key,title,text,verify,mutation,metric=line.split('|')
    category,body=c.execute('select category,body from archive where id=?',(key,)).fetchone()
    assert category in ['Procedures','Handoffs','Automation log']
    cards.append(dict(title=title,text=text,source='archive:'+key,verify=verify,mutation=mutation,metric=metric))
    evidence.append(dict(source='archive:'+key,category=category,body_sha256=hashlib.sha256(body.encode()).hexdigest(),observation=text))
assert len(set(b['title'] for b in cards))==len(cards)
def norm(s):return ' '.join(re.findall(r'\w+',s.lower()))
published={norm(t) for t, in c.execute("select title from archive where category='Intel'")}
assert not any(norm(b['title']) in published for b in cards)
agg=collections.Counter();routines=collections.defaultdict(set)
for body, in c.execute("select body from archive where category='Automation log'"):
    m=re.match(r"^Automation '(.+?)' (completed|failed):\n(.+)",body,re.S)
    name,status,message=m.groups()
    agg[status]+=1
    if status=='completed':kind='completed'
    elif message.startswith('The helper was stopped because the Cursor account'):kind='payer'
    elif message.startswith('The background task was interrupted'):kind='interrupted'
    elif message.startswith('The helper was stopped because Grok Bot is limiting'):kind='limited'
    else:raise ValueError('Unclassified failure')
    routines[kind].add(name)
    if kind!='completed':agg[kind]+=1
    if name=='Lead deep dive (5 every 5 min)':
        agg['five_minute_'+kind]+=1
        if kind=='completed' and 'skipped' in message.lower():agg['five_minute_skipped_mentions']+=1
expected=dict(payer=4218,interrupted=49,limited=4,completed=3446,failed=4271,five_minute_payer=1856,five_minute_completed=1541,five_minute_skipped_mentions=654)
assert all(agg[k]==v for k,v in expected.items())
assert all(len(routines[k])==v for k,v in dict(payer=30,interrupted=10,limited=3).items())
def write(name,o):(root/name).write_text(json.dumps(o,indent=2,ensure_ascii=False)+'\n')
write('cards.json',cards)
write('evidence.json',dict(database=str(dbfile),date_checked='2026-12-27',intel_titles_compared=len(published),counts=agg,distinct_routine_names={k:len(v) for k,v in routines.items()},caveat='Counts are archived reports. Overlap between exports is possible. A report can describe a skipped operation within a larger successful job.',cards=evidence))
print('Verified',len(cards),'cards against',len(published),'existing titles',dict(agg))
