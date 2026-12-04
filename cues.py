"""Cues for the game, taken from the arrangement itself.

A cue is [seconds, kind, who, line]. kind 's' is the end of a solo and 'e' the end of the tune (clap); 'l' is a moment
worth a woot. Every 'l' cue carries a line of text, and every word of that line is worked out here from the notes and the
chord chart: which note is held and what degree of which chord it is, how many notes are in a drum fill and on which
drums, which keys a modulation goes between, what the ratio of a cross-rhythm is. "High" is said only of a note that is
high, a count only of things counted. A place where nothing of the kind can be found gets no cue, so the game never
describes something the band did not play.
"""
import re
import chip
from chip import Song
from fractions import Fraction

KIT = {id(v): k for k, v in chip.NK.items()}
INAME = {id(v): k for k, v in vars(chip).items() if isinstance(v, chip.Inst)}
SOLO = {'TENOR', 'SOPR', 'ALTO'}
PR = {'e': 3, 's': 2, 'l': 1}


def _win(s, ch, a, b):
    return [e for e in s.ev[ch] if a <= e['t'] < b]


def _pcs(s, a, b):
    h = [0.0] * 12
    for ch in ('p1', 'p2', 'tri'):
        for e in _win(s, ch, a, b):
            if isinstance(e['n'], (int, float)) and e['n'] > 0:
                h[int(round(e['n'])) % 12] += e['d']
    return h


def _cos(x, y):
    nx = sum(v * v for v in x) ** .5; ny = sum(v * v for v in y) ** .5
    return sum(p * q for p, q in zip(x, y)) / (nx * ny) if nx and ny else 0.0


# ---------------- names ----------------
LET = 'CDEFGAB'; NAT = [0, 2, 4, 5, 7, 9, 11]; ACC = {0: '', 1: ' SHARP', -1: ' FLAT'}
PCN = ['C', 'C SHARP', 'D', 'E FLAT', 'E', 'F', 'F SHARP', 'G', 'A FLAT', 'A', 'B FLAT', 'B']
IVN = ['A UNISON', 'A HALF STEP', 'A WHOLE STEP', 'A MINOR THIRD', 'A MAJOR THIRD', 'A FOURTH', 'A TRITONE', 'A FIFTH', 'A MINOR SIXTH',
       'A MAJOR SIXTH', 'A MINOR SEVENTH', 'A MAJOR SEVENTH', 'AN OCTAVE', 'A MINOR NINTH', 'A NINTH', 'A MINOR TENTH', 'A TENTH', 'AN ELEVENTH',
       'AN OCTAVE AND A TRITONE', 'A TWELFTH', 'AN OCTAVE AND A MINOR SIXTH', 'AN OCTAVE AND A SIXTH', 'AN OCTAVE AND A MINOR SEVENTH',
       'AN OCTAVE AND A MAJOR SEVENTH', 'TWO OCTAVES']
NUMW = ['ZERO', 'ONE', 'TWO', 'THREE', 'FOUR', 'FIVE', 'SIX', 'SEVEN', 'EIGHT', 'NINE', 'TEN', 'ELEVEN', 'TWELVE']
QW = {'': 'MAJOR', '13': '13', '13sus': '13 SUS', '6': '6', '69': '6-9', '7': '7', '7#11': '7 SHARP 11', '7#5': '7 SHARP 5', '7#9': '7 SHARP 9',
      '7alt': '7 ALTERED', '7b13': '7 FLAT 13', '7b9': '7 FLAT 9', '7sus': '7 SUS', '9': '9', '9sus': '9 SUS', 'dim7': 'DIMINISHED 7', 'm': 'MINOR',
      'm11': 'MINOR 11', 'm6': 'MINOR 6', 'm69': 'MINOR 6-9', 'm7': 'MINOR 7', 'm7b5': 'MINOR 7 FLAT 5', 'm9': 'MINOR 9', 'mM7': 'MINOR-MAJOR 7',
      'maj7': 'MAJOR 7', 'maj7#11': 'MAJOR 7 SHARP 11', 'maj7#5': 'MAJOR 7 SHARP 5', 'maj9': 'MAJOR 9', 'sus': 'SUS', 'susb9': 'SUS FLAT 9'}
ODD = {2.5: 'FIVE', 3.5: 'SEVEN', 5: 'FIVE', 7: 'SEVEN'}
SUBDIV = {.25: 'SIXTEENTHS', .5: 'EIGHTHS', .333: 'TRIPLETS'}
num = lambda n: NUMW[n] if 0 <= n < len(NUMW) else str(n)
_whole = lambda e: abs(e['sh'] - round(e['sh'])) < .01                    # outside a quarter-tone stretch, so the note has a name
_art = lambda w: ('AN ' if w[0] in 'AEF' else 'A ') + w
_minor = lambda q: (q.startswith('m') and not q.startswith('maj')) or q.startswith('dim')


def span_name(n):
    n = abs(int(round(n)))
    return IVN[n] if n < len(IVN) else 'MORE THAN TWO OCTAVES'


def _root(pc, minor):
    """Letter and name of a chord root, spelled the way the chord is usually written."""
    odd = {1: ('C', 1) if minor else ('D', -1), 3: ('E', -1), 6: ('F', 1), 8: ('G', 1) if minor else ('A', -1), 10: ('B', -1)}
    L, a = odd[pc] if pc in odd else (LET[NAT.index(pc)], 0)
    return LET.index(L), L + ACC[a]


def _spell(pc, root_pc, minor, steps):
    """A note named by its place in the chord: the third of E 7 is G sharp, not A flat."""
    L = (_root(root_pc, minor)[0] + steps) % 7; a = ((pc - NAT[L] + 6) % 12) - 6
    nm = LET[L] + ACC[a] if abs(a) <= 1 else PCN[pc]
    return PCN[pc] if nm in ('E SHARP', 'B SHARP', 'C FLAT', 'F FLAT') else nm


def _degree(e):
    """The note's place in the chord under it, from the interval it actually makes with the chord's root: (words, letter steps)."""
    tag, spec, fl, root, q = e['lk']; T = set(x % 12 for x in chip.Q[q][0]); S = set(x % 12 for x in chip.Q[q][1])
    iv = (int(round(e['n'] - e['sh'])) - root) % 12
    return {0: ('THE ROOT', 0), 1: ('THE FLAT NINE', 1), 2: ('THE NINTH', 1),
            3: ('THE THIRD', 2) if 3 in T else ('THE SHARP NINE', 1) if 3 in S else ('THE FLAT THIRD', 2),
            4: ('THE THIRD', 2), 5: ('THE FOURTH', 3) if 'sus' in q else ('THE ELEVENTH', 3),
            6: ('THE FLAT FIVE', 4) if 6 in T else ('THE SHARP ELEVEN', 3) if 6 in S else ('THE FLAT FIFTH', 4),
            7: ('THE FIFTH', 4), 8: ('THE SHARP FIVE', 4) if 8 in T else ('THE FLAT THIRTEEN', 5), 9: ('THE SIXTH', 5) if 9 in T else ('THE THIRTEENTH', 5),
            10: ('THE SEVENTH', 6) if 10 in T else ('THE FLAT SEVENTH', 6), 11: ('THE MAJOR SEVENTH', 6) if 10 in T or _minor(q) else ('THE SEVENTH', 6)}[iv]


def _chord(e):
    tag, spec, fl, root, q = e['lk']
    return (_root((root + int(round(e['sh']))) % 12, _minor(q))[1] + ' ' + QW.get(q, q.upper())).strip()


def _name(e):
    """The note's name. A solo note is spelled from its chord; any other note gets the everyday spelling."""
    pc = int(round(e['n'])) % 12
    if e.get('lk'):
        tag, spec, fl, root, q = e['lk']
        return _spell(pc, (root + int(round(e['sh']))) % 12, _minor(q), _degree(e)[1])
    return PCN[pc]


def _ctype(q):
    if q in ('', '6', '69', 'maj7', 'maj9', 'maj7#11', 'maj7#5'): return 'M'
    if q == 'm7b5': return 'h'
    if q == 'dim7': return 'o'
    return 'm' if _minor(q) else 'D'


SCALE = (0, 2, 4, 5, 7, 9, 11)


def _fit(c, K):
    """How well one chord sits in the key signature whose major tonic is K: 1 inside it, less outside."""
    r = (c.root - K) % 12; ty = _ctype(c.q); sc = set(SCALE)
    if ty == 'D':
        if r in (7, 4): return 1.0                              # the dominant of the major, or of its relative minor
        if r in (1, 10): return .6                              # the tritone substitute for either of those
        return .2 if r in (2, 9, 11, 0) else -.7                # a dominant borrowed to lean on another chord of the key
    tones = (0, 4, 7) + ((11,) if 'maj' in c.q else ()) if ty == 'M' else (0, 3, 7) + ((10,) if c.q in ('m7', 'm9', 'm11') else ()) if ty == 'm' else chip.Q[c.q][0]
    f = sum(1 for x in tones if (r + x) % 12 in sc) / float(len(tones))
    return 1.0 if f == 1 else .2 if f >= .75 else -.7


def _key(P, a, b):
    """The key signature the chart sits in between beats a and b, as (major tonic, how sure), or None when the chords
    there do not settle on one."""
    cs = [(c, min(c.t + c.d, b) - max(c.t, a)) for c in P.c if c.t < b - .01 and c.t + c.d > a + .01]
    tot = sum(d for c, d in cs)
    if tot < 8 or len(set((c.root, c.q) for c, d in cs)) < 2: return None
    sc = []
    for K in range(12):
        home = sum(d for c, d in cs if ((c.root - K) % 12, _ctype(c.q)) in ((0, 'M'), (9, 'm'))) / tot
        sc.append((sum(d * _fit(c, K) for c, d in cs) / tot + .5 * home, home, K))
    sc.sort(reverse=True); v, home, K = sc[0]
    if v < .85 or home < .12 or v - sc[1][0] < .25: return None
    return (K, v)


