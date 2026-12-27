"""Create an independent runnable folder and a record of the starting files."""
from pathlib import Path
import argparse, shutil,json,hashlib,re
base=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument('group',choices=['creative','operations','guardrails','civic','components','swarm'])
p.add_argument('name',help='A new local directory name, e.g. slow-recovery')
p.add_argument('--review',type=Path,help='Optional browser work export to preserve with the fork')
a=p.parse_args()
if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,64}',a.name):p.error('use letters, digits, dashes and underscores')
d=base/'forks'/a.name
if d.exists():p.error('choose a new name to preserve the existing trial')
s=base/('experiments/swarm' if a.group=='swarm' else a.group)
review=None
if a.review:
 review=json.loads(a.review.read_text())
 if review.get('version')!=1 or not isinstance(review.get('forks'),list):p.error('expected browser work export')
shutil.copytree(s,d,ignore=shutil.ignore_patterns('.git','__pycache__','*.pyc','*.log','tests.txt'))
start={str(x.relative_to(d)):hashlib.sha256(x.read_bytes()).hexdigest() for x in d.rglob('*') if x.is_file()}
(d/'starting-files.json').write_text(json.dumps(start,indent=1))
if review is not None:(d/'review.json').write_text(json.dumps(review,indent=1))
print(d)
