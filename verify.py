"""Run from any directory. Read-only against source archives."""
from pathlib import Path
import sys,subprocess,hashlib,json,datetime
base=Path(__file__).resolve().parent
jobs=[('components','kit_audit.py --verify'),('civic','civic.py --verify'),('civic','-m unittest -q test_civic'),('creative','-m unittest -q test_harness'),('operations','-m unittest -q test_replay'),('guardrails','guardrails.py --verify'),('guardrails','-m unittest -q test_guardrails'),('experiments/swarm','-m unittest -q test_replay')]
logs=[]
for folder,cmd in jobs:
 p=subprocess.run([sys.executable,'-B',*cmd.split()],cwd=base/folder,text=True,capture_output=True,timeout=150)
 print(folder,cmd,'PASS' if p.returncode==0 else p.stderr[-900:],flush=True)
 logs.append(dict(folder=folder,command='python3 -B '+cmd,passed=p.returncode==0,output=(p.stdout+p.stderr)[-1200:]))
for w in range(2,7):
 for d in range(1,4):
  f=base/'evidence'/('panel-%s-%s.json'%(w,d))
  subprocess.run([sys.executable,'-I','-B','evidence_replay.py','--width',str(w),'--depth',str(d),'--output',str(f)],cwd=base/'experiments/swarm',check=True,capture_output=True)
  a=json.loads(f.read_text())
  assert a['missed']==17*(6-w) and a['variant_missed']==0
  if d==2 and w in (4,6):
   assert a==json.loads((base/'evidence'/('fork.json' if w==4 else 'all-six.json')).read_text())
print('15 width and depth combinations checked')
(base/'verification.json').write_text(json.dumps(dict(timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),tests=logs,panel_configurations=15),indent=2))
assert all(r['passed'] for r in logs)