def _keyside(P, T, fwd):
    """The key on one side of beat T, looked at over 12 and over 16 beats: it has to be clear in one and not contradicted by the other."""
    got = [k for k in (_key(P, T, T + W) if fwd else _key(P, T - W, T) for W in (12, 16)) if k]
    return max(got, key=lambda k: k[1]) if got and len(set(k[0] for k in got)) == 1 else None


SIG = {0: 'NO SHARPS OR FLATS', 7: 'ONE SHARP', 2: 'TWO SHARPS', 9: 'THREE SHARPS', 4: 'FOUR SHARPS', 11: 'FIVE SHARPS', 6: 'SIX SHARPS', 1: 'FIVE FLATS',
       8: 'FOUR FLATS', 3: 'THREE FLATS', 10: 'TWO FLATS', 5: 'ONE FLAT'}


def _tonic(P, K, a, b, same=None):
    """Major or relative minor? Each side is weighed by its own home chord, its own dominant, and for the minor its
    half-diminished two chord. When that is close, the keynote the band was already on (same) decides; failing that,
    the answer is None and the line names only the key signature."""
    dur = lambda r, ty: sum(min(c.t + c.d, b) - max(c.t, a) for c in P.c if c.t < b and c.t + c.d > a and (c.root - K) % 12 == r and _ctype(c.q) == ty)
    mj = dur(0, 'M') + 2 * dur(7, 'D'); mn = dur(9, 'm') + 2 * dur(4, 'D') + 2 * dur(11, 'h')
    if mj >= 1.5 * mn and dur(0, 'M') > 0: return (K, 'MAJOR')
    if mn >= 1.5 * mj and dur(9, 'm') > 0: return ((K + 9) % 12, 'MINOR')
    if same is not None and same % 12 == K % 12 and dur(0, 'M') > 0: return (K, 'MAJOR')
    if same is not None and same % 12 == (K + 9) % 12 and dur(9, 'm') > 0: return ((K + 9) % 12, 'MINOR')
    return None


def key_name(k, mode):
    return _root(k % 12, mode == 'MINOR')[1] + ' ' + mode


def harmony(s):
    """What the chord chart does that a listener hears as an event. Returns [(beat, kind, text)]. The chart is what the
    bass, the piano and the solos are all built on, so a statement about it is a statement about what they play.
      key    the key signature changes and stays changed
      plane  one chord shape moved in parallel
      thirds three keys in a row a major third apart, each set up by its own dominant
      sub    a dominant resolving down a half step: a tritone substitution"""
    P = getattr(s, 'P', None)
    if getattr(s, '_harm', None) is not None: return s._harm
    if P is None: return []
    out = []; cs = P.c
    def sh(t):
        z = next((e['sh'] for ch in ('tri', 'p2', 'p1') for e in sorted(s.ev[ch], key=lambda e: e['t']) if e['t'] >= t - .01), 0.0)
        return int(round(z)) if abs(z - round(z)) < .01 else None
    played = lambda c: any(e['t'] < c.t + c.d and e['t'] + e['d'] > c.t for ch in ('tri', 'p2') for e in s.ev[ch])
    rn = lambda c, z: _root((c.root + z) % 12, _minor(c.q))[1]
    cn = lambda c, z: (rn(c, z) + ' ' + QW.get(c.q, c.q.upper())).strip()
    kn = lambda c, z: rn(c, z) + (' MINOR' if _ctype(c.q) == 'm' else '')
    # key changes
    cand = []
    for i in range(1, len(cs)):
        T = cs[i].t; kb, kf = _keyside(P, T, False), _keyside(P, T, True)
        later = _key(P, T + 6, T + 18)                    # the new key has to last
        if kb and kf and kb[0] != kf[0] and _fit(cs[i], kf[0]) > 0 and (later is None or later[0] == kf[0]): cand.append((kb[1] + kf[1], T, kb[0], kf[0]))
    keep = []
    for c in sorted(cand, reverse=True):
        if all(abs(c[1] - o[1]) >= 12 for o in keep): keep.append(c)
    for _, T, Kb, Kf in sorted(keep, key=lambda c: c[1]):
        # the new key starts at the first chord in the run up to T that belongs to it and not to the old one
        z = sh(T)
        if z is None: continue
        ob = _tonic(P, Kb, T - 24, T); of = _tonic(P, Kf, T, T + 24, ob[0] if ob else None)
        if of is None: out.append((T, 'key', dict(how='', frm='', to='', sig=SIG[(Kf + z) % 12], n=1, home=False))); continue
        if ob is None: out.append((T, 'key', dict(how='', frm='', to=key_name(of[0] + z, of[1]), n=1, home=False))); continue
        k = (of[0] - ob[0]) % 12
        how = '' if k == 0 else 'A TRITONE AWAY' if k == 6 else ('UP ' + span_name(k)) if k < 6 else ('DOWN ' + span_name(12 - k))
        out.append((T, 'key', dict(how=how, frm=key_name(ob[0] + z, ob[1]), to=key_name(of[0] + z, of[1]), n=1, home=False)))
    # one chord shape moved in parallel
    i = 0
    while i + 2 < len(cs):
        st = (cs[i + 1].root - cs[i].root) % 12; j = i + 1
        while j + 1 < len(cs) and cs[j + 1].q == cs[i].q and (cs[j + 1].root - cs[j].root) % 12 == st: j += 1
        if cs[i + 1].q == cs[i].q and j - i >= 2 and st not in (0, 5, 7) and all(c.d >= 2 and played(c) for c in cs[i:j + 1]):
            z = sh(cs[i].t)
            if z is not None:
                up = st <= 6; step = span_name(st if up else 12 - st).split(' ', 1)[1] + 'S'
                line = 'THE SAME %s CHORD %s IN %s. %s.' % (QW.get(cs[i].q, cs[i].q.upper()), 'CLIMBS' if up else 'DROPS', step, ', '.join(rn(c, z) for c in cs[i:j + 1][:5]))
                out.append((cs[i + 2].t, 'plane', line))
            i = j
        else: i += 1
    # tonics a major third apart, each reached through its own dominant
    ton = [(cs[i].t, cs[i]) for i in range(1, len(cs)) if _ctype(cs[i].q) in ('M', 'm') and _ctype(cs[i - 1].q) == 'D' and (cs[i - 1].root - cs[i].root) % 12 == 7 and played(cs[i])]
    i = 0
    while i + 2 < len(ton):
        a, b, c = ton[i][1], ton[i + 1][1], ton[i + 2][1]; d1, d2 = (b.root - a.root) % 12, (c.root - b.root) % 12
        z = sh(ton[i][0])
        if d1 == d2 and d1 in (4, 8) and ton[i + 2][0] - ton[i][0] <= 32 and z is not None and len(set(_ctype(x.q) for x in (a, b, c))) == 1:
            bar = _meter(s, ton[i][0]) or 4; quick = _ctype(a.q) == 'M' and all(ton[i + k + 1][0] - ton[i + k][0] <= 2 * bar + .01 for k in (0, 1))
            out.append((ton[i + 2][0], 'thirds', 'THE KEY %s BY MAJOR THIRDS, %s TO %s TO %s.%s' % ('CLIMBS' if d1 == 4 else 'DROPS', kn(a, z), kn(b, z), kn(c, z), ' COLTRANE CHANGES.' if quick else '')))
            i += 3
        else: i += 1
    # the bass stepping down by half steps under a new chord each time
    i = 0
    while i + 4 < len(cs):
        j = i
        low = lambda c: any(abs(e['t'] - c.t) < .01 and int(round(e['n'] - e['sh'])) % 12 == c.bass % 12 for e in s.ev['tri'])
        while j + 1 < len(cs) and (cs[j].bass - cs[j + 1].bass) % 12 == 1 and low(cs[j]) and low(cs[j + 1]): j += 1
        if j - i >= 4:
            z = sh(cs[i].t)
            line = 'AMOS WALKS THE BASS DOWN BY HALF STEPS, A NEW CHORD ON EVERY STEP.'
            if z is not None: line = _short('AMOS WALKS THE BASS DOWN BY HALF STEPS UNDER NEW CHORDS. %s.' % ', '.join(PCN[(c.bass + z) % 12] for c in cs[i:i + 5]), line)
            for k in range(i + 3, j + 1, 4): out.append((cs[k].t, 'chrom', line))
            i = j
        else: i += 1
    # tritone substitutions that resolve
    for i in range(len(cs) - 1):
        a, b = cs[i], cs[i + 1]; z = sh(a.t)
        if _ctype(a.q) == 'D' and 'sus' not in a.q and (a.root - b.root) % 12 == 1 and _ctype(b.q) in ('M', 'm') and a.d >= 1 and b.d >= 2 and played(a) and played(b) and z is not None:
            who = [w for w, ch in (('DOC', 'p2'), ('AMOS', 'tri')) if any(e['t'] < a.t + a.d and e['t'] + e['d'] > a.t for e in s.ev[ch])]
            line = '%s PLAY%s A TRITONE SUB. %s DOWN A HALF STEP TO %s.' % (' AND '.join(who), 'S' if len(who) == 1 else '', cn(a, z), cn(b, z))
            if len(line) > 84: line = '%s PLAY%s A TRITONE SUB, DOWN A HALF STEP INTO %s.' % (' AND '.join(who), 'S' if len(who) == 1 else '', cn(b, z))
            out.append((b.t, 'sub', line))
    ks = [o for o in sorted(out, key=lambda o: o[0]) if o[1] == 'key']       # several in a row, all by the same step
    for a, b in zip(ks, ks[1:]):
        if b[0] - a[0] <= 16 and b[2]['how'] and b[2]['how'] == a[2]['how'] and b[2]['frm'] == a[2]['to'] and not a[2]['home']:
            b[2]['n'] = a[2]['n'] + 1; first = next(o for o in ks if o[2]['n'] == 1 and o[0] <= a[0] and all(p[2]['n'] > 1 for p in ks if o[0] < p[0] <= a[0]))
            b[2]['home'] = b[2]['to'] == first[2]['frm']
    th = [T for T, k, x in out if k == 'thirds']               # inside a cycle of thirds the cycle is the event, not each key
    out = [o for o in out if not (o[1] == 'key' and any(-8 <= T - o[0] <= 16 for T in th))]
    s._harm = sorted(out, key=lambda o: o[0])
    return s._harm


