# Recompute only the cue lists in album/viz.json from the arrangements (no audio render needed).
import json, io, contextlib, re
import tracks_a, tracks_b, cues
EXTRA = eval(re.search(r"EXTRA=(\{.*\})\n", open('build.py').read()).group(1))
viz = json.load(open('album/viz.json'))
for n in range(1, 11):
    f = getattr(tracks_a, 't%02d' % n, None) or getattr(tracks_b, 't%02d' % n)
    with contextlib.redirect_stdout(io.StringIO()): s = f()
    for b_, k_ in EXTRA.get(n, []): s.mark(b_, k_, 'b')
    dropped = []; viz['%02d' % n]['cues'] = cues.export(s, dropped)
    print('%02d' % n, s.title)
    for c in viz['%02d' % n]['cues']: print('   %6.2f %s%s  %s' % (c[0], c[1], c[2], c[3] if len(c) > 3 else ''))
    if dropped: print('   dropped (nothing happens there):', ' '.join(str(d) for d in dropped))
json.dump(viz, open('album/viz.json', 'w'), separators=(',', ':'))
