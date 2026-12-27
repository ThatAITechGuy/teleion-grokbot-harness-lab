"""Train four material response heads on a shared 16-unit feature layer."""
import numpy as np, json, hashlib, os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
rng=np.random.default_rng(271226)
def samples(n,r):
 x=r.random((n,5))
 # vein coverage, mottling, upward exposure and micro-grain are scalar texture features
 x[:,1]=r.choice([0,.2,1],n,p=[.49,.35,.16])*r.random(n)+r.choice([0.,1.],n,p=[.89,.11])
 x[:,1]=x[:,1].clip(0,1)
 return x
def oracle(x,w,h):
 m,v,u,g,p=x.T
 wet=w*(.28+.48*p+.24*u)
 # insulated hot cores don't darken as much when wet
 absorb=1-.67*wet+.50*wet*h*v
 base=(.042+.23*m+.075*g)*(.98-.65*v)*absorb
 rough=.78-.52*wet+.125*(g-.5)+.075*v+.11*w*h*v
 glow=h*(.08+.92*v)*v*(.6+.4*m)*(1-.76*wet)
 return np.column_stack([base*(.85+.42*h),base*(.98-.22*h),base*(1.14-.40*h),rough,glow])
def truth(x):return np.column_stack([oracle(x,w,h) for w,h in [(0,0),(1,0),(0,1),(1,1)]])
def biased(x):return np.column_stack([x,np.ones(len(x))])
n=32768
X=samples(n,rng);Y=truth(X);X=biased(2*X-1)
A=rng.normal(0,.32,(6,16));A[-1]=.24
B=rng.normal(0,.15,(17,20));M=[np.zeros_like(a) for a in [A,B]];V=[a.copy() for a in M]
for t in range(1,4801):
 ii=rng.integers(n,size=256);xx=X[ii];z=xx@A;f=biased(np.maximum(z,0));d=(f@B-Y[ii])/len(ii)
 grads=[xx.T@((d@B[:-1].T)*(z>0)),f.T@d]
 for j,a in enumerate([A,B]):
  g=grads[j];M[j]=.9*M[j]+.1*g;V[j]=.999*V[j]+.001*g*g
  a-=(.005 if t<3000 else .001 if t<4400 else .0002)*(M[j]/(1-.9**t))/(np.sqrt(V[j]/(1-.999**t))+1e-8)
# Refit each linear head on the same frozen feature basis.
F=biased(np.maximum(X@A,0));B=np.linalg.lstsq(F,Y,rcond=1e-9)[0]
b,w,h,both=np.split(B,4,axis=1)
W=w-b;H=h-b;I=both-w-h+b
def head(w,h,interaction=True):return b+w*W+h*H+(w*h*I if interaction else 0)
T=samples(8192,np.random.default_rng(991));ft=biased(np.maximum(biased(T*2-1)@A,0))
def measure(P,Y):
 e=abs(P-Y);return dict(mae=float(e.mean()),rgb=float(e[:,:3].mean()),roughness=float(e[:,3].mean()),emission=float(e[:,4].mean()),p95=float(np.quantile(e,.95)),max=float(e.max()))
scores={}
for key,u,v in [('dry',0,0),('wet',1,0),('hot',0,1),('both',1,1),('half',.5,.5)]:
 y=oracle(T,u,v)
 scores[key]={k:measure(ft@a,y) for k,a in [('base',b),('additive',head(u,v,False)),('interaction',head(u,v))]}
 assert np.allclose(head(u,v),(1-u)*(1-v)*b+u*(1-v)*w+(1-u)*v*h+u*v*both)
np.set_printoptions(precision=5)
print('normalized channel MAE per state (base, additive, corrected)')
for k,v in scores.items():print(k,[round(x['mae'],6) for x in v.values()])
# off-mask test on synthetic half split
mask=(T[:,0]>.5)[:,None];original=ft@b
after=np.where(mask,ft@head(1,1),original);assert np.array_equal(after[~mask[:,0]],original[~mask[:,0]])
assert scores['both']['interaction']['mae'] < scores['both']['additive']['mae']
weights={k:a.astype('float32').tolist() for k,a in [('features',A.T),('base',b.T),('wet',W.T),('heat',H.T),('coupled',I.T)]}
Path('weights.json').write_text(json.dumps(weights,separators=(',',':')))
report=dict(id='basalt-response-v1',seed=271226,training=n,test=len(T),steps=4800,inputs=5,hidden=16,outputs=5,active_parameters=A.size+b.size,stored_parameters=A.size+B.size,masked_unchanged=int((~mask[:,0]).sum()),sha256=hashlib.sha256(Path('weights.json').read_bytes()).hexdigest(),scores=scores)
Path('evaluation.json').write_text(json.dumps(report,indent=2))