def _meter(s, b):
    """Beats in the bar at beat b, read off the drum part being played there."""
    best = None
    for ch in ('noi', 'dmc'):
        for e in s.ev[ch]:
            if 'bar' in e and (best is None or abs(e['t'] - b) < abs(best['t'] - b)): best = e
    return best['bar'] if best is not None and abs(best['t'] - b) <= 16 else None


def _wrap(text, n=28):
    out = []; line = ''
    for w in text.split(' '):
        if len((line + ' ' + w).strip()) > n: out.append(line); line = w
        else: line = (line + ' ' + w).strip()
    return out + ([line] if line else [])


def _short(*opts):
    """The first wording that fits the game's three-line text box."""
    return next((o for o in opts if len(_wrap(o)) <= 3), opts[-1])


def fills(s):
    """Gus's fills: runs of snare and tom hits no more than an eighth note apart, at most a bar and a half long (longer
    is a solo). Each is dict(a=first hit, b=the beat it lands on, seq=drums in order, gaps=spacing)."""
    if getattr(s, '_fills', None) is not None: return s._fills
    h = {}
    for e in s.ev['noi']:
        if KIT.get(id(e['inst'])) in ('s', 'S'): h.setdefault(round(e['t'], 3), 'SNARE')
    for e in s.ev['dmc']:
        if e['n'] in ('t', 'u'): h[round(e['t'], 3)] = {'t': 'HIGH TOM', 'u': 'FLOOR TOM'}[e['n']]
        elif e['n'] == 'n': h.setdefault(round(e['t'], 3), 'SNARE')
    ts = sorted(h); out = []; i = 0
    while i < len(ts):
        j = i
        while j + 1 < len(ts) and ts[j + 1] - ts[j] <= .51: j += 1
        n = j - i + 1; bar = _meter(s, ts[i]) or 4; seq = [h[t] for t in ts[i:j + 1]]
        if (n >= 4 or (n >= 3 and any('TOM' in x for x in seq))) and ts[j] - ts[i] <= 1.5 * bar:
            gaps = [round(ts[k + 1] - ts[k], 3) for k in range(i, j)]
            out.append(dict(a=ts[i], b=round(ts[j] + gaps[-1], 3), seq=seq, gaps=gaps))
        i = j + 1
    # a fill can also walk in on the beat and finish on the toms: two or more tom hits, with the snare hits leading up to them
    toms = [t for t in ts if 'TOM' in h[t] and not any(f['a'] - .01 <= t <= f['b'] for f in out)]
    k = 0
    while k < len(toms):
        m = k
        while m + 1 < len(toms) and toms[m + 1] - toms[m] <= .51: m += 1
        if m > k:
            bar = _meter(s, toms[k]) or 4; grp = [t for t in ts if toms[k] <= t <= toms[m]]
            while True:
                prev = [t for t in ts if t < grp[0] and grp[0] - t <= 1.01 and toms[m] - t <= bar]
                if not prev: break
                grp.insert(0, prev[-1])
            gaps = [round(y - x, 3) for x, y in zip(grp, grp[1:])]
            out.append(dict(a=grp[0], b=round(grp[-1] + gaps[-1], 3), seq=[h[t] for t in grp], gaps=gaps))
        k = m + 1
    out.sort(key=lambda f: f['a']); s._fills = out
    return out


def fill_text(f, tail=''):
    """One fill in words, after 'GUS ': how many notes, what rhythm, which drums."""
    seq, gaps = f['seq'], f['gaps']; n = len(seq); order = [x for k, x in enumerate(seq) if x not in seq[:k]]
    rh = ('IN ' + SUBDIV[gaps[0]]) if len(set(gaps)) == 1 and gaps[0] in SUBDIV else \
         'EIGHTHS THEN SIXTEENTHS' if set(gaps) == {.5, .25} and gaps == sorted(gaps, reverse=True) else ''
    where = 'ALL ON THE SNARE' if order == ['SNARE'] else \
            'FROM THE SNARE DOWN TO THE FLOOR TOM' if order[0] == 'SNARE' and seq[-1] == 'FLOOR TOM' and 'HIGH TOM' in order else \
            'FROM THE HIGH TOM DOWN TO THE FLOOR TOM' if order == ['HIGH TOM', 'FLOOR TOM'] else \
            'FROM THE SNARE TO THE HIGH TOM' if order == ['SNARE', 'HIGH TOM'] else \
            'FROM THE SNARE TO THE FLOOR TOM' if order == ['SNARE', 'FLOOR TOM'] else 'ON ' + ', '.join(order)
    mid = (' ' + rh) if rh.startswith('IN') else (', ' + rh) if rh else ''
    full = 'GUS PLAYS %s %s-NOTE FILL%s, %s' % ('AN' if num(n)[0] in 'AEIO' else 'A', num(n), mid, where)
    if not rh: return _short('GUS FILLS %s%s.' % (where, tail), 'GUS FILLS %s.' % where)
    return _short(full + tail + '.', full + '.', 'GUS FILLS%s, %s.' % (mid, where), 'GUS FILLS %s.' % where)


def _harm_line(s, a, c):
    """Doc's harmony voice against Rudy's line between beats a and c, or None when it is not note for note."""
    top = {round(e['t'], 3): e for e in _win(s, 'p1', a, c)}
    hn = [e for e in _win(s, 'p2', a, c) if INAME.get(id(e['inst'])) == 'HARM']
    pairs = [(top[round(e['t'], 3)]['n'] - e['n']) for e in hn if round(e['t'], 3) in top]
    if len(pairs) < 4 or len(pairs) < .9 * len(hn): return None
    if not (all(p > 0 for p in pairs) or all(p < 0 for p in pairs)): return None          # he has to stay on one side of the tune
    ivs = set(int(round(abs(p))) for p in pairs); where = 'UNDER' if sum(pairs) > 0 else 'ABOVE'
    NAMES = (('SECONDS', (1, 2)), ('THIRDS', (3, 4)), ('FOURTHS', (5,)), ('TRITONES', (6,)), ('FIFTHS', (7,)), ('SIXTHS', (8, 9)), ('SEVENTHS', (10, 11)), ('OCTAVES', (12,)),
             ('NINTHS', (13, 14)), ('TENTHS', (15, 16)), ('ELEVENTHS', (17,)), ('TWELFTHS', (19,)), ('THIRTEENTHS', (20, 21)), ('TWO OCTAVES', (24,)))
    if not ivs <= set(x for w, ks in NAMES for x in ks): return None
    kinds = [w for w, ks in NAMES if ivs & set(ks)]
    if len(kinds) > 3: return None                                                          # too mixed to call it anything
    lst = kinds[0] if len(kinds) == 1 else ', '.join(kinds[:-1]) + ' AND ' + kinds[-1]
    one = max(ivs, key=[int(round(abs(p))) for p in pairs].count)
    if ivs == {12}: return 'DOC DOUBLES RUDY NOTE FOR NOTE, AN OCTAVE %s.' % ('BELOW' if where == 'UNDER' else 'ABOVE')
    if sum(1 for p in pairs if int(round(abs(p))) == one) >= .9 * len(pairs) and 0 < one < 12:
        return 'DOC DOUBLES RUDY NOTE FOR NOTE %s %s. PARALLEL %s.' % (span_name(one), 'BELOW' if where == 'UNDER' else 'ABOVE', lst)
    return 'DOC HARMONIZES RUDY NOTE FOR NOTE, %s %s THE TUNE.' % (lst, where)


def _echo_line(s, a, c):
    src = {(round(e['t'], 3), int(round(e['n'])) % 12) for e in s.ev['p1']}; ec = [e for e in _win(s, 'p2', a, c) if INAME.get(id(e['inst'])) == 'ECHO']
    for dl, w in ((.25, 'A SIXTEENTH'), (.5, 'AN EIGHTH NOTE'), (.75, 'A DOTTED EIGHTH'), (1, 'ONE BEAT'), (1.5, 'A DOTTED QUARTER'), (2, 'TWO BEATS'), (3, 'THREE BEATS')):
        if len(ec) >= 3 and sum(1 for e in ec if (round(e['t'] - dl, 3), int(round(e['n'])) % 12) in src) >= .9 * len(ec):
            return 'DOC ECHOES EVERY NOTE RUDY PLAYS, %s BEHIND HIM.' % w
    return None


def _arp_line(s, a, c):
    ev = sorted((e for e in _win(s, 'p2', a, c) if INAME.get(id(e['inst'])) == 'ARP'), key=lambda e: e['t'])
    gp = set(round(y['t'] - x['t'], 3) for x, y in zip(ev, ev[1:]))
    val = {.25: 'SIXTEENTHS', .5: 'EIGHTHS', .333: 'TRIPLETS', 1.0: 'QUARTER NOTES'}.get(list(gp)[0]) if len(gp) == 1 else None
    return 'DOC STARTS ROLLING BROKEN CHORDS IN STEADY %s.' % val if val and len(ev) >= 6 and len(set(e['n'] for e in ev[:6])) >= 3 else None


def describe(s, b, strict=False, at=None):
    """What happens at beat b, as one true sentence, or None: the first thing truths() finds. When the event starts a
    little after b (somebody comes in on a pickup), its own beat is appended to `at`."""
    got = next(truths(s, b, strict), None)
    if got is None: return None
    if at is not None and abs(got[0] - b) > .01: at.append(got[0])
    return got[1]


