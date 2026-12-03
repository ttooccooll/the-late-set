"""Cues for the game, taken from the arrangement itself.

A cue is [seconds, kind, who, line]. kind 's' is the end of a solo and 'e' the end of the tune (clap); 'l' is a moment
worth a woot. Every 'l' cue carries a line of text that states what happens in the music at that instant, worked out
here from the notes: a key change, a drum fill, somebody coming in or dropping out, a trill. A mark where nothing of the
kind can be found in the notes is dropped, so the game never describes something the band did not play.
"""
import chip
from chip import Song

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


def describe(s, b, strict=False, at=None):
    """What happens at beat b, as one true sentence, or None. strict (used when scanning a whole tune) asks for
    longer silences before an entrance counts, and ignores the weaker signs. When somebody comes in, the beat of his first
    note is appended to `at`, so the cue lands where he starts playing and not at the bar line before it."""
    W = 8.0; eps = .01; Q = 8.0 if strict else 4.0
    def first(chs, span):
        t = min(e['t'] for ch in chs for e in _win(s, ch, b - eps, b + span))
        if at is not None: at.append(t)
        return t
    pitched = lambda a, c: [e for ch in ('p1', 'p2', 'tri') for e in _win(s, ch, a, c)]
    med = lambda ev: sorted(e['sh'] for e in ev)[len(ev) // 2] if ev else None
    shb, sha = med(pitched(b - W, b - eps)), med(pitched(b - eps, b + W))
    drums = lambda a, c: len(_win(s, 'noi', a, c)) + len(_win(s, 'dmc', a, c))
    def hits(a, c):
        return (sum(1 for e in _win(s, 'dmc', a, c) if e['n'] in ('n', 't', 'u'))
                + sum(1 for e in _win(s, 'noi', a, c) if KIT.get(id(e['inst'])) in ('s', 'S')))
    toms_now = sum(1 for e in _win(s, 'dmc', b - 2.0, b - eps) if e['n'] in ('t', 'u'))
    usual = sorted(hits(b - 2.0 - k, b - k - eps) for k in (2.0, 4.0, 6.0, 8.0, 10.0, 12.0))[3]      # the groove's own busyness
    usual_toms = max(sum(1 for e in _win(s, 'dmc', b - 2.0 - k, b - k - eps) if e['n'] in ('t', 'u')) for k in (4.0, 6.0, 8.0, 10.0, 12.0))
    raw = hits(b - 2.0, b - eps)
    fill = raw if (raw >= 4 and raw >= usual + 3) or (toms_now >= 2 and usual_toms == 0 and raw >= 3) else 0
    crash = any(KIT.get(id(e['inst'])) == 'c' for e in _win(s, 'noi', b - .26, b + .3))
    p1b, p1a = _win(s, 'p1', b - W, b - eps), _win(s, 'p1', b - eps, b + W)
    name = lambda ev: max(set(INAME.get(id(e['inst']), '?') for e in ev), key=[INAME.get(id(e['inst']), '?') for e in ev].count) if ev else None
    nb, na = name(p1b), name(p1a)
    near = lambda ch, a, c: sum(e['d'] for e in _win(s, ch, a, c))
    # is anything sounding on the channel in [a, c)? A note held over from before counts: a rest has to be a real rest
    snd = lambda ch, a, c: any(e['t'] < c and e['t'] + e['d'] > a + .05 for e in s.ev[ch] if not isinstance(e['n'], (int, float)) or e['n'] > 0)
    mean = lambda ev: sum(e['n'] * e['d'] for e in ev) / sum(e['d'] for e in ev) if ev else None
    if shb is not None and sha is not None and abs(sha - shb) >= .2:
        return 'THE WHOLE TUNE JUST SLID %s A QUARTER TONE.' % ('UP' if sha > shb else 'DOWN')
    hb, ha = _pcs(s, b - 12, b - eps), _pcs(s, b - eps, b + 12)
    if sum(hb) and sum(ha):
        c0 = _cos(hb, ha); best = max(_cos(hb[-k:] + hb[:-k], ha) for k in range(1, 12))
        if best > .8 and best - c0 > .35:
            return 'GUS ROLLS INTO IT AND THE WHOLE BAND CHANGES KEY.' if fill else 'THE WHOLE BAND JUST CHANGED KEY.'
    if na in SOLO and nb not in SOLO:
        return 'RUDY STEPS UP AND STARTS HIS SOLO.'
    if drums(b - Q, b - eps) >= Q and not snd('p1', b - Q, b - eps) and not snd('p2', b - Q, b - eps) and near('p1', b - eps, b + 3):
        t1 = first(('p1',), 3); first_time = not near('p1', -99, b - Q)
        if snd('tri', b - Q, b - eps):
            return 'AMOS AND GUS SET UP THE GROOVE. NOW RUDY COMES IN.' if first_time else 'AMOS AND GUS HELD IT DOWN. NOW RUDY IS BACK IN.'
        return 'GUS SETS IT UP ALONE, AND NOW RUDY COMES IN.' if first_time else 'GUS HAD THAT STRETCH TO HIMSELF. NOW RUDY IS BACK IN.'
    if fill and crash:
        return 'GUS ROLLS AROUND THE KIT AND CRASHES INTO THE NEXT PART.'
    if drums(b - Q, b - eps) == 0 and drums(b - eps, b + 4) >= 3:
        t0 = first(('noi', 'dmc'), 4)
        if drums(t0, t0 + 4) >= 3:          # he has to keep playing once he starts
            return 'GUS COMES IN AND THE TUNE STARTS TO MOVE.' if drums(t0, t0 + 8) >= 8 else 'GUS COMES IN SOFTLY. A TAP HERE AND THERE.'
        if at is not None: at.pop()
    if drums(b - 4, b - eps) >= 4 and drums(b - eps, b + Q) == 0:
        return 'GUS LAYS OUT. THE ROOM GETS QUIET.'
    if fill:
        return 'GUS TUMBLES DOWN THE TOMS.' if toms_now >= 2 else 'GUS FIRES OFF A FILL ON THE SNARE.'
    if not snd('p1', b - (Q if strict else 3), b - eps) and near('p1', b - eps, b + 3):
        first(('p1',), 3)
        return 'RUDY COMES BACK IN WITH THE TUNE.' if near('p1', -99, b - eps) else 'RUDY COMES IN WITH THE TUNE.'
    if not snd('tri', b - Q, b - eps) and near('tri', b - eps, b + 4):
        first(('tri',), 4)
        return 'AMOS COMES IN UNDERNEATH.'
    p2b, p2a = name(_win(s, 'p2', b - W, b - eps)), name(_win(s, 'p2', b - eps, b + W))
    if p2a == 'HARM' and p2b != 'HARM':
        return 'DOC STARTS SHADOWING RUDY, NOTE FOR NOTE.'
    mb, ma = mean(p1b), mean(p1a); jump = 10 if strict else 7
    if strict and (near('p1', b - W, b - eps) < 4 or near('p1', b - eps, b + W) < 4): return None
    if mb and ma and ma - mb >= jump:
        return 'RUDY TAKES THE TUNE UP HIGH.'
    if mb and ma and mb - ma >= jump:
        return 'RUDY BRINGS THE TUNE DOWN LOW.'
    if strict: return None
    if crash:
        return 'GUS MARKS THE TOP OF THE NEXT PART WITH A CRASH.'
    d0, d1 = s.sec(b) - s.sec(b - 2), s.sec(b + 2) - s.sec(b)
    if d0 > 0 and d1 / d0 > 1.12:
        return 'THE BAND EASES OFF THE TEMPO TOGETHER.'
    return None


def lick_line(who, det):
    name = 'RUDY' if who == 'r' else 'DOC'
    kind, pitch = det
    if kind == 't': return name + ' TRILLS HIS WAY OUT OF THAT PHRASE.'
    if kind == '%': return name + ' LETS THE LAST NOTE FALL OFF THE END OF HIS LINE.'
    return name + (' HANGS ON A HIGH NOTE.' if pitch >= 84 else ' LEANS HARD ON A LONG NOTE.')


RANK = ['QUARTER', 'CHANGE', 'SOLO', 'HIMSELF', 'ALONE', 'GROOVE', 'HELD IT', 'COMES IN', 'LAYS OUT', 'SHADOW', 'CRASHES', 'TOMS', 'FILL', 'HIGH', 'LOW']


def scan(s):
    """Every beat of the tune, looked at strictly: the real events, for filling long gaps between marked cues."""
    end = max(e['t'] + e['d'] for ch in ('p1', 'p2', 'tri') for e in s.ev[ch]); found = []; b = 4.0
    while b < end - 10:
        at = []; line = describe(s, b, strict=True, at=at)
        if line and not any(abs(f[0] - (at[-1] if at else b)) < .01 and f[1] == line for f in found): found.append((at[-1] if at else b, line))
        b += .5
    return found


def export(s, log=None):
    out = []
    for m in getattr(s, 'marks', []):
        b, k, who = m[0], m[1], m[2]; det = m[3] if len(m) > 3 else None
        line = ''; at = []
        if k == 'l':
            line = lick_line(who, det) if det else describe(s, b, at=at)
            if not line:
                if log is not None: log.append(round(s.sec(b) + Song.LEADIN / 60.0, 2))
                continue
        if at and line: b = at[-1]
        out.append((s.sec(b) + Song.LEADIN / 60.0, k, who if det or k != 'l' else 'b', line))
    keep = []
    for cu in sorted(out, key=lambda q: (-PR[q[1]], q[0])):
        if all(abs(cu[0] - o[0]) >= 3.4 for o in keep): keep.append(cu)
    # fill stretches of 13 seconds or more with things that really happen there, best first
    rank = lambda line: next((i for i, w in enumerate(RANK) if w in line), len(RANK))
    extra = sorted(((rank(l), s.sec(b) + Song.LEADIN / 60.0, l) for b, l in scan(s)))
    last = max(q[0] for q in keep) if keep else 0
    for _, t, line in extra:
        times = sorted([0.0] + [q[0] for q in keep])
        before = max(x for x in times if x <= t) if any(x <= t for x in times) else 0.0
        after = min([x for x in times if x > t] or [1e9])
        if t > 5.5 and t < last - 6 and t - before >= 6 and after - t >= (3.6 if 'COMES IN' in line else 6) and (after - before >= 13 or before == 0.0) \
                and not any(q[3] == line and abs(q[0] - t) < 12 for q in keep):
            keep.append((t, 'l', 'b', line))
    return [[round(q[0], 2), q[1], q[2], q[3]] if q[3] else [round(q[0], 2), q[1], q[2]] for q in sorted(keep)]
