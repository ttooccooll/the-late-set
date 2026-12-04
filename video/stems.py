# One signal per chip channel for every tune, for the oscilloscope strips in the video.
import sys, io, contextlib, numpy as np
import os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import chip, tracks_a, tracks_b
for n in range(1, 11):
    f = getattr(tracks_a, 't%02d' % n, None) or getattr(tracks_b, 't%02d' % n)
    with contextlib.redirect_stdout(io.StringIO()):
        s = f(); s.render('/tmp/stem.wav')
    fr, hits, NF = s.viz
    z = lambda a: np.zeros_like(a)
    def only(ch):
        g = {'p1': (fr['p1'][0], fr['p1'][1] if ch == 'p1' else z(fr['p1'][1]), fr['p1'][2]),
             'p2': (fr['p2'][0], fr['p2'][1] if ch == 'p2' else z(fr['p2'][1]), fr['p2'][2]),
             'tri': (fr['tri'][0], fr['tri'][1] if ch == 'tri' else z(fr['tri'][1])),
             'noi': (fr['noi'][0], fr['noi'][1] if ch == 'drm' else z(fr['noi'][1]), fr['noi'][2])}
        return chip.synth(g, hits if ch == 'drm' else [], NF, getattr(s, 'tri_lp', 'default'))
    out = np.stack([only(c) for c in ('p1', 'p2', 'tri', 'drm')]).astype(np.float32)
    np.save(HERE + '/stem%02d.npy' % n, out)
    print(n, out.shape, [round(float(np.abs(c).max()), 4) for c in out], flush=True)