def truths(s, b, strict=False):
    """Everything that can be said truthfully about beat b, best first, as (beat, sentence). strict (used when scanning a
    whole tune) asks for longer silences before an entrance counts, wants each event pinned to the beat where it begins,
    and ignores the weaker signs."""
    W = 8.0; eps = .01; Q = 8.0 if strict else 4.0
    def first(chs, span):
        return min(e['t'] for ch in chs for e in _win(s, ch, b - eps, b + span))
    pitched = lambda a, c: [e for ch in ('p1', 'p2', 'tri') for e in _win(s, ch, a, c)]
    med = lambda ev: sorted(e['sh'] for e in ev)[len(ev) // 2] if ev else None
    shb, sha = med(pitched(b - W, b - eps)), med(pitched(b - eps, b + W))
    drums = lambda a, c: len(_win(s, 'noi', a, c)) + len(_win(s, 'dmc', a, c))
    def hits(a, c):
        return (sum(1 for e in _win(s, 'dmc', a, c) if e['n'] in ('n', 't', 'u'))
                + sum(1 for e in _win(s, 'noi', a, c) if KIT.get(id(e['inst'])) in ('s', 'S')))
    fill = next((f for f in fills(s) if abs(f['b'] - b) < .26), None)
    if fill is None and not strict: fill = next((f for f in fills(s) if f['a'] < b < f['b'] + .01), None)
    crash = any(KIT.get(id(e['inst'])) == 'c' for e in _win(s, 'noi', b - .26, b + .3))
    p1b, p1a = _win(s, 'p1', b - W, b - eps), _win(s, 'p1', b - eps, b + W)
    name = lambda ev: max(set(INAME.get(id(e['inst']), '?') for e in ev), key=[INAME.get(id(e['inst']), '?') for e in ev].count) if ev else None
    nb, na = name(p1b), name(p1a)
    near = lambda ch, a, c: sum(e['d'] for e in _win(s, ch, a, c))
    # is anything sounding on the channel in [a, c)? A note held over from before counts: a rest has to be a real rest
    snd = lambda ch, a, c: any(e['t'] < c and e['t'] + e['d'] > a + .05 for e in s.ev[ch] if not isinstance(e['n'], (int, float)) or e['n'] > 0)
    mean = lambda ev: sum(e['n'] * e['d'] for e in ev) / sum(e['d'] for e in ev) if ev else None
    bar = _meter(s, b); inm = (' IN ' + ODD[bar]) if bar in ODD else ''
    def edge(ch, pred, back=8.0):
        """Something begins on this channel right here: a note that fits within half a beat, and none like it in the beats before."""
        return any(pred(e) for e in _win(s, ch, b - eps, b + .5)) and not any(pred(e) for e in _win(s, ch, b - back, b - eps))
    exact = lambda ch, pred, back=8.0: (not strict) or edge(ch, pred, back)
    inst = lambda nm: (lambda e: INAME.get(id(e['inst'])) in nm)
    if shb is not None and sha is not None and abs(sha - shb) >= .2 and abs(abs(sha - shb) - .5) < .01 and \
            (not strict or any(edge(ch, lambda e: abs(e['sh'] - sha) < .01, 2.0) for ch in ('p1', 'p2', 'tri'))):
        d = 'UP' if sha > shb else 'DOWN'
        if abs(sha - round(sha)) > .2: yield (b, 'THE WHOLE BAND MOVES %s A QUARTER TONE, TO PITCHES BETWEEN THE KEYS OF A PIANO.' % d)
        else: yield (b, 'THE WHOLE BAND MOVES %s ANOTHER QUARTER TONE, BACK ONTO THE PIANO KEYS.' % d)
    for T, kind, x in harmony(s):
        if abs(T - b) < .01 and kind == 'key':
            pre = 'GUS FILLS AND THE BAND CHANGES KEY' if fill else 'THE WHOLE BAND CHANGES KEY'
            again = x['how'].replace('UP A ', 'UP ANOTHER ').replace('DOWN A ', 'DOWN ANOTHER ').replace('UP AN ', 'UP ANOTHER ').replace('DOWN AN ', 'DOWN ANOTHER ')
            if x.get('sig'): yield (b, '%s. %s IN THE KEY SIGNATURE NOW.' % (pre, x['sig']))
            elif not x['frm']: yield (b, '%s AND SETTLES IN %s.' % (pre, x['to']))
            elif not x['how']: yield (b, '%s, FROM %s TO %s.' % (pre, x['frm'], x['to']))
            elif x['n'] == 1 or fill: yield (b, _short('%s, %s FROM %s TO %s.' % (pre, x['how'], x['frm'], x['to']), '%s, %s TO %s.' % (pre, x['how'], x['to'])))
            elif x['home']: yield (b, 'ONE MORE KEY CHANGE, %s, AND THE BAND IS BACK HOME IN %s.' % (again, x['to']))
            elif x['n'] == 2: yield (b, 'THE BAND CHANGES KEY AGAIN, %s TO %s.' % (again, x['to']))
            else: yield (b, 'KEY CHANGE NUMBER %s IN A ROW, %s TO %s.' % (num(x['n']), again, x['to']))
        if abs(T - b) < .01 and kind in ('plane', 'thirds', 'chrom'): yield (b, x)
    rudy_in = False
    # the band stops and one player is left alone
    rhy = lambda a, c: snd('p2', a, c) or snd('tri', a, c) or drums(a, c) > 0
    if bar and snd('p1', b - 2, b - eps) and snd('tri', b - 2, b - eps) and drums(b - 2, b - eps) and not rhy(b + .26, b + bar) \
            and len(_win(s, 'p1', b - eps, b + bar)) >= 3:
        yield (b, 'THE BAND STOPS. RUDY PLAYS THE BREAK ALONE.')
    if bar and (snd('p1', b - 2, b - eps) or snd('p2', b - 2, b - eps)) and not any(snd(ch, b + .26, b + 2 * bar) for ch in ('p1', 'p2', 'tri')) \
            and hits(b - eps, b + 2 * bar) >= 2 * bar:
        yield (b, 'THE BAND DROPS OUT AND GUS SOLOS ALONE.')
    if drums(b - Q, b - eps) >= Q and not snd('p1', b - Q, b - eps) and not snd('p2', b - Q, b - eps) and near('p1', b - eps, b + 3):
        t1 = first(('p1',), 3); first_time = not near('p1', -99, b - Q); rudy_in = True
        a = b                                               # how long was Gus alone?
        while a > 0 and not any(snd(ch, a - .5, a - eps) for ch in ('p1', 'p2', 'tri')): a -= .5
        nbars = (b - a) / bar if bar else 0
        if snd('tri', b - Q, b - eps):
            yield (t1, ('AMOS AND GUS SET UP THE GROOVE%s. NOW RUDY COMES IN.' if first_time else 'AMOS AND GUS HELD THE GROOVE%s. NOW RUDY IS BACK IN.') % inm)
        elif first_time: yield (t1, 'GUS SETS IT UP ALONE%s, AND NOW RUDY COMES IN.' % inm)
        elif abs(nbars - round(nbars)) < .01 and round(nbars) in (2, 4, 8):
            n = int(round(nbars)); solo = name(_win(s, 'p1', a - 8, a)) in SOLO and name(_win(s, 'p1', b - eps, b + 4)) in SOLO
            if solo: yield (t1, 'GUS TAKES %s BARS ALONE AND RUDY ANSWERS. THEY ARE TRADING %s.' % (num(n), {2: 'TWOS', 4: 'FOURS', 8: 'EIGHTS'}[n]))
            else: yield (t1, 'GUS HAD %s BARS TO HIMSELF. NOW RUDY IS BACK IN.' % num(n))
        else: yield (t1, 'GUS HAD THAT STRETCH TO HIMSELF. NOW RUDY IS BACK IN.')
    if na in SOLO and nb not in SOLO and p1b and exact('p1', inst(SOLO)):
        if any(INAME.get(id(e['inst'])) in SOLO for e in s.ev['p1'] if e['t'] < b - W): yield (b, 'RUDY LEAVES THE TUNE AGAIN AND STARTS ANOTHER SOLO.')
        else: yield (b, 'RUDY LEAVES THE TUNE BEHIND AND STARTS HIS SOLO.')
    if drums(b - Q, b - eps) == 0 and drums(b - eps, b + 4) >= 3:
        t0 = first(('noi', 'dmc'), 4)
        if drums(t0, t0 + 4) >= 3:          # he has to keep playing once he starts
            got = set(KIT.get(id(e['inst'])) for e in _win(s, 'noi', t0 - eps, t0 + 8)) | set(e['n'] for e in _win(s, 'dmc', t0 - eps, t0 + 8))
            parts = [w for w, ks in (('SLEIGH BELLS', 'j'), ('RIDE CYMBAL', 'r'), ('HI-HAT', 'hxo'), ('KICK', 'k'), ('SNARE', 'sSn'), ('TOMS', 'tu')) if got & set(ks)]
            lst = parts[0] if len(parts) == 1 else ', '.join(parts[:-1]) + ' AND ' + parts[-1]
            if drums(t0, t0 + 8) >= 8: yield (t0, 'GUS COMES IN%s ON %s.' % (inm, lst))
            else: yield (t0, 'GUS COMES IN SOFTLY ON %s, A TAP HERE AND THERE.' % lst)
    if drums(b - 4, b - eps) >= 4 and drums(b - eps, b + Q) == 0 and (not strict or drums(b - .5, b - eps)):
        left = [w for w, ch in (('RUDY', 'p1'), ('DOC', 'p2'), ('AMOS', 'tri')) if near(ch, b + .5, b + Q) >= 1]
        if left: yield (b, 'GUS LAYS OUT. IT IS JUST %s NOW.' % (left[0] if len(left) == 1 else ', '.join(left[:-1]) + ' AND ' + left[-1]))
        elif not strict: yield (b, 'GUS LAYS OUT.')
    if fill:
        yield (fill['b'], fill_text(fill, ', THEN CRASHES' if (crash or any(KIT.get(id(e['inst'])) == 'c' for e in _win(s, 'noi', fill['b'] - .26, fill['b'] + .3))) else ''))
    if not rudy_in and not snd('p1', b - Q, b - eps) and near('p1', b - eps, b + 3):
        t1 = first(('p1',), 3)
        if na in SOLO: yield (t1, 'RUDY COMES BACK IN, SOLOING.' if near('p1', -99, b - eps) else 'RUDY COMES IN SOLOING.')
        else: yield (t1, 'RUDY COMES BACK IN WITH THE TUNE.' if near('p1', -99, b - eps) else 'RUDY COMES IN WITH THE TUNE.')
    if not snd('tri', b - Q, b - eps) and near('tri', b - eps, b + 4):
        t0 = first(('tri',), 4); ev = sorted(_win(s, 'tri', t0 - eps, t0 + 8), key=lambda e: e['t'])
        if len(set(int(round(e['n'])) % 12 for e in ev)) == 1 and sum(e['d'] for e in ev) >= 4 and _whole(ev[0]):
            yield (t0, 'AMOS COMES IN ON ONE LONG LOW %s.' % PCN[int(round(ev[0]['n'])) % 12] if len(ev) == 1 else 'AMOS COMES IN AND STAYS ON ONE NOTE, %s. A PEDAL.' % PCN[int(round(ev[0]['n'])) % 12])
        elif len(ev) >= 7 and all(abs(y['t'] - x['t'] - 1) < .01 for x, y in zip(ev, ev[1:])):
            yield (t0, 'AMOS COMES IN WALKING, A NEW NOTE ON EVERY BEAT.')
        else: yield (t0, 'AMOS COMES IN UNDERNEATH.')
    p2b, p2a = name(_win(s, 'p2', b - W, b - eps)), name(_win(s, 'p2', b - eps, b + W))
    if p2a == 'HARM' and p2b != 'HARM' and exact('p2', inst(('HARM',))):
        line = _harm_line(s, b - eps, b + 12)
        if line: yield (min(e['t'] for e in _win(s, 'p2', b - eps, b + 12) if INAME.get(id(e['inst'])) == 'HARM'), line)
    if p2a == 'ECHO' and p2b != 'ECHO' and exact('p2', inst(('ECHO',))):
        line = _echo_line(s, b - eps, b + 12)
        if line: yield (min(e['t'] for e in _win(s, 'p2', b - eps, b + 12) if INAME.get(id(e['inst'])) == 'ECHO'), line)
    if p2a == 'ARP' and p2b != 'ARP' and exact('p2', inst(('ARP',))):
        line = _arp_line(s, b - eps, b + 8)
        if line: yield (min(e['t'] for e in _win(s, 'p2', b - eps, b + 8) if INAME.get(id(e['inst'])) == 'ARP'), line)
    mb, ma = mean(p1b), mean(p1a); jump = 10 if strict else 7
    if mb and ma and abs(ma - mb) >= jump and not (strict and (near('p1', b - W, b - eps) < 4 or near('p1', b - eps, b + W) < 4)):
        prev = max((e for e in s.ev['p1'] if e['t'] < b - eps), key=lambda e: e['t']); nxt = min(p1a, key=lambda e: e['t'])
        leap = nxt['n'] - prev['n']
        if abs(leap) >= 7 and leap * (ma - mb) > 0 and nxt['t'] - (prev['t'] + prev['d']) < 2 and (not strict or nxt['t'] < b + .5) and INAME.get(id(nxt['inst'])) != 'FIN':
            to = (' TO ' + (('A HIGH ' + _name(nxt)) if nxt['n'] >= 81 and leap > 0 else ('A LOW ' + _name(nxt)) if nxt['n'] <= 64 and leap < 0 else _art(_name(nxt)))) if _whole(nxt) else ''
            yield (b, 'RUDY LEAPS %s %s%s AND STAYS %s THERE.' % ('UP' if leap > 0 else 'DOWN', span_name(leap), to, 'UP' if leap > 0 else 'DOWN'))
    if not strict:
        if crash and not fill: yield (b, 'GUS HITS THE CRASH CYMBAL.')
        d0, d1 = s.sec(b) - s.sec(b - 2), s.sec(b + 2) - s.sec(b)
        if d0 > 0 and d1 / d0 > 1.12: yield (b, 'THE WHOLE BAND SLOWS DOWN TOGETHER. A RITARD.')
    for T, kind, x in harmony(s):
        if kind == 'sub' and abs(T - b) < .01: yield (b, x)


# ---------------- reading the written solos ----------------
def _solo(s, ch, tag):
    return sorted((e for e in s.ev[ch] if e.get('lk') and e['lk'][0] == tag), key=lambda e: e['t'])


def _high(s, ch, e):
    """High for this player in this solo: in the top sixth of what he plays in it, and at least the A above the staff."""
    ps = sorted(x['n'] for x in _solo(s, ch, e['lk'][0]))
    return e['n'] >= 81 and e['n'] >= ps[int(len(ps) * .84)]


def _what(s, ch, e):
    return ('A HIGH ' + _name(e)) if _high(s, ch, e) else _art(_name(e))


def lick_line(s, who, det):
    name = 'RUDY' if who == 'r' else 'DOC'; ch = 'p1' if who == 'r' else 'p2'
    kind = det[0]
    e = next((x for x in s.ev[ch] if x.get('lk') and len(det) > 2 and abs(x['t'] - det[2]) < 1e-6), None)
    if e is None: return None
    if not _whole(e):
        return name + (' TRILLS.' if kind == 't' else ' LETS A NOTE FALL OFF.' if kind == '%' else ' HOLDS ONE LONG NOTE.')
    what = _what(s, ch, e); where = '%s OF %s' % (_degree(e)[0], _chord(e)); scoop = 'SCOOPS UP INTO' if '/' in e['lk'][2] else None
    if kind == 't':
        return '%s PLAYS A %s TRILL ON %s, %s.' % (name, 'HALF-STEP' if e['arp'][3] == 1 else 'WHOLE-STEP', what, where)
    if kind == '%': return '%s LETS %s FALL OFF, %s.' % (name, what, where)
    beats = e['d']
    if beats >= 2 and abs(beats - round(beats)) < .01: return '%s %s %s FOR %s BEATS, %s.' % (name, scoop or 'HOLDS', what, num(int(round(beats))), where)
    return '%s %s %s, %s.' % (name, scoop or 'SITS ON', what, where)


def _whole_det(s, who, det):
    e = next((x for x in s.ev['p1' if who == 'r' else 'p2'] if x.get('lk') and len(det) > 2 and abs(x['t'] - det[2]) < 1e-6), None)
    return e is not None and _whole(e)


def lick_plain(s, who, det):
    """The same marked note as lick_line, said without the names: what he does with it, and whether it is high, low, or
    the very top of his solo. Each of those is measured, not assumed."""
    name = 'RUDY' if who == 'r' else 'DOC'; ch = 'p1' if who == 'r' else 'p2'; kind = det[0]
    e = next((x for x in s.ev[ch] if x.get('lk') and len(det) > 2 and abs(x['t'] - det[2]) < 1e-6), None)
    if e is None: return None
    ps = sorted(x['n'] for x in _solo(s, ch, e['lk'][0])); hi = _high(s, ch, e)
    top = e['n'] == ps[-1] and ps.count(ps[-1]) == 1 and len(ps) >= 8
    low = e['n'] <= ps[int(len(ps) * .16)] and e['n'] <= 67
    what = 'THE HIGHEST NOTE OF HIS SOLO' if top else 'A HIGH NOTE' if hi else 'A LOW NOTE' if low else None
    beats = e['d']; b = ' FOR %s BEATS' % num(int(round(beats))) if beats >= 2 and abs(beats - round(beats)) < .01 else ''
    if kind == 't': return '%s PLAYS A TRILL%s.' % (name, ' ON ' + what if what else '')
    if kind == '%': return '%s LETS %s FALL OFF.' % (name, what or 'A NOTE')
    if '/' in e['lk'][2]: return '%s SCOOPS UP INTO %s%s.' % (name, what or 'A LONG NOTE', ' AND HOLDS IT' + b if b else '')
    if b: return '%s HOLDS %s%s.' % (name, what or 'ONE NOTE', b)
    return '%s LEANS ON %s.' % (name, what or 'ONE LONG NOTE')


def fancy(s):
    """Things worth a woot that are found by reading the notes: a figure moved through the changes, an opening idea that
    comes back, one note kept while the chords change, a fast run, an enclosure, a cross-rhythm. Each entry is
    (beat, who, line, rank) and every word of the line is worked out from the notes it points at."""
    out = []; joined = lambda a, b: abs(b['t'] - (a['t'] + a['d'])) < .02
    short = lambda e: _degree(e)[0].replace('THE ', '')
    for ch, who in (('p1', 'r'), ('p2', 'd')):
        name = 'RUDY' if who == 'r' else 'DOC'
        for tag in sorted(set(e['lk'][0] for e in s.ev[ch] if e.get('lk'))):
            es = [e for e in _solo(s, ch, tag)]; n = len(es)
            if n < 4: continue
            ck = lambda e: (e['lk'][3], e['lk'][4])
            # the same four-note shape on one chord after another
            i = 0
            while i + 12 <= n:
                g = [es[i + 4 * k:i + 4 * k + 4] for k in range((n - i) // 4)]
                shape = lambda grp: tuple(x['lk'][1] for x in grp)
                ok = lambda grp: all(abs(x['d'] - .5) < .01 for x in grp) and all(x['lk'][1].isdigit() for x in grp) and all(joined(grp[k], grp[k + 1]) for k in range(3)) and len(set(ck(x) for x in grp)) == 1
                k = 0
                while k < len(g) and ok(g[k]) and shape(g[k]) == shape(g[0]) and (k == 0 or (joined(g[k - 1][3], g[k][0]) and ck(g[k][0]) != ck(g[k - 1][0]))): k += 1
                if k >= 3 and len(set(shape(g[0]))) >= 3 and all(_whole(x) for q in g[:k] for x in q):
                    last = g[k - 1][3]; fig = '-'.join(shape(g[0])); chs = [_chord(q[0]) for q in g[:k]]
                    line = _short('%s PLAYS %s ON %s. SAME SHAPE, NEW CHORD.' % (name, fig, ', '.join(chs[:-1]) + ' AND ' + chs[-1]),
                                  '%s PLAYS %s ON %s.' % (name, fig, ', '.join(chs[:-1]) + ' AND ' + chs[-1]),
                                  '%s PLAYS %s ON %s CHORDS IN A ROW. SAME SHAPE, NEW CHORD EACH TIME.' % (name, fig, num(k)))
                    if k > 3: line = '%s PLAYS %s ON %s CHORDS IN A ROW. SAME SHAPE, NEW CHORD EACH TIME.' % (name, fig, num(k))
                    out.append((g[2][3]['t'] + .5, who, line, 0)); i += 4 * k
                else: i += 1
            # phrases: a rest of half a beat or more ends one
            ph = [[es[0]]]
            for a, b in zip(es, es[1:]):
                if b['t'] - (a['t'] + a['d']) >= .49: ph.append([b])
                else: ph[-1].append(b)
            sig = lambda p: tuple((x['lk'][1], round(x['d'], 2)) for x in p[:4])
            if len(ph[0]) >= 4:
                for p in ph[1:]:
                    if len(p) >= 4 and sig(p) == sig(ph[0]) and p[0]['t'] - ph[0][0]['t'] >= 8 and all(_whole(x) for x in p[:4] + ph[0][:4]):
                        mv = set(int(round(x['n'] - y['n'])) for x, y in zip(p[:4], ph[0][:4]))
                        how = ('NOTE FOR NOTE' if mv == {0} else '%s %s' % (span_name(list(mv)[0]), 'HIGHER' if list(mv)[0] > 0 else 'LOWER')) if len(mv) == 1 else 'RESHAPED TO FIT THE NEW CHORD'
                        out.append((p[3]['t'] + p[3]['d'], who, '%s BRINGS BACK THE PHRASE THAT OPENED HIS SOLO, %s.' % (name, how), 1))
            # one pitch kept while the chords change under it
            i = 0
            while i < n:
                j = i
                while j + 1 < n and es[j + 1]['n'] == es[i]['n'] and es[j + 1]['t'] - (es[j]['t'] + es[j]['d']) <= 1.01: j += 1
                chords = []
                for x in es[i:j + 1]:
                    if not chords or ck(x) != ck(chords[-1]): chords.append(x)
                if len(chords) >= 3 and j - i >= 2 and _whole(es[i]):
                    x3 = chords[2]; degs = [short(x) for x in chords[:3]]
                    line = '%s REPEATS ONE NOTE, %s, AS THE CHORDS CHANGE. IT IS THE %s, THEN THE %s, THEN THE %s.' % (name, PCN[int(round(es[i]['n'])) % 12], degs[0], degs[1], degs[2])
                    if len(line) > 84: line = '%s REPEATS ONE NOTE, %s, WHILE %s CHORDS GO BY UNDER IT.' % (name, PCN[int(round(es[i]['n'])) % 12], num(len(chords)))
                    out.append((x3['t'] + x3['d'], who, line, 1))
                i = j + 1
            # one note he keeps coming back to while the others walk down
            for i in range(n - 6):
                w = es[i:i + 7]
                if all(joined(w[k], w[k + 1]) for k in range(6)) and len(set(x['n'] for x in w[0::2])) == 1 and _whole(w[0]):
                    others = [x['n'] for x in w[1::2]]
                    if all(o < w[0]['n'] for o in others) and all(others[k + 1] < others[k] for k in range(len(others) - 1)):
                        out.append((w[6]['t'] + w[6]['d'], who, '%s KEEPS RETURNING TO ONE NOTE, %s, WHILE THE NOTES BETWEEN WALK DOWN.' % (name, _what(s, ch, w[0])), 1)); break
            # straight up the chord in thirds
            ORDER = ['ROOT', 'THIRD', 'FIFTH', 'SEVENTH', 'NINTH', 'ELEVENTH', 'THIRTEENTH']
            base = lambda x: short(x).replace('MAJOR ', '').replace('FLAT ', '').replace('SHARP ', '')
            i = 0
            while i < n:
                j = i
                while j + 1 < n and joined(es[j], es[j + 1]) and ck(es[j + 1]) == ck(es[i]) and es[j + 1]['d'] <= .51 and es[j + 1]['n'] > es[j]['n'] and _whole(es[j + 1]) \
                        and base(es[j]) in ORDER and base(es[j + 1]) in ORDER and ORDER.index(base(es[j + 1])) == ORDER.index(base(es[j])) + 1: j += 1
                if j - i >= 3 and es[i]['d'] <= .51 and _whole(es[i]):
                    out.append((es[j]['t'] + es[j]['d'], who, '%s RUNS %s STRAIGHT UP IN THIRDS, FROM %s TO %s.' % (name, _chord(es[i]), _degree(es[i])[0], _degree(es[j])[0]), 2))
                i = j + 1
            # fast runs
            i = 0
            while i < n:
                j = i
                while j + 1 < n and es[j]['d'] <= .34 and es[j + 1]['d'] <= .34 and joined(es[j], es[j + 1]): j += 1
                m = j - i + 1
                if m >= 6:
                    d = es[i]['d']; kind = 'SIXTEENTHS' if abs(d - .25) < .02 else 'TRIPLETS' if abs(d - 1 / 3.0) < .03 else 'FAST NOTES'
                    steps = [es[k + 1]['n'] - es[k]['n'] for k in range(i, j)]; net = es[j]['n'] - es[i]['n']
                    oneway = sum(1 for x in steps if x * net > 0) >= .75 * len(steps) and abs(net) >= 7
                    line = '%s RIPS OFF %s %s IN A ROW%s.' % (name, num(m), kind, (', %s %s' % ('UP' if net > 0 else 'DOWN', span_name(net))) if oneway else '')
                    out.append((es[j]['t'] + es[j]['d'], who, line, 2))
                i = j + 1
            # an enclosure: a half step above and a half step below, then the note itself
            for i in range(n - 2):
                a, b, c = es[i:i + 3]
                if {a['lk'][1], b['lk'][1]} == {'<', '>'} and c['d'] >= .5 and joined(a, b) and joined(b, c) and _whole(c) and sorted((a['n'] - c['n'], b['n'] - c['n'])) == [-1, 1]:
                    o = ('ABOVE', 'BELOW') if a['n'] > c['n'] else ('BELOW', 'ABOVE')
                    out.append((c['t'] + c['d'], who, '%s CIRCLES %s OF %s. HALF STEP %s, HALF STEP %s, THEN %s.' % (name, _degree(c)[0], _chord(c), o[0], o[1], _name(c)), 4))
            # a blue note that lasts long enough to hear
            for e in es:
                T = set(x % 12 for x in chip.Q[e['lk'][4]][0])
                if e['lk'][1] in ('b3', 'b5') and e['d'] >= .5 and 4 in T and _whole(e) and _degree(e)[0] in ('THE FLAT THIRD', 'THE FLAT FIFTH', 'THE SHARP NINE', 'THE SHARP ELEVEN', 'THE FLAT FIVE'):
                    out.append((e['t'] + e['d'], who, '%s BENDS THE HARMONY WITH A BLUE NOTE, THE FLAT %s OVER %s.' % (name, 'THIRD' if e['lk'][1] == 'b3' else 'FIFTH', _chord(e)), 3))
    # a held note above everything he has played so far
    mel = sorted((e for e in s.ev['p1'] if INAME.get(id(e['inst'])) in ('LEAD', 'LEADB', 'SOFT', 'TENOR', 'SOPR', 'ALTO')), key=lambda e: e['t']); top = None
    for e in mel:
        if top is not None and e['n'] > top and e['d'] >= 1.5 and e['t'] - mel[0]['t'] >= 32 and e['n'] >= 79 and _whole(e):
            nm = ('A HIGH ' if e['n'] >= 81 else '') + _name(e); nm = nm if nm.startswith('A HIGH') else _art(nm)
            hold = ' AND HOLDS IT FOR %s BEATS' % num(int(round(e['d']))) if e['d'] >= 2 and abs(e['d'] - round(e['d'])) < .01 else ' AND HOLDS IT'
            out.append((e['t'] + min(e['d'], 2.0), 'r', 'RUDY REACHES HIS HIGHEST NOTE SO FAR, %s,%s.' % (nm, hold), 1))
        top = e['n'] if top is None else max(top, e['n'])
    for ch, name in (('p1', 'RUDY'), ('p2', 'DOC')):
        es = sorted((e for e in s.ev[ch] if not e.get('lk') and INAME.get(id(e['inst'])) in ('PLUCK', 'LEAD', 'LEADB', 'SOFT', 'BELL', 'TENOR', 'SOPR', 'ALTO')), key=lambda e: e['t'])
        i = 0
        while i < len(es):
            j = i
            while j + 1 < len(es) and es[j]['d'] <= .34 and es[j + 1]['d'] <= .34 and joined(es[j], es[j + 1]) and (es[j + 1]['n'] - es[j]['n']) * (es[i + 1]['n'] - es[i]['n']) > 0: j += 1
            m = j - i + 1
            if m >= 8:
                steps = set(abs(int(round(es[k + 1]['n'] - es[k]['n']))) for k in range(i, j)); net = es[j]['n'] - es[i]['n']; dr = 'UP' if net > 0 else 'DOWN'
                val = 'SIXTEENTHS' if abs(es[i]['d'] - .25) < .02 else 'TRIPLETS' if abs(es[i]['d'] - 1 / 3.0) < .03 else 'FAST NOTES'
                scale = 'A WHOLE-TONE SCALE' if steps == {2} else 'THE CHROMATIC SCALE' if steps == {1} else None
                if scale: line = '%s RUNS %s %s, %s %s WITHOUT A TURN.' % (name, dr, scale, num(m), val)
                else: line = '%s RUNS %s %s IN %s, %s NOTES WITHOUT A TURN.' % (name, dr, span_name(net), val, num(m))
                for frac in (.5, 1.0): out.append((es[i]['t'] + frac * (es[j]['t'] + es[j]['d'] - es[i]['t']), 'r' if ch == 'p1' else 'd', line, 1))
            i = j + 1
    # two soloists trading
    solos = []
    for ch, who in (('p1', 'r'), ('p2', 'd')):
        for tag in set(e['lk'][0] for e in s.ev[ch] if e.get('lk')):
            es = _solo(s, ch, tag); solos.append((es[0]['t'], es[-1]['t'] + es[-1]['d'], who))
    solos.sort()
    for (a0, a1, w0), (b0, b1, w1) in zip(solos, solos[1:]):
        bar = _meter(s, b0)
        if w0 != w1 and bar and b0 - a1 < bar and b0 - a0 > 0:
            la = round((b0 - a0) / bar)
            nxt = [q for q in solos if q[0] > b0 + .01]; lb = round(((nxt[0][0] if nxt else b1) - b0) / bar)
            if la == lb and la in (2, 4, 8):
                nm = {'r': 'RUDY', 'd': 'DOC'}
                out.append((b0 + min(bar, 4), w1, '%s ANSWERS %s WITH %s BARS OF HIS OWN. THEY ARE TRADING %s.' % (nm[w1], nm[w0], num(la), {2: 'TWOS', 4: 'FOURS', 8: 'EIGHTS'}[la]), 0))
    out += [c[:4] for c in crosses(s)]
    return out


def crosses(s):
    """Cross-rhythms: a steady pulse in one part that does not fit the bar the rest of the band is counting."""
    out = []
    voices = [('AMOS', 'EVEN NOTES', sorted(e['t'] for e in s.ev['tri'])),
              ('GUS', 'EVEN RIDE CYMBAL HITS', sorted(e['t'] for e in s.ev['noi'] if KIT.get(id(e['inst'])) == 'r')),
              ('DOC', 'EVEN CHORDS', sorted(set(round(e['t'], 3) for e in s.ev['p2'] if INAME.get(id(e['inst'])) in ('COMP', 'STAB'))))]
    for who, what, ts in voices:
        i = 0
        while i + 1 < len(ts):
            I = round(ts[i + 1] - ts[i], 3); j = i + 1
            while j + 1 < len(ts) and abs(ts[j + 1] - ts[j] - I) < .005: j += 1
            m = j - i + 1; bar = _meter(s, ts[i])
            if m >= 6 and bar and I > 0:
                r = Fraction(bar).limit_denominator(8) / Fraction(I).limit_denominator(8); p, q = r.numerator, r.denominator
                nb = Fraction(bar).limit_denominator(8); count = nb.numerator                       # 3 for 3/4, 7 for 7/8, 5 for 5/8
                natural = q == 1 and (p % count == 0 or count % p == 0)
                if not natural:
                    mname = {2.5: 'FIVE-EIGHT', 3.5: 'SEVEN-EIGHT', 3: 'THREE-FOUR', 4: 'FOUR-FOUR', 5: 'FIVE-FOUR', 7: 'SEVEN-FOUR'}.get(bar)
                    val = {.75: 'DOTTED EIGHTHS', 1: 'QUARTER NOTES', 1.5: 'DOTTED QUARTERS', 2: 'HALF NOTES', 3: 'DOTTED HALVES'}.get(I)
                    verb = {'AMOS': 'PLAYS', 'GUS': 'RIDES IN', 'DOC': 'COMPS IN'}[who]
                    if q == 1: line = '%s PLAYS %s %s IN EACH BAR OF %s. %s AGAINST %s.' % (who, num(p), what, num(count), num(p), num(count))
                    elif (bar, I) == (3, 2): line = '%s PLAYS IN TWOS ACROSS THE BARS OF THREE. A HEMIOLA.' % who
                    elif mname and val: line = '%s %s STEADY %s STRAIGHT ACROSS THE %s BAR LINES.' % (who, verb, val, mname)
                    else: line = None
                    for k in range(i + 4, j, 4):                      # from the fifth hit on, while it is still going
                        if line: out.append((ts[k], 'b', line, 0, ts[i], ts[j], I))
            i = j
    return out


CLS = [(0, ('QUARTER TONE', 'CHANGES KEY', 'KEY CHANGE', 'TRADING', 'SAME SHAPE')),
       (.2, ('MAJOR THIRDS', 'THE SAME', 'BY HALF STEPS')),
       (.4, ('AGAINST', 'HEMIOLA', 'STRAIGHT ACROSS')),
       (.6, ('HIS SOLO', 'ANOTHER SOLO')),
       (1, ('HIGHEST NOTE', 'BREAK ALONE', 'SOLOS ALONE', 'TO HIMSELF', 'SETS IT UP', 'THE GROOVE', 'COMES IN', 'COMES BACK IN', 'LAYS OUT', 'BRINGS BACK',
            'REPEATS ONE NOTE', 'KEEPS RETURNING')),
       (1, ('SCALE',)),
       (2, ('RIPS OFF', 'STRAIGHT UP', 'HARMONIZES', 'DOUBLES', 'ECHOES', 'LEAPS', 'BROKEN CHORDS')),
       (3, ('FILL', 'BLUE NOTE')),
       (4, ('CIRCLES', 'CRASH', 'RITARD', 'TRITONE SUB'))]
ONCE = ('MAJOR THIRDS', 'THE SAME', 'BY HALF STEPS', 'AGAINST', 'HEMIOLA', 'STRAIGHT ACROSS', 'TRITONE SUB', 'BROKEN CHORDS')      # said once a tune
cls = lambda line, d=2: 0 if re.search(r'PLAYS \d-\d', line) else next((v for v, ws in CLS if any(w in line for w in ws)), d)


def plain(line):
    """The line as the game shows it. The sentences above are exact (which note, which chord, which key) so they can be
    checked against the notes; the player only needs to hear what the cool thing is, so the names come out here. Nothing
    is added: 'high' stays only where the exact line said high, a count stays the same count."""
    m = re.match(r"(RUDY|DOC) (SITS ON|HOLDS|SCOOPS UP INTO) (AN? |A HIGH )[A-G](?: SHARP| FLAT)?(?: FOR (\w+) BEATS)?, THE ", line)
    if m:
        n, verb, hi, beats = m.group(1), m.group(2), m.group(3) == 'A HIGH ', m.group(4)
        if verb == 'SCOOPS UP INTO': return '%s SCOOPS UP INTO %s%s.' % (n, 'A HIGH NOTE' if hi else 'A LONG NOTE', ' AND HOLDS IT FOR %s BEATS' % beats if beats else '')
        if beats: return '%s HOLDS %s FOR %s BEATS.' % (n, 'A HIGH NOTE' if hi else 'ONE NOTE', beats)
        return '%s LEANS ON %s.' % (n, 'A HIGH NOTE' if hi else 'ONE LONG NOTE')
    m = re.match(r"(RUDY|DOC) PLAYS A (?:HALF|WHOLE)-STEP TRILL ON (A HIGH |AN? )", line)
    if m: return '%s PLAYS A TRILL%s.' % (m.group(1), ' ON A HIGH NOTE' if m.group(2) == 'A HIGH ' else '')
    m = re.match(r"(RUDY|DOC) LETS (AN? |A HIGH )[A-G](?: SHARP| FLAT)? FALL OFF", line)
    if m: return '%s LETS %s FALL OFF.' % (m.group(1), 'A HIGH NOTE' if m.group(2) == 'A HIGH ' else 'A NOTE')
    m = re.match(r"(GUS FILLS AND THE BAND|THE WHOLE BAND) CHANGES KEY(.*)$", line)
    if m:
        rest = m.group(2); mm = re.match(r", FROM (.+) (MAJOR|MINOR) TO (.+) (MAJOR|MINOR)\.$", rest)
        if mm and mm.group(1) == mm.group(3) and mm.group(2) != mm.group(4): return '%s TURNS THE TUNE FROM %s TO %s.' % (m.group(1), mm.group(2), mm.group(4))
        return '%s CHANGES KEY.' % m.group(1)
    if line.startswith('THE BAND CHANGES KEY AGAIN'): return 'THE BAND CHANGES KEY AGAIN.'
    m = re.match(r"KEY CHANGE NUMBER (\w+) IN A ROW", line)
    if m: return 'KEY CHANGE NUMBER %s IN A ROW.' % m.group(1)
    if line.startswith('ONE MORE KEY CHANGE'): return 'ONE MORE KEY CHANGE AND THE BAND IS BACK IN THE KEY IT STARTED IN.'
    if 'BY MAJOR THIRDS' in line: return 'THE BAND PASSES THROUGH THREE KEYS IN A ROW.' + (' COLTRANE CHANGES.' if 'COLTRANE' in line else '')
    m = re.match(r"THE SAME .* CHORD (CLIMBS|DROPS) IN [A-Z ]+\. (.*)\.$", line)
    if m: return 'THE WHOLE BAND PLAYS THE SAME CHORD SHAPE %s TIMES, %s EACH TIME.' % (num(len(m.group(2).split(', '))), 'HIGHER' if m.group(1) == 'CLIMBS' else 'LOWER')
    m = re.match(r"(.+) PLAYS? A TRITONE SUB", line)
    if m: return '%s A SURPRISE CHORD AND %s DOWN A HALF STEP OUT OF IT.' % (m.group(1) + (' SLIP IN' if ' AND ' in m.group(1) else ' SLIPS IN'), 'SLIDE' if ' AND ' in m.group(1) else 'SLIDES')
    m = re.match(r"(RUDY|DOC) PLAYS (\d(?:-\d)+) ON (.*?)(?:\. SAME SHAPE.*)?\.?$", line)
    if m:
        k = re.match(r"(\w+) CHORDS IN A ROW", m.group(3)); cnt = k.group(1) if k else num(len(re.split(r", | AND ", m.group(3))))
        return '%s PLAYS THE SAME %s-NOTE SHAPE ON %s CHORDS IN A ROW.' % (m.group(1), num(len(m.group(2).split('-'))), cnt)
    m = re.match(r"(RUDY|DOC) BRINGS BACK THE PHRASE THAT OPENED HIS SOLO, (.*)\.$", line)
    if m: return '%s BRINGS BACK THE PHRASE THAT OPENED HIS SOLO%s.' % (m.group(1), ', NOTE FOR NOTE' if m.group(2) == 'NOTE FOR NOTE' else ', HIGHER THIS TIME' if m.group(2).endswith('HIGHER') else ', LOWER THIS TIME' if m.group(2).endswith('LOWER') else '')
    m = re.match(r"(RUDY|DOC) REPEATS ONE NOTE", line)
    if m: return '%s REPEATS ONE NOTE WHILE THE CHORDS CHANGE UNDER IT.' % m.group(1)
    m = re.match(r"(RUDY|DOC) KEEPS RETURNING TO ONE NOTE, (A HIGH )?", line)
    if m: return '%s KEEPS RETURNING TO ONE %sNOTE WHILE THE NOTES BETWEEN WALK DOWN.' % (m.group(1), 'HIGH ' if m.group(2) else '')
    m = re.match(r"(RUDY|DOC) RUNS .* STRAIGHT UP IN THIRDS", line)
    if m: return '%s RUNS STRAIGHT UP THE CHORD, NOTE BY NOTE.' % m.group(1)
    m = re.match(r"(RUDY|DOC) RIPS OFF (\w+) \w+(?: NOTES)? IN A ROW(?:, (UP|DOWN) )?", line)
    if m: return '%s RIPS OFF %s FAST NOTES IN A ROW%s.' % (m.group(1), m.group(2), ', STRAIGHT ' + m.group(3) if m.group(3) else '')
    m = re.match(r"(RUDY|DOC) CIRCLES .*\. HALF STEP (ABOVE|BELOW), HALF STEP", line)
    if m: return '%s CIRCLES A NOTE, %s, BEFORE LANDING ON IT.' % (m.group(1), 'ABOVE THEN BELOW' if m.group(2) == 'ABOVE' else 'BELOW THEN ABOVE')
    m = re.match(r"(RUDY|DOC) BENDS THE HARMONY WITH A BLUE NOTE", line)
    if m: return '%s SLIPS IN A BLUE NOTE.' % m.group(1)
    m = re.match(r"RUDY REACHES HIS HIGHEST NOTE SO FAR, .*?,( AND HOLDS IT.*)$", line)
    if m: return 'RUDY REACHES HIS HIGHEST NOTE SO FAR' + m.group(1)
    m = re.match(r"(RUDY|DOC) RUNS (UP|DOWN) .*?(\w+) (?:SIXTEENTHS|TRIPLETS|FAST NOTES|NOTES) WITHOUT A TURN\.$", line)
    if m: return '%s RUNS %s %s FAST NOTES WITHOUT A TURN.' % (m.group(1), m.group(2), m.group(3))
    m = re.match(r"(AMOS|GUS|DOC) (?:PLAYS|RIDES IN|COMPS IN) STEADY .* STRAIGHT ACROSS THE .* BAR LINES\.$", line)
    if m: return {'AMOS': 'AMOS KEEPS', 'GUS': "GUS'S RIDE CYMBAL KEEPS", 'DOC': "DOC'S CHORDS KEEP"}[m.group(1)] + ' A STEADY PULSE THAT CUTS RIGHT ACROSS THE BAR LINES.'
    if line.startswith('GUS') and 'FILL' in line:
        return re.sub(r" IN (?:EIGHTHS|SIXTEENTHS|TRIPLETS),", ",", line).replace(', EIGHTHS THEN SIXTEENTHS,', ', SPEEDING UP,')
    m = re.match(r"DOC DOUBLES RUDY NOTE FOR NOTE .* (BELOW|ABOVE)\. PARALLEL", line)
    if m: return 'DOC SHADOWS RUDY NOTE FOR NOTE, THE SAME DISTANCE %s HIM ALL THE WAY.' % m.group(1)
    m = re.match(r"DOC HARMONIZES RUDY NOTE FOR NOTE, (.*) (UNDER|ABOVE) THE TUNE\.$", line)
    if m: return 'DOC HARMONIZES RUDY NOTE FOR NOTE, %s%s THE TUNE.' % ('IN ' + m.group(1) + ' ' if m.group(1) in ('THIRDS', 'SIXTHS', 'THIRDS AND SIXTHS') else '', m.group(2))
    if line.startswith('DOC ECHOES EVERY NOTE RUDY PLAYS'): return 'DOC ECHOES EVERY NOTE RUDY PLAYS, JUST BEHIND HIM.'
    m = re.match(r"RUDY LEAPS (UP|DOWN) (.*?)(?: TO (A HIGH|A LOW|AN?) [A-G](?: SHARP| FLAT)?)? AND STAYS", line)
    if m:
        up = m.group(1) == 'UP'; octave = m.group(2) == 'AN OCTAVE'; to = m.group(3)
        if octave: return 'RUDY %s A WHOLE OCTAVE AND STAYS %s THERE.' % ('LEAPS UP' if up else 'DROPS', m.group(1))
        if up: return 'RUDY LEAPS UP%s AND STAYS UP THERE.' % (' TO A HIGH NOTE' if to == 'A HIGH' else '')
        return 'RUDY DROPS%s AND STAYS DOWN THERE.' % (' TO A LOW NOTE' if to == 'A LOW' else ' DOWN')
    if line.startswith('AMOS COMES IN ON ONE LONG LOW'): return 'AMOS COMES IN ON ONE LONG LOW NOTE.'
    if line.startswith('AMOS COMES IN AND STAYS ON ONE NOTE'): return 'AMOS COMES IN AND STAYS ON ONE NOTE.'
    if line.startswith('AMOS WALKS THE BASS DOWN BY HALF STEPS'): return 'AMOS WALKS THE BASS DOWN BY HALF STEPS, A NEW CHORD ON EVERY STEP.'
    return line


def scan(s):
    """Every beat of the tune, looked at strictly: the real events, for filling long gaps between marked cues."""
    end = max(e['t'] + e['d'] for ch in ('p1', 'p2', 'tri') for e in s.ev[ch]); found = []; b = 4.0
    beats = set(T for T, k, x in harmony(s) if 4 <= T < end - 6) | set(f['b'] for f in fills(s) if 4 <= f['b'] < end - 6)
    while b < end - 10: beats.add(b); b += .5
    for b in sorted(beats):
      for b1, line in truths(s, b, True):
        if not any(abs(f[0] - b1) < .01 and f[1] == line for f in found):
            found.append((b1, line))
            again = _harm_line if ('HARMONIZES' in line or 'DOUBLES' in line) else _echo_line if 'ECHOES' in line else _arp_line if 'BROKEN CHORDS' in line else None
            for k in (8, 16, 24):                       # still going on? Only if the same sentence is still true of the next stretch
                if again and again(s, b1 + k - .01, b1 + k + (8 if again is _arp_line else 12)) == line: found.append((b1 + k, line))
    return found


GAPS = (4.6, 9.0, 11.0)      # least seconds between two woots: for the best things, for good ones, for the small ones


def export(s, log=None, dbg=None, exact=False):
    """The cue list for one tune. Claps (the end of a solo, the end of the tune) are fixed. Woots are chosen from everything
    that can be said truthfully about the notes: the best things first, never two within a few seconds, nothing repeated
    close by."""
    if getattr(s, 'P', None) is None: s.P = chip.Prog.last            # the chart of the tune that was just built
    sec = lambda b: s.sec(b) + Song.LEADIN / 60.0
    fixed = []; cand = []
    for m in getattr(s, 'marks', []):
        b, k, who = m[0], m[1], m[2]; det = m[3] if len(m) > 3 else None
        if k != 'l': fixed.append((sec(b), k, who, '')); continue
        at = []; line = lick_line(s, who, det) if det else describe(s, b, at=at)
        if not line:
            if log is not None: log.append(round(sec(b), 2))
            continue
        if at: b = at[-1]
        cand.append(dict(t=sec(b), who=who if det else 'b', line=line, c=cls(line), marked=True, plain=lick_plain(s, who, det) if det and _whole_det(s, who, det) else None))
    for b, who, line, r in fancy(s): cand.append(dict(t=sec(b), who=who, line=line, c=cls(line), marked=False))
    for b, line in scan(s): cand.append(dict(t=sec(b), who='b', line=line, c=cls(line), marked=False))
    if dbg is not None: dbg.extend(sorted(cand, key=lambda c: c['t']))
    keep = []
    for cu in sorted(fixed, key=lambda q: (-PR[q[1]], q[0])):
        if all(abs(cu[0] - o[0]) >= 3.4 for o in keep): keep.append(cu)
    last = max(q[0] for q in keep) if keep else 0; said = []
    for c in sorted(cand, key=lambda c: (c['c'] - (1 if c['marked'] else 0), not c['marked'], c['t'])):
        t = c['t']; line = c['line']
        gap = GAPS[0] if c['marked'] or c['c'] <= 1 else GAPS[1] if c['c'] <= 2 else GAPS[2]
        if any(abs(t - o[0]) < (gap if o[1] == 'l' else 3.4) for o in keep): continue
        if not c['marked'] and (t < 5.5 or t > last - 6): continue
        if any(w in line for w in ONCE) and any(next(w for w in ONCE if w in line) in o for _, o in said): continue
        if any(o == line and abs(t - q) < 30 for q, o in said): continue
        if 'CIRCLES' in line and sum(1 for _, o in said if 'CIRCLES' in o) >= 2: continue
        if c['c'] == 4 and not c['marked']:                    # the small things only where nothing else is going on
            if any(abs(t - o[0]) < 7 for o in keep): continue
        if len(_wrap(line)) > 3 or any(ch not in "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ.,:-/+!?'>< " for ch in line): continue
        keep.append((t, 'l', c['who'], line, c.get('plain'))); said.append((t, line))
    say = lambda q: q[3] if exact else (q[4] if len(q) > 4 and q[4] else plain(q[3]))
    out = [[round(q[0], 2), q[1], q[2], say(q)] if q[3] else [round(q[0], 2), q[1], q[2]] for q in sorted(keep, key=lambda q: q[0])]
    last = None                                          # two key changes close together: the second one says so
    for c in out:
        if len(c) > 3 and c[3] == 'THE WHOLE BAND CHANGES KEY.':
            if last is not None and c[0] - last < 15: c[3] = 'THE BAND CHANGES KEY AGAIN.'
            last = c[0]
    return out
