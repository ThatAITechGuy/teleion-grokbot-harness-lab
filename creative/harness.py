"""Offline QA probes using synthetic arrays, traces and geometry only."""
from pathlib import Path
import argparse
import itertools
import json
import math
import random
import statistics
import collections
import hashlib
import os
HERE=Path(__file__).resolve().parent

def largest_clear(blocked,w,h):
    # Deliberately exhaustive on small grids for an independent reference.
    return max(( (x2-x1)*(y2-y1)
        for x1,x2 in itertools.combinations(range(w+1),2)
        for y1,y2 in itertools.combinations(range(h+1),2)
        if all(not (x1<=x<x2 and y1<=y<y2) for x,y in blocked)), default=0)

def open_edges(triangles):
    counts=collections.Counter(tuple(sorted(edge)) for tri in triangles for edge in itertools.combinations(tri,2))
    return sum(n!=2 for n in counts.values())

def coverage(cases,k):
    return {(indexes,tuple(row[i] for i in indexes)) for indexes in itertools.combinations(range(3),k) for row in cases}

def seek_difference(order,carry):
    state=0
    result={}
    for i in order:
        x=(i/15)**2
        state=x+state*carry
        result[i]=state
    return max(abs(result[i]-(i/15)**2) for i in range(16))

def run(settings,cards):
    rows=[]
    def experiment(no,metric,values,limit,side='max',details=None):
        x,y=values
        def good(v):return v<=limit if side=='max' else v>=limit
        rows.append(dict(card=no,title=cards[no-1]['title'],measurement=metric,
             control=round(x,6),perturbed=round(y,6),criterion=side,limit=limit,
             control_pass=good(x),perturbation_detected=not good(y),details=details or {}))

    # Exact linear blend with 8-bit component values. The bad version multiplies twice.
    alpha=[0,.25,.5,.75,1]
    reference=[30,70,110,150,190]
    def blend(power):return [30*(1-a)+190*a**power for a in alpha]
    experiment(1,'mean absolute compositing error',[statistics.mean(abs(x-y) for x,y in zip(reference,blend(p))) for p in (1,2)],settings['alpha_error_max'])
    matte=[round(v*255) for v in alpha]
    experiment(2,'maximum matte mismatch',[max(abs(x-y)for x,y in zip(matte,m))for m in (matte,[0]+matte[:-1])],0)
    def seam(sequence):
        changes=sorted(abs(a-b) for a,b in zip(sequence,sequence[1:]))
        baseline=changes[math.ceil(.95*len(changes))-1]
        if baseline==0:raise ValueError('Static sequence has no motion baseline')
        return abs(sequence[0]-sequence[-1])/baseline
    cycle=[round(100+90*math.cos(2*math.pi*i/48))for i in range(48)]
    experiment(3,'wrap difference / 95th percentile',[seam(cycle),seam(cycle[:36])],1)

    # Equal average change, different affected area. The statistic detects concentration.
    diffuse=[10]*100
    local=[100]*10+[0]*90
    experiment(4,'share changing above 32 levels',[sum(v>32 for v in arr)/len(arr) for arr in (diffuse,local)],.05,details={'means':[statistics.mean(x) for x in (diffuse,local)]})
    frames=[]
    for i in range(12):
        # Two rows, one tracked feature and one neutral adjacent comparison row.
        image=[[70]*16,[70]*16];image[0][i+2]=170
        frames.append(image)
    def hit_rate(phase):
        return sum(im[0][(i+phase)%12+2]-im[1][(i+phase)%12+2] > settings['landmark_difference_min'] for i,im in enumerate(frames))/len(frames)
    def phase_gap(offset):return hit_rate(offset)-hit_rate(offset+6)
    experiment(6,'landmark hit-rate difference',[phase_gap(0),phase_gap(6)],.8,'min')
    n,fps=144,24
    experiment(8,'last sample timing error in frames',[abs(t*fps-(n-1)) for t in ((n-1)/fps,n/fps)],settings['end_frame_tolerance'])
    faces=[(0,1,2),(0,3,1),(0,2,3),(1,3,2)]
    experiment(9,'edges without exactly two incident faces',[open_edges(faces),open_edges(faces[:-1])],0)
    poses=[i%24 for i in range(73)]
    experiment(11,'excess samples at loop closure',[len(v)-72 for v in (poses[:-1],poses)],0)

    def overlap(cues):
        if any(not 0<=a<b for a,b in cues):raise ValueError('invalid cue')
        return max([0]+[end-start for (_,end),(start,_) in zip(cues,cues[1:])])
    experiment(14,'max caption overlap in ms',[overlap([(0,1000),(t,2000)]) for t in (1000,990)],settings['subtitle_overlap_allowed_ms'])
    def blinks(runs):
        return sum(b-a==1 and c-b<=2 for (_,a),(b,c) in zip(runs,runs[1:]))
    experiment(15,'one-frame gaps followed by a short cue',[blinks([(0,30),r])for r in [(30,60),(31,33)]],0)
    order=list(range(16));random.Random(26).shuffle(order)
    experiment(18,'worst seek error',[max(seek_difference(o,p) for o in (order,range(16),range(15,-1,-1)))for p in (0,.1)],settings['seek_tolerance'])
    foreground={(x,y)for x in (0,1)for y in range(6)}
    panel={(x,y)for x in (5,6)for y in range(6)}
    moved={(x-4,y)for x,y in panel}
    experiment(19,'percent of foreground obscured',[100*len(p&foreground)/len(foreground)for p in (panel,moved)],settings['max_panel_cover_pct'])
    # Exactly twelve occupied cells in both arrangements.
    dispersed={(x,y)for x in (0,2,4,6)for y in (0,2,4)}
    experiment(20,'largest empty rectangle in cells',[largest_clear(b,8,6)for b in (foreground,dispersed)],settings['required_empty_cells'],'min')
    variants=list(itertools.product((0,1),repeat=3))
    missed=variants[:-1]
    pairs=[len(coverage(c,2))for c in (variants,missed)]
    triples=[len(coverage(c,3))for c in (variants,missed)]
    experiment(23,'covered layout, motion and palette triples',triples,8,'min',{'covered_pairs':pairs})
    mask={3,4,5,6}
    def leakage(extra):
        difference=[30 if i in mask else 0 for i in range(10)]
        difference[7]=extra
        return max(d for i,d in enumerate(difference)if i not in mask)
    experiment(27,'maximum outside-mask change',[leakage(0),leakage(1)],settings['max_outside_mask_error'])
    return rows

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--settings',type=Path,default=HERE/'settings.json')
    parser.add_argument('--output',type=Path,default=HERE/'results.json')
    args=parser.parse_args()
    raw=(HERE/'cards.json').read_bytes()
    settings=json.loads(args.settings.read_text())
    known=json.loads((HERE/'settings.json').read_text())
    if set(settings)!=set(known) or any(type(v) not in (int,float) or not math.isfinite(v) or v<0 for v in settings.values()):
        parser.error('Supply all settings as finite nonnegative numbers.')
    rows=run(settings,json.loads(raw))
    summary=dict(experiments=len(rows),controls_passed=sum(r['control_pass']for r in rows),perturbations_detected=sum(r['perturbation_detected']for r in rows))
    report=dict(scope='Synthetic controls and isolated perturbations only',cards_sha256=hashlib.sha256(raw).hexdigest(),settings=settings,summary=summary,results=rows)
    if args.output.resolve() in {args.settings.resolve(),HERE/'cards.json',HERE/'settings.json'}:parser.error('Choose a separate results path.')
    args.output.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print(summary)
    return int(any(not (r['control_pass'] and r['perturbation_detected'])for r in rows))

if __name__=='__main__':
    os.umask(0o077)
    raise SystemExit(main())
