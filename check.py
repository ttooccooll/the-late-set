import sys, numpy as np
import build
from chip import *
for n in ([int(x) for x in sys.argv[1:]] or sorted(build.ALL)):
    s=build.ALL[n]()
    r={}
    for ch in ('p1','p2','tri'):
        ns=[e['n'] for e in s.ev[ch]]; r[ch]=(min(ns),max(ns))
    lo_ok = r['p1'][0]>=45 and r['p2'][0]>=40 and r['tri'][0]>=26
    print(n, s.title, {k:(round(a,1),round(b,1)) for k,(a,b) in r.items()}, 'OK' if lo_ok else 'RANGE?')
