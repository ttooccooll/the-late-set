import json, sys, io, contextlib
import chip, tracks_a, tracks_b
from chip import Song
REG={}
def wrap(mod):
    orig=mod.lick
    def lk(s, ch, P, t0, text, inst, *a, **k):
        from fractions import Fraction
        d=1.0; t=t0; last=t0
        for raw in text.split():
            if raw=='|' or raw[0]=='@': continue
            if ':' in raw: head,ds=raw.rsplit(':',1); d=float(Fraction(ds))
            else: head=raw
            if head!='r': last=t+d
            t+=d
        REG.setdefault(id(s),[]).append((ch,t0,t,last,k.get('tag','')))
        return orig(s,ch,P,t0,text,inst,*a,**k)
    mod.lick=lk
wrap(tracks_a); wrap(tracks_b)
viz=json.load(open('album/viz.json'))
import re; EXTRA=eval(re.search(r"EXTRA=(\{.*\})\n",open('build.py').read()).group(1))
for n in range(1,11):
    f=getattr(tracks_a,'t%02d'%n,None) or getattr(tracks_b,'t%02d'%n)
    with contextlib.redirect_stdout(io.StringIO()): s=f()
    sec=lambda b: s.sec(b)+Song.LEADIN/60.0
    print(f"\n=== {n:02d} {s.title}")
    for ch,a,b,last,tag in REG.get(id(s),[]): print(f"   solo {ch} {tag:12s} beats {a:6.1f}-{b:6.1f}  = {sec(a):6.2f}s - {sec(b):6.2f}s  (last note ends {sec(last):6.2f}s)")
    marks=sorted(getattr(s,'marks',[]))
    for b_,k_ in EXTRA.get(n,[]): marks.append((b_,k_,'X'))
    for m in sorted(marks):
        if m[1]!='l' or m[2]=='X': print(f"   mark {m[1]}{m[2]} beat {m[0]:6.2f} = {sec(m[0]):6.2f}s")
    G=lambda e,k,i: e[k] if isinstance(e,dict) else e[i]
    ev=[(sec(G(e,'t',0)),sec(G(e,'t',0)+G(e,'d',1)),ch) for ch in ('p1','p2','tri') for e in s.ev[ch]]
    print('   last note starts',round(max(e[0] for e in ev),2),'ends',round(max(e[1] for e in ev),2),' kept cues:',' '.join(f"{c[0]}{c[1]}{c[2]}" for c in viz['%02d'%n]['cues']))
