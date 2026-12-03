import sys, time, subprocess, os, json
from chip import viz_data
VIZ={}
# extra cues at section boundaries (beat, kind). All are 'l' (a woot): claps are kept for the real ends of solos and of tunes.
EXTRA={1:[(15.75,'l'),(70,'l')],2:[(81,'l'),(144,'l'),(369,'l')],3:[(14.5,'l'),(56,'l'),(84,'l'),(112,'l'),(196,'l'),(224,'l')],4:[(36,'l'),(60,'l'),(114,'l')],5:[(24,'l')],6:[(25,'l'),(126,'l'),(246,'l'),(301,'l')],7:[(10,'l')],8:[(17,'l'),(32,'l'),(116,'l'),(160,'l')],9:[(21,'l'),(60,'l'),(80,'l'),(115,'l'),(235,'l')],10:[(17,'l'),(97,'l')]}
import tracks_a as A
try:
    import tracks_b as Bm
except ImportError: Bm=None
ALL={}
for m in (A,Bm):
    if m:
        for k in dir(m):
            if k.startswith('t') and k[1:].isdigit(): ALL[int(k[1:])]=getattr(m,k)
os.makedirs('out',exist_ok=True)
for n in ([int(x) for x in sys.argv[1:]] or sorted(ALL)):
    t=time.time(); s=ALL[n](); dur,fr=s.render(f'out/{n:02d}.wav')
    for b_,k_ in EXTRA.get(n,[]): s.mark(b_,k_,'b')
    VIZ[f'{n:02d}']=viz_data(s)
    import numpy as np
    print(f"{n:02d} {s.title}: {int(dur//60)}:{int(dur%60):02d}  ({time.time()-t:.0f}s)  ev p1={len(s.ev['p1'])} p2={len(s.ev['p2'])} tri={len(s.ev['tri'])}", flush=True)

# a partial build (python3 build.py 7 9) updates only those tunes in album/viz.json
if VIZ:
    old=json.load(open('album/viz.json')) if len(VIZ)<10 and os.path.exists('album/viz.json') else {}
    old.update(VIZ); json.dump(old,open('album/viz.json','w'),separators=(',',':')); print('viz.json',os.path.getsize('album/viz.json'),'updated',sorted(VIZ))
