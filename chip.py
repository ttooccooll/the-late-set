"""NES 2A03 APU emulation + a small arranging engine.
Channels: 2 pulse (4 duties, 4-bit volume, 11-bit timers), triangle (32-step, no volume),
noise (15-bit LFSR, 16 periods, short mode), DPCM (1-bit delta, 7-bit DAC), nonlinear mixer.
All parameters change on a 60 Hz frame grid, as in a real NES music driver."""
import numpy as np, math, random, bisect, re, wave
from fractions import Fraction
from scipy import signal

CPU = 1789773.0; SR = 44100; OS = 8; FS = SR * OS; SPF = FS // 60
DUTY = np.array([[0,1,0,0,0,0,0,0],[0,1,1,0,0,0,0,0],[0,1,1,1,1,0,0,0],[1,0,0,1,1,1,1,1]], np.float32)
TRIW = np.array(list(range(15,-1,-1)) + list(range(16)), np.float32)
NPER = np.array([4,8,16,32,64,96,128,160,202,254,380,508,762,1016,2034,4068], np.float64)

def _lfsr(mode):
    reg = 1; n = 93 if mode else 32767; out = np.zeros(n, np.float32)
    for i in range(n):
        out[i] = 0.0 if reg & 1 else 1.0
        fb = (reg ^ (reg >> (6 if mode else 1))) & 1
        reg = (reg >> 1) | (fb << 14)
    return out
L0 = _lfsr(0); L1 = _lfsr(1)

# ---------------- DPCM drum samples (1-bit delta modulation at rate $F) -------------
DMC_RATE = 33143.9
def _dmc_encode(target):
    lev = 64; out = np.zeros(len(target), np.int16)
    for i, x in enumerate(target):
        if x > lev:
            if lev <= 125: lev += 2
        elif lev >= 2: lev -= 2
        out[i] = lev
    return out
def _mk_dmc():
    rng = np.random.RandomState(7); S = {}
    def sweep(f0, f1, dur, amp, noise=0.0):
        n = int(dur * DMC_RATE); t = np.arange(n) / DMC_RATE
        f = f1 + (f0 - f1) * np.exp(-t * 22)
        env = np.exp(-t * 4.5 / dur)
        x = np.sin(2 * np.pi * np.cumsum(f) / DMC_RATE) * amp * env
        if noise: x += rng.uniform(-1, 1, n) * noise * np.exp(-t * 7 / dur)
        lv = _dmc_encode(64 + x)
        pos = (np.arange(len(lv) + 1) * FS / DMC_RATE).astype(np.int64)
        return np.repeat(lv, np.diff(pos)).astype(np.uint8)
    S['k'] = sweep(170, 48, 0.12, 50)
    S['n'] = sweep(240, 175, 0.10, 24, noise=60)
    S['t'] = sweep(270, 160, 0.14, 44)
    S['u'] = sweep(175, 95, 0.17, 48)
    return S
DSEG = _mk_dmc()

# ---------------- instruments ----------------
class Inst:
    def __init__(s, vol=(12,), duty=(2,), rel=(), gate=0.9, arp=None, arpspd=1, vib=None, pitch=None, per=(3,), mode=0):
        s.vol = list(vol); s.duty = list(duty); s.rel = list(rel); s.gate = gate; s.arp = arp
        s.arpspd = arpspd; s.vib = vib; s.pitch = pitch; s.per = list(per); s.mode = mode; s.pwm = None

LEAD  = Inst(vol=[11,13,12,11,10,10,9], duty=[1,1,2], rel=[.5,.25], gate=.9, vib=(16,.16,6))
LEADB = Inst(vol=[12,14,13,12,11], duty=[1], rel=[.5,.25], gate=.92, vib=(14,.18,6.2))
SOFT  = Inst(vol=[5,7,8,9,9,8,8,7], duty=[2], rel=[.6,.4,.2], gate=.96, vib=(20,.14,5.5))
SAX   = Inst(vol=[9,12,11,10,10], duty=[1,1,2], rel=[.4], gate=.95, vib=(12,.15,6.5))
BELL  = Inst(vol=[13,11,9,8,7,6,5,5,4,4,3,3,3,2,2,2,2,1,1,1,1,1,0], duty=[0,2], gate=1)
PLUCK = Inst(vol=[11,8,6,5,4,3,3,2,2,1,1,0], duty=[1,1,2], gate=1)
COMP  = Inst(vol=[10,8,7,6,6,5], duty=[2], rel=[.5], gate=.75)
STAB  = Inst(vol=[9,7,5,3,2,1,0], duty=[1], gate=1)
PAD   = Inst(vol=[2,3,4,4,5], duty=[2], rel=[.6,.3], gate=1, arpspd=2)
ARP   = Inst(vol=[7,5,4,3,3,2,2,1], duty=[1], gate=1)
ECHO  = Inst(vol=[4,4,3,3,2], duty=[1], rel=[.5], gate=.9)
HARM  = Inst(vol=[7,9,8,8,7,7], duty=[2], rel=[.5], gate=.9)
FIN   = Inst(vol=[10,9,9,8,8,8,7,7,7,6,6,6,6,5,5,5,5,5,4,4,4,4,4,4,3,3,3,3,3,3,3,3,2,2,2,2,2,2,2,2,2,2,1,1,1,1,1,1,1,1,1,1,1,1,0], duty=[2], gate=1)
TB = Inst(gate=.9); TS = Inst(gate=.6); TL = Inst(gate=1.0)
NK = {
 'h': Inst(vol=[9,5,3], per=[3]), 'x': Inst(vol=[6,3,1], per=[2]),
 'o': Inst(vol=[7,6,5,4,4,3,3,2,2,1,1], per=[3]),
 'r': Inst(vol=[10,7,5,4,4,3,3,2,2,1,1], per=[2]),
 's': Inst(vol=[13,11,9,7,6,5,4,3,2,1], per=[8,6,5,5]),
 'S': Inst(vol=[15,13,11,9,8,6,5,4,3,2,1], per=[8,6,5,5]),
 'g': Inst(vol=[5,3,1], per=[6]),
 'c': Inst(vol=[14,13,12,11,10,9,9,8,8,7,7,6,6,5,5,5,4,4,4,3,3,3,2,2,2,2,1,1,1,1,1,1], per=[5,4]),
 'j': Inst(vol=[10,6,8,5,6,4,4,3,2,2,1,1], per=[1,2,1,2], mode=1),
 'b': Inst(vol=[9,7,5,4,3,2,1], per=[10,11,12]),
}

# ---------------- frame builders ----------------
def _pitch(e, I, i, L):
    p = np.full(L, float(e['n']))
    arp = e.get('arp') or I.arp
    if arp: p += np.array(arp, float)[(i // (e.get('arpspd') or I.arpspd)) % len(arp)]
    if I.vib:
        dl, dep, rate = I.vib
        p += np.where(i >= dl, dep * np.sin(2 * np.pi * rate * (i - dl) / 60.0), 0)
    if I.pitch: p += np.array(I.pitch, float)[np.minimum(i, len(I.pitch) - 1)]
    if e.get('bend'):
        semis, fr = e['bend']; p += semis * np.clip(1 - i / fr, 0, 1)
    if e.get('rise'):
        semis, fr = e['rise']; p += semis * np.clip((i - (L - fr)) / fr, 0, 1)
    return 440.0 * 2 ** ((p - 69) / 12)

def _tame(n):
    """A pulse wave above A5 sounds much louder than its level says, because that is where the ear is sharpest.
    Ease it off from there, to about 60% by A6, so a high bell or a top note sits in the mix instead of on top of it."""
    return 1.0 if not isinstance(n, (int, float)) or n <= 81 else max(.6, 1 - (n - 81) / 30.0)

def _pulse_frames(evs, NF):
    per = np.full(NF, 2047, np.int32); vol = np.zeros(NF, np.int32); duty = np.full(NF, 2, np.int32)
    evs = sorted(evs, key=lambda e: e['f0'])
    for k, e in enumerate(evs):
        f0 = e['f0']; nxt = evs[k+1]['f0'] if k + 1 < len(evs) else NF
        I = e['inst']; gate = e.get('gate', I.gate)
        on = max(1, int(round((e['f1'] - f0) * gate))); on = min(on, nxt - f0, NF - f0)
        if on <= 0: continue
        rel = max(0, min(len(I.rel), nxt - (f0 + on), NF - (f0 + on)))
        L = on + rel; i = np.arange(L)
        venv = np.array(I.vol, float)[np.minimum(i, len(I.vol) - 1)]
        if rel: venv[on:] = venv[on-1] * np.array(I.rel[:rel])
        sl = slice(f0, f0 + L)
        vol[sl] = np.clip(np.round(venv * e['v'] * _tame(e['n'])), 0, 15)
        dd = np.array(I.duty)[np.minimum(i, len(I.duty) - 1)]
        if I.pwm:
            st_, pr_, sq_ = I.pwm; dd = np.where(i >= st_, np.array(sq_)[((i - st_) // pr_) % len(sq_)], dd)
        duty[sl] = dd
        per[sl] = np.clip(np.round(CPU / (16 * _pitch(e, I, i, L)) - 1), 8, 2047)
    return per, vol, duty

def _tri_frames(evs, NF):
    per = np.full(NF, 2047, np.int32); on = np.zeros(NF, np.int32)
    evs = sorted(evs, key=lambda e: e['f0'])
    for k, e in enumerate(evs):
        f0 = e['f0']; nxt = evs[k+1]['f0'] if k + 1 < len(evs) else NF
        I = e['inst']; L = max(1, int(round((e['f1'] - f0) * e.get('gate', I.gate)))); L = min(L, nxt - f0, NF - f0)
        if L <= 0: continue
        i = np.arange(L); sl = slice(f0, f0 + L)
        per[sl] = np.clip(np.round(CPU / (32 * _pitch(e, I, i, L)) - 1), 2, 2047); on[sl] = 1
    return per, on

def _noi_frames(evs, NF):
    idx = np.zeros(NF, np.int32); vol = np.zeros(NF, np.int32); mode = np.zeros(NF, np.int32)
    evs = sorted(evs, key=lambda e: e['f0'])
    for k, e in enumerate(evs):
        f0 = e['f0']; nxt = evs[k+1]['f0'] if k + 1 < len(evs) else NF
        I = e['inst']; L = min(len(I.vol), nxt - f0, NF - f0)
        if L <= 0: continue
        i = np.arange(L); sl = slice(f0, f0 + L)
        vol[sl] = np.clip(np.round(np.array(I.vol[:L]) * e['v']), 0, 15)
        idx[sl] = np.array(I.per)[np.minimum(i, len(I.per) - 1)]; mode[sl] = I.mode
    return idx, vol, mode

# The triangle is a 16-step staircase, and the steps put two thin, steady whistles about five octaves above every bass
# note (its 31st and 33rd harmonics). Under a full band they pass for brightness; under a held note in a quiet tune, and
# on a phone speaker that cannot play the bass note itself, they are the loudest thing in the bass. The steps are
# rounded off before the mix: TRI_LP is (cutoff in Hz, filter order), and a tune can set its own as s.tri_lp.
TRI_LP = (1100, 2)
def synth(fr, hits, NF, tri_lp='default'):
    N = NF * SPF; out = np.empty(N, np.float32)
    if tri_lp == 'default': tri_lp = TRI_LP
    tsos = signal.butter(tri_lp[1], tri_lp[0] / (FS / 2), 'low', output='sos') if tri_lp else None
    tzi = signal.sosfilt_zi(tsos) * 15.0 if tri_lp else None
    dl = np.full(N, 64, np.uint8); hits = sorted(hits)
    for k, (f0, name) in enumerate(hits):
        s0 = f0 * SPF; s1 = hits[k+1][0] * SPF if k + 1 < len(hits) else N
        if s1 <= s0 or s0 >= N: continue
        seg = DSEG[name][:s1 - s0]; dl[s0:s0+len(seg)] = seg; dl[s0+len(seg):s1] = seg[-1]
    f1 = CPU / (16.0 * (fr['p1'][0] + 1.0)); f2 = CPU / (16.0 * (fr['p2'][0] + 1.0))
    ft = CPU / (32.0 * (fr['tri'][0] + 1.0)) * fr['tri'][1]; fn = CPU / NPER[fr['noi'][0]]
    ph = [0.0, 0.0, 0.0, 0.0]
    def acc(f, k, c0, c1):
        p = ph[k] + np.cumsum(np.repeat(f[c0:c1] / FS, SPF)); ph[k] = float(p[-1]) % 3047331.0; return p
    for c0 in range(0, NF, 600):
        c1 = min(NF, c0 + 600); a = c0 * SPF; b = c1 * SPF
        pul = np.zeros(b - a, np.float32)
        for k, key, f in ((0, 'p1', f1), (1, 'p2', f2)):
            per, vol, duty = fr[key]
            idx = (acc(f, k, c0, c1) * 8).astype(np.int64) & 7
            pul += DUTY[np.repeat(duty[c0:c1], SPF), idx] * np.repeat(vol[c0:c1], SPF).astype(np.float32)
        tri = TRIW[(acc(ft, 2, c0, c1) * 32).astype(np.int64) & 31]
        if tsos is not None: tri, tzi = signal.sosfilt(tsos, tri.astype(np.float64), zi=tzi); tri = np.maximum(tri, 0)
        p = acc(fn, 3, c0, c1).astype(np.int64); m = np.repeat(fr['noi'][2][c0:c1], SPF)
        nz = np.where(m > 0, L1[p % 93], L0[p % 32767]) * np.repeat(fr['noi'][1][c0:c1], SPF)
        po = 95.88 / (8128.0 / np.maximum(pul, 1e-6) + 100.0)
        tnd = tri / 8227.0 + nz / 12241.0 + dl[a:b] / 22638.0
        out[a:b] = po + 159.79 / (1.0 / np.maximum(tnd, 1e-9) + 100.0)
    y = signal.resample_poly(out, 1, OS).astype(np.float64)
    y -= np.mean(y[:2000])
    b_, a_ = signal.butter(1, 37 / (SR / 2), 'high'); y = signal.lfilter(b_, a_, y)
    b_, a_ = signal.butter(1, 14000 / (SR / 2), 'low'); y = signal.lfilter(b_, a_, y)
    return y

# ---------------- notation ----------------
_PC = {'c':0,'d':2,'e':4,'f':5,'g':7,'a':9,'b':11}
def N(s):
    s = s.strip().lower(); pc = _PC[s[0]]; i = 1
    while s[i] in '#b': pc += 1 if s[i] == '#' else -1; i += 1
    return 12 * (int(s[i:]) + 1) + pc
def seq(text, u=1.0):
    out = []; d = 1.0
    for tok in text.split():
        if tok == '|': continue
        if ':' in tok: p, ds = tok.split(':'); d = float(Fraction(ds))
        else: p = tok
        out.append((None if p == 'r' else N(p), d * u))
    return out

MAJ=[0,2,4,6,7,9,11]; DOR=[0,2,3,5,7,9,10]; MIX=[0,2,4,5,7,9,10]; LDOM=[0,2,4,6,7,9,10]; ALT=[0,1,3,4,6,8,10]
HW=[0,1,3,4,6,7,9,10]; WH=[0,2,3,5,6,8,9,11]; LOC2=[0,2,3,5,6,8,10]; MM=[0,2,3,5,7,9,11]; LAUG=[0,2,4,6,8,9,11]
MIXB6=[0,2,4,5,7,8,10]; SUS=[0,2,4,5,7,9,10]; PHR=[0,1,3,5,7,8,10]; WT=[0,2,4,6,8,10]
Q = {  # quality: (chord tones, scale, 3-note rootless voicing)
 '':([0,4,7],MAJ,[4,7,12]), 'maj7':([0,4,7,11],MAJ,[4,11,14]), 'maj9':([0,4,7,11],MAJ,[4,11,14]),
 'maj7#11':([0,4,7,11],MAJ,[4,11,18]), 'maj7#5':([0,4,8,11],LAUG,[4,8,11]), '6':([0,4,7,9],MAJ,[4,9,14]), '69':([0,4,7,9],MAJ,[4,9,14]),
 'm':([0,3,7],DOR,[3,7,12]), 'm7':([0,3,7,10],DOR,[3,10,14]), 'm9':([0,3,7,10],DOR,[3,10,14]), 'm11':([0,3,7,10],DOR,[5,10,15]),
 'm6':([0,3,7,9],DOR,[3,9,14]), 'm69':([0,3,7,9],DOR,[3,9,14]), 'mM7':([0,3,7,11],MM,[3,11,14]),
 'm7b5':([0,3,6,10],LOC2,[3,6,10]), 'dim7':([0,3,6,9],WH,[3,6,9]),
 '7':([0,4,7,10],MIX,[4,10,14]), '9':([0,4,7,10],MIX,[4,10,14]), '13':([0,4,7,10],MIX,[10,16,21]),
 '7b9':([0,4,7,10],HW,[4,10,13]), '7#9':([0,4,7,10],ALT,[4,10,15]), '7alt':([0,4,8,10],ALT,[4,10,15]),
 '7#11':([0,4,7,10],LDOM,[4,10,18]), '7b13':([0,4,7,10],MIXB6,[4,10,20]), '7#5':([0,4,8,10],WT,[4,8,10]),
 '7sus':([0,5,7,10],SUS,[5,10,14]), '9sus':([0,5,7,10],SUS,[5,10,14]), '13sus':([0,5,7,10],SUS,[5,10,14]),
 'sus':([0,5,7],SUS,[5,7,12]), 'susb9':([0,5,7,10],PHR,[1,5,10]),
}
PCN = {'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'F':5,'F#':6,'Gb':6,'G':7,'G#':8,'Ab':8,'A':9,'A#':10,'Bb':10,'B':11,'Cb':11}
NN = ['C','Db','D','Eb','E','F','F#','G','Ab','A','Bb','B']

class Ch:
    def __init__(s, t, d, root, q, bass): s.t=t; s.d=d; s.root=root; s.q=q; s.bass=bass
def chord(sym, tr=0, t=0.0, d=1.0):
    m = re.match(r'^([A-G][#b]?)([^/]*)(?:/([A-G][#b]?))?$', sym); q = m.group(2)
    assert q in Q, sym
    root = (PCN[m.group(1)] + tr) % 12
    return Ch(t, d, root, q, (PCN[m.group(3)] + tr) % 12 if m.group(3) else root)
class Prog:
    def __init__(s): s.c = []; s.end = 0.0; s._t = []; Prog.last = s
    def add(s, text, tr=0, u=1.0, rep=1):
        for _ in range(rep):
            d = 1.0
            for tok in text.split():
                if tok == '|': continue
                sym, ds = tok.split(':'); d = float(Fraction(ds))
                s.c.append(chord(sym, tr, s.end, d * u)); s.end += d * u
        s._t = [c.t for c in s.c]; return s
    def at(s, t):
        return s.c[max(0, min(bisect.bisect_right(s._t, t + 1e-6) - 1, len(s.c) - 1))]

# ---------------- song ----------------
class Song:
    LEADIN = 12
    def __init__(s, title, bpm):
        s.title = title; s.ev = {k: [] for k in ('p1','p2','tri','noi','dmc')}
        s.tm = [(0.0, float(bpm))]; s.sw = []; s.shift = 0.0; s._ok = False
    def tempo(s, b, bpm): s.tm.append((float(b), float(bpm))); s._ok = False
    def rit(s, b0, b1, bpm0, bpm1, n=8):
        for i in range(n): s.tempo(b0 + (b1 - b0) * i / n, bpm0 + (bpm1 - bpm0) * (i + 1) / n)
    def swing(s, b0, b1, r=0.62): s.sw.append((b0, b1, r))
    def _prep(s):
        s.tm.sort(); s._tb = [x[0] for x in s.tm]; s._bp = [x[1] for x in s.tm]; s._ts = [0.0]
        for i in range(1, len(s.tm)): s._ts.append(s._ts[-1] + (s._tb[i] - s._tb[i-1]) * 60 / s._bp[i-1])
        s._ok = True
    def sec(s, b):
        if not s._ok: s._prep()
        for b0, b1, r in s.sw:
            if b0 <= b < b1:
                x = b - b0; i = math.floor(x + 1e-9); f = max(0.0, x - i)
                f = f * 2 * r if f < 0.5 else r + (f - 0.5) * 2 * (1 - r)
                b = b0 + i + f; break
        i = max(0, bisect.bisect_right(s._tb, b) - 1)
        return s._ts[i] + (b - s._tb[i]) * 60 / s._bp[i]
    def add(s, ch, t, d, n=0, inst=None, v=1.0, **kw):
        pitched = ch in ('p1', 'p2', 'tri')
        e = dict(t=t, d=d, n=(n + s.shift if pitched else n), sh=s.shift, inst=inst, v=v); e.update(kw); s.ev[ch].append(e)
    def play(s, ch, t, sq, inst, tr=0, v=1.0, dyn=True, **kw):
        ps = [p for p, d in sq if p is not None]; lo = min(ps) if ps else 0; rg = max(1, max(ps) - lo) if ps else 1
        for p, d in sq:
            if p is not None:
                vv = v * (.9 + .18 * (p - lo) / rg + (.04 if d >= 1 else 0)) if dyn and len(ps) > 3 else v
                s.add(ch, t, d, p + tr, inst, vv, **kw)
            t += d
        return t
    def render(s, path):
        if not s._ok: s._prep()
        end = max(e['t'] + e['d'] for c in s.ev.values() for e in c)
        NF = int(s.sec(end) * 60) + s.LEADIN + 80
        for c in s.ev.values():
            for e in c:
                e['f0'] = int(round(s.sec(e['t']) * 60)) + s.LEADIN
                e['f1'] = max(e['f0'] + 1, int(round(s.sec(e['t'] + e['d']) * 60)) + s.LEADIN)
        fr = {'p1': _pulse_frames(s.ev['p1'], NF), 'p2': _pulse_frames(s.ev['p2'], NF),
              'tri': _tri_frames(s.ev['tri'], NF), 'noi': _noi_frames(s.ev['noi'], NF)}
        hits = [(e['f0'], e['n']) for e in s.ev['dmc']]
        y = synth(fr, hits, NF, getattr(s, 'tri_lp', 'default'))
        peak = np.max(np.abs(y)); rms = np.sqrt(np.mean(y ** 2))
        y *= min(0.17 / rms, 0.97 / peak)
        with wave.open(path, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())
        s.viz = (fr, hits, NF)
        return len(y) / SR, fr

# ---------------- arranging helpers ----------------
def lint(s, P, ch, t0, t1, mind=.75, tag=''):
    bad = 0
    for e in s.ev[ch]:
        if t0 - 1e-6 <= e['t'] < t1 - 1e-6 and e['d'] >= mind - 1e-6:
            c = P.at(e['t']); pc = int(round(e['n'] - e['sh'])); iv = (pc - c.root) % 12
            T, S, _ = Q[c.q]; ok = set(S) | set(T)
            if 4 in T and 5 in S: ok.discard(5)
            if iv not in ok:
                bad += 1; print(f"  lint[{tag}] beat {e['t']-t0:6.2f}: {NN[pc%12]} over {NN[c.root]}{c.q} (iv {iv})")
    return bad

def voice(c, prev=None, lo=55, hi=76):
    pcs = [(c.root + iv) % 12 for iv in Q[c.q][2]]
    tgt = prev if prev is not None else (lo + hi) / 2 - 2; best = None
    for r in range(len(pcs)):
        rot = pcs[r:] + pcs[:r]
        for base in (lo - 12, lo, lo + 12):
            n = [base + ((rot[0] - base) % 12)]
            for p in rot[1:]: n.append(n[-1] + ((p - n[-1]) % 12 or 12))
            pen = 0 if (n[0] >= lo - 3 and n[-1] <= hi + 3) else 20
            sc = abs(sum(n) / len(n) - tgt) + pen + (2 if n[-1] - n[0] > 14 else 0)
            if best is None or sc < best[0]: best = (sc, n)
    return best[1]

def comp(s, ch, P, t0, t1, bar, hits, inst, v=1.0, ant=0.0, lo=55, hi=76, spd=None):
    prev = None; t = t0
    while t < t1 - 1e-6:
        for off, d in hits:
            tt = t + off
            if tt >= t1 - 1e-6: break
            n = voice(P.at(tt + ant), prev, lo, hi); prev = sum(n) / len(n)
            s.add(ch, tt, d, n[0], inst, v, arp=[x - n[0] for x in n], arpspd=spd)
        t += bar

def pad(s, ch, P, t0, t1, inst, v=1.0, lo=55, hi=76, spd=2, **kw):
    prev = None
    for c in P.c:
        a = max(c.t, t0); b = min(c.t + c.d, t1)
        if b - a > 1e-6:
            n = voice(c, prev, lo, hi); prev = sum(n) / len(n)
            s.add(ch, a, b - a, n[0], inst, v, arp=[x - n[0] for x in n], arpspd=spd, **kw)

def arps(s, ch, P, t0, t1, step, inst, pat=(0,1,2,3,2,1), lo=57, v=1.0, span=17):
    k = 0; t = t0
    while t < t1 - 1e-6:
        c = P.at(t)
        pcs = set((c.root + iv) % 12 for iv in Q[c.q][0]) | set((c.root + iv) % 12 for iv in Q[c.q][2])
        pool = [n for n in range(lo, lo + span + 1) if n % 12 in pcs]
        s.add(ch, t, step, pool[pat[k % len(pat)] % len(pool)], inst, v); k += 1; t += step

def bassline(s, P, t0, t1, bar, pat, inst, lo=33, v=1.0, ch='tri'):
    t = t0; last = -1e9
    while t < t1 - 1e-6:
        for off, d, deg in pat:
            tt = t + off
            if tt >= t1 - 1e-6: break
            c = P.at(tt); T = Q[c.q][0]
            base = lo + ((c.bass - lo) % 12); rb = lo + ((c.root - lo) % 12)
            new = c.t > last + 1e-6
            if deg == 'x': deg = 'R' if new else '5'
            if deg == 'y': deg = 'R' if new else '8'
            if deg == 'R': n = base
            elif deg == '8': n = base + 12
            elif deg == '5': n = rb + (T[2] if len(T) > 2 else 7)
            elif deg == '3': n = rb + T[1]
            elif deg == '7': n = rb + (T[3] if len(T) > 3 else 10)
            else:
                nx = P.at(tt + d + 1e-3)
                if nx is c: n = rb + 7
                else:
                    nb = lo + ((nx.bass - lo) % 12); n = nb - 1 if nb - 1 >= lo - 1 else nb + 1
            if n > lo + 17: n -= 12
            s.add(ch, tt, d, n, inst, v); last = tt
        t += bar

def walk(s, P, t0, t1, inst, lo=33, hi=55, seed=0, step=1.0, v=1.0, ch='tri'):
    rng = random.Random(seed); cur = None; dirn = 1; t = t0; pc_ = None
    near = lambda pc, ref: min([n for n in range(lo, hi + 1) if n % 12 == pc % 12], key=lambda n: abs(n - ref) + (0.5 if n == ref else 0))
    while t < t1 - 1e-6:
        c = P.at(t); nx = P.at(t + step)
        if cur is None: n = near(c.bass, (lo + hi) // 2 - 4)
        elif c is not pc_: n = near(c.bass, cur)
        elif nx is not c:
            tg = near(nx.bass, cur); a = tg + 1 if cur > tg else tg - 1; b = tg - 1 if cur > tg else tg + 1
            n = a if rng.random() < 0.75 else b
            if n == cur: n = b if n == a else a
            n = max(lo - 1, min(hi + 1, n))
        else:
            tones = [(c.root + iv) % 12 for iv in Q[c.q][0]]; scale = [(c.root + iv) % 12 for iv in Q[c.q][1]]
            cands = [m for m in range(max(lo, cur - 5), min(hi, cur + 5) + 1) if m != cur and (m % 12 in tones or (m % 12 in scale and abs(m - cur) <= 2))]
            n = min(cands, key=lambda m: (0 if (m - cur) * dirn > 0 else 2) + (0 if m % 12 in tones else .7) + abs(m - cur) * .15 + rng.random() * .8)
        if n >= hi - 2: dirn = -1
        elif n <= lo + 2: dirn = 1
        elif rng.random() < 0.12: dirn = -dirn
        s.add(ch, t, step, n, inst, v); cur = n; pc_ = c; t += step

def harm(s, src, dst, P, t0, t1, inst, v=.7, ivs=(3,4,8,9,5,7), fixed=None):
    keep = s.shift
    for e in list(s.ev[src]):
        if t0 - 1e-6 <= e['t'] < t1 - 1e-6:
            n0 = int(round(e['n'] - e['sh']))
            if fixed is not None: n = n0 + fixed
            else:
                c = P.at(e['t']); tn = set((c.root + x) % 12 for x in Q[c.q][0]); sc = set((c.root + x) % 12 for x in Q[c.q][1])
                n = min((n0 - iv for iv in ivs), key=lambda m: (0 if m % 12 in tn else 1 if m % 12 in sc else 3) + ivs.index(n0 - m) * .3)
            s.shift = e['sh']; s.add(dst, e['t'], e['d'], n, inst, e['v'] * v)
    s.shift = keep

def echo(s, src, dst, t0, t1, delay, inst, v=.45, tr=0):
    keep = s.shift
    for e in list(s.ev[src]):
        if t0 - 1e-6 <= e['t'] < t1 - 1e-6:
            s.shift = e['sh']; s.add(dst, e['t'] + delay, e['d'], e['n'] - e['sh'] + tr, inst, e['v'] * v)
    s.shift = keep

def drums(s, t0, bars, bar, noi=None, dmc=None, v=1.0):
    for b in range(bars):
        for ch, pats in (('noi', noi), ('dmc', dmc)):
            if not pats: continue
            p = (pats if isinstance(pats, str) else pats[b % len(pats)]).replace(' ', ''); st = bar / len(p)
            for i, x in enumerate(p):
                if x == '.': continue
                if ch == 'noi': s.add('noi', t0 + b * bar + i * st, st, 0, NK[x], v)
                else: s.add('dmc', t0 + b * bar + i * st, st, x)
    return t0 + bars * bar

CELLS = [(0,1,2,4),(4,2,1,0),(0,2,4,6),(2,4,6,8),(7,6,4,2),(4,6,7,9),(2,1,0,-1),(6,4,2,0),(1,2,4,6)]
def solo(s, ch, P, t0, t1, inst, grid=.5, lo=64, hi=88, seed=1, v=1.0, mask=(1,0), cells=.35, slip=0.0, pl=(6,16), gap=(1,3)):
    """Line generator: chord tones on strong slots, scale/chromatic approach tones on weak slots,
    plus 4-note 'digital pattern' cells (1235, 3579, 8753...) of the kind used on fast-moving changes."""
    rng = random.Random(seed); ns = int(round((t1 - t0) / grid)); i = 0
    cur = (lo + hi) // 2 + rng.randint(-3, 3); dirn = rng.choice((-1, 1)); notes = []
    def pick(c, cur, dirn):
        tn = set((c.root + x) % 12 for x in Q[c.q][0]) | set((c.root + x) % 12 for x in Q[c.q][2])
        opts = [n for n in range(max(lo, cur - 7), min(hi, cur + 7) + 1) if n % 12 in tn and n != cur]
        if not opts: return cur
        return min(opts, key=lambda n: (0 if (n - cur) * dirn > 0 else 1.6) + abs(abs(n - cur) - 3) * .35 + rng.random() * .9)
    while i < ns:
        plen = rng.randint(*pl); j = 0; target = None
        while j < plen and i < ns:
            t = t0 + i * grid; c = P.at(t); S = Q[c.q][1]; sc = [(c.root + x) % 12 for x in S]
            strong = mask[i % len(mask)]; left = int(round((c.t + c.d - t) / grid))
            if cur >= hi - 4: dirn = -1
            elif cur <= lo + 4: dirn = 1
            elif strong and rng.random() < .15: dirn = -dirn
            if strong and left >= 4 and i + 4 <= ns and len(S) == 7 and rng.random() < cells:
                cell = rng.choice(CELLS); rootp = cur - ((cur - c.root) % 12); cand = []
                for b in (rootp - 12, rootp, rootp + 12):
                    q_ = [b + 12 * (k // 7) + S[k % 7] for k in cell]
                    if min(q_) >= lo and max(q_) <= hi: cand.append((q_[0] == cur, abs(q_[0] - cur), q_))
                if cand:
                    q_ = min(cand)[2]
                    if rng.random() < slip: q_ = [x + rng.choice((-1, 1)) for x in q_] if False else [x + 1 for x in q_]
                    for x in q_: notes.append([i, x, 1, mask[i % len(mask)]]); i += 1; j += 1
                    cur = q_[-1]; dirn = 1 if q_[-1] > q_[0] else -1; target = None; continue
            if strong:
                n = target if target is not None else pick(c, cur, dirn); target = None
            else:
                T_ = pick(P.at(t + grid), cur, dirn); side = 1 if T_ < cur else -1; n = None
                for a in (T_ + side, T_ + 2 * side, T_ - side, T_ - 2 * side):
                    if a != cur and lo <= a <= hi and a % 12 in sc: n = a; break
                if n is None: n = T_ + side if T_ + side != cur else T_ - side
                target = T_ if mask[(i + 1) % len(mask)] else None
            notes.append([i, n, 1, strong]); cur = n; i += 1; j += 1
        if notes and i < ns:
            ext = rng.randint(1, 2); notes[-1][2] += ext; i += ext + rng.randint(*gap)
    for sl, p, l, st in notes:
        if sl < ns: s.add(ch, t0 + sl * grid, min(l, ns - sl) * grid, p, inst, v * (.88 if st else 1.0))

def fin(s, t, sym, d=6, top=None, tr=0, crash=True):
    c = chord(sym, tr); n = voice(c, None, 55, 76)
    s.add('p2', t, d, n[0], FIN, 1, arp=[x - n[0] for x in n], arpspd=2)
    s.add('tri', t, d, 33 + ((c.bass - 33) % 12), TL)
    if top: s.add('p1', t, d, top, FIN, 1.0)
    if crash: s.add('noi', t, 1, 0, NK['c']); s.add('dmc', t, 1, 'k')
    return t + d

# ---------------- hand-written solo lines ----------------
TENOR = Inst(vol=[8,11,12,11,10,10,9], duty=[1,1,1,2], rel=[.5,.25], gate=.8, vib=(18,.22,5.8))
SOPR  = Inst(vol=[9,12,11,10,10], duty=[0,0,1], rel=[.4,.2], gate=.8, vib=(16,.2,6.2))
ALTO  = Inst(vol=[8,11,10,10,9], duty=[2], rel=[.5,.25], gate=.8, vib=(18,.2,5.5))
MAJI = {1:0, 2:2, 3:4, 4:5, 5:7, 6:9, 7:11}
def fdeg(c, d):
    """Functional degree of a chord: 3 = its third, 7 = its seventh, 2/4/6 = its own 9th/11th/13th."""
    T, S, _ = Q[c.q]
    if d == 1: return 0
    if d == 3: return T[1]
    if d == 5: return T[2] if len(T) > 2 else 7
    if d == 7:
        if c.q == 'dim7': return 9
        if len(T) > 3 and T[3] != 9: return T[3]
        return 11 if 11 in S else 10
    if d == 2: return 1 if (1 in S and 2 not in S) else 2
    if d == 4:
        if 4 in T: return 6 if 6 in S else 5
        return 5 if 5 in S else 6
    return 9 if 9 in S else 8
_TOK = re.compile(r'^([\^v]*)([<>]|[b#n]*[1-7])([!?.%/~tg-]*)$')
def lick(s, ch, P, t0, text, inst, v=1.0, lo=60, hi=93, bar=None, bop=False, tag='', show=False):
    """A written phrase. Tokens: degree relative to the current chord (b/#/n = explicit alteration),
    ^ / v = force above / below the previous note, @c5 = register anchor, r = rest, :dur in beats.
    Flags: ! accent, ? ghost, . staccato, / scoop, g grace, % fall, t trill, ~ anticipate next chord."""
    items = []; d = 1.0; t = t0
    for raw in text.split():
        if raw == '|':
            if bar and abs((t - t0) / bar - round((t - t0) / bar)) > 1e-6: print(f"  lick[{tag}] barline off at beat {t-t0:.3f}")
            continue
        if raw[0] == '@': items.append(('a', N(raw[1:]))); continue
        if ':' in raw: head, ds = raw.rsplit(':', 1); d = float(Fraction(ds))
        else: head = raw
        if head == 'r': items.append(('r', t, d)); t += d; continue
        m = _TOK.match(head); assert m, raw
        items.append(('n', t, d, m.group(1), m.group(2), m.group(3))); t += d
    def res(it, prev):
        _, tt, dd, oc, spec, fl = it
        c = P.at(tt + dd if '~' in fl else tt); deg = int(spec[-1]); acc = spec[:-1]
        iv = fdeg(c, deg) if not acc else MAJI[deg] + acc.count('#') - acc.count('b')
        pc = (c.root + iv) % 12
        if '^' in oc: return prev + 1 + ((pc - prev - 1) % 12) + 12 * (oc.count('^') - 1)
        if 'v' in oc: return prev - 1 - ((prev - 1 - pc) % 12) - 12 * (oc.count('v') - 1)
        up = prev + ((pc - prev) % 12); return up if up - prev <= 6 else up - 12
    prev = 72; out = []
    for k, it in enumerate(items):
        if it[0] == 'a': prev = it[1]; continue
        if it[0] == 'r': continue
        _, tt, dd, oc, spec, fl = it
        if spec in '<>':
            tg = next(x for x in items[k+1:] if x[0] == 'n' and x[4] not in '<>'); p = res(tg, prev) + (-1 if spec == '<' else 1)
        else: p = res(it, prev)
        if p > hi or p < lo:
            print(f"  lick[{tag}] range: {p} at beat {tt-t0:.2f}")
            while p > hi: p -= 12
            while p < lo: p += 12
        nxt = items[k+1] if k + 1 < len(items) else None
        vv = v * (1.18 if '!' in fl else .55 if '?' in fl else 1.0)
        if bop and dd <= .5 + 1e-6: vv *= 1.07 if abs((tt % 1) - .5) < 1e-6 else .93
        kw = {}
        if '.' in fl: kw['gate'] = .45
        elif nxt and nxt[0] == 'n' and dd <= 1.0: kw['gate'] = 1.0
        if '/' in fl: kw['bend'] = (-1.0, 6)
        if 'g' in fl: kw['bend'] = (-1.0, 3)
        if '%' in fl: kw['rise'] = (-4.0, 12)
        if 't' in fl:
            c = P.at(tt); sc = set((c.root + x) % 12 for x in Q[c.q][1]); x = 1 if (p + 1) % 12 in sc else 2
            kw['arp'] = [0, 0, 0, x, x, x]
        cc = P.at(tt); kw['lk'] = (tag, spec, fl, cc.root, cc.q)
        s.add(ch, tt, dd, p, inst, vv, **kw); out.append((tt, p, dd)); prev = p
        if ('!' in fl and dd >= 1) or 't' in fl or '%' in fl: s.mark(tt + dd, 'l', 'r' if ch == 'p1' else 'd', ('t' if 't' in fl else '%' if '%' in fl else '!', p, tt))
    lint(s, P, ch, t0, t, tag=tag + ' solo')
    if show:
        line = []; b = -1
        for tt, p, dd in out:
            nb = int((tt - t0) / bar + 1e-6) if bar else 0
            if nb != b: line.append(f"\n   {nb+1:2d}|"); b = nb
            line.append(f"{NN[p%12]}{p//12-1}" + ("" if dd <= .5 else "_" if dd < 1.5 else "__"))
        print(f"  [{tag}]" + " ".join(line))
    return t


# ---------------- second pass: livelier tone, melody-aware voicings, a rhythm section that varies ----------------
# No pulse-width wobble on held notes. Flipping between the 50% and 25% shapes switches the wave's second harmonic, the
# octave, on and off, and at a slow tempo that is heard as a separate high note pinging off the beat inside the melody.
# (It was: LEAD every 9 frames, LEADB every 10, SOFT every 12, FIN every 6.)

def sounding(s, ch, t0, t1):
    return [int(round(e['n'] - e['sh'])) % 12 for e in s.ev[ch] if e['t'] < t1 - 1e-6 and e['t'] + e['d'] > t0 + 1e-6]

def voice(c, prev=None, lo=55, hi=76, mel=()):
    """Rootless voicing. Any chord tone a semitone under the melody (a minor ninth) is moved down a whole step."""
    pcs = []
    for iv in Q[c.q][2]:
        p = (c.root + iv) % 12
        if any((m - p) % 12 == 1 for m in mel): p = (p - 2) % 12
        if p not in pcs: pcs.append(p)
    tgt = prev if prev is not None else (lo + hi) / 2 - 2; best = None
    for r in range(len(pcs)):
        rot = pcs[r:] + pcs[:r]
        for base in (lo - 12, lo, lo + 12):
            n = [base + ((rot[0] - base) % 12)]
            for p in rot[1:]: n.append(n[-1] + ((p - n[-1]) % 12 or 12))
            pen = 0 if (n[0] >= lo - 3 and n[-1] <= hi + 3) else 20
            sc = abs(sum(n) / len(n) - tgt) + pen + (2 if n[-1] - n[0] > 14 else 0)
            if best is None or sc < best[0]: best = (sc, n)
    return best[1]

def comp(s, ch, P, t0, t1, bar, hits, inst, v=1.0, ant=0.0, lo=55, hi=76, spd=None, mel='p1'):
    """Chord stabs. `hits` may be a list of rhythm cells; one is picked per bar, never the same twice running."""
    var = bool(hits) and isinstance(hits[0], list); rng = random.Random(int(t0 * 13) + 5); prev = None; t = t0; last = -1
    if mel == ch: mel = 'p2' if ch == 'p1' else None
    while t < t1 - 1e-6:
        if var:
            k = 0 if last < 0 else rng.randrange(len(hits))
            if k == last: k = (k + 1) % len(hits)
            last = k; hh = hits[k]
        else: hh = hits
        for off, d in hh:
            tt = t + off
            if tt >= t1 - 1e-6: break
            m = sounding(s, mel, tt, tt + max(d, .5)) if mel else ()
            n = voice(P.at(tt + ant), prev, lo, hi, m); prev = sum(n) / len(n)
            s.add(ch, tt, d, n[0], inst, v, arp=[x - n[0] for x in n], arpspd=spd)
        t += bar

def pad(s, ch, P, t0, t1, inst, v=1.0, lo=55, hi=76, spd=2, mel='p1', **kw):
    prev = None
    for c in P.c:
        a = max(c.t, t0); b = min(c.t + c.d, t1)
        if b - a > 1e-6:
            n = voice(c, prev, lo, hi, sounding(s, mel, a, b) if mel else ()); prev = sum(n) / len(n)
            s.add(ch, a, b - a, n[0], inst, v, arp=[x - n[0] for x in n], arpspd=spd, **kw)

def arps(s, ch, P, t0, t1, step, inst, pat=(0,1,2,3,2,1), lo=57, v=1.0, span=11, mel='p1'):
    # the notes come from less than one octave, so the figure can never jump to the octave of its own low note
    k = 0; t = t0
    while t < t1 - 1e-6:
        c = P.at(t); m = sounding(s, mel, t, t + step) if mel and mel != ch else ()
        pcs = set((c.root + iv) % 12 for iv in Q[c.q][0]) | set((c.root + iv) % 12 for iv in Q[c.q][2])
        ok = set(p for p in pcs if not any((mm - p) % 12 == 1 for mm in m)) or pcs
        pool = [n for n in range(lo, lo + span + 1) if n % 12 in ok]
        s.add(ch, t, step, pool[pat[k % len(pat)] % len(pool)], inst, v); k += 1; t += step

def bassline(s, P, t0, t1, bar, pat, inst, lo=33, v=1.0, ch='tri'):
    """`pat` may be a list of patterns, cycled bar by bar."""
    pats = pat if (pat and isinstance(pat[0], list)) else [pat]
    t = t0; last = -1e9; b = 0
    while t < t1 - 1e-6:
        for off, d, deg in pats[b % len(pats)]:
            tt = t + off
            if tt >= t1 - 1e-6: break
            c = P.at(tt); T = Q[c.q][0]
            base = lo + ((c.bass - lo) % 12); rb = lo + ((c.root - lo) % 12)
            new = c.t > last + 1e-6
            if deg == 'x': deg = 'R' if new else '5'
            if deg == 'y': deg = 'R' if new else '8'
            if deg == 'R': n = base
            elif deg == '8': n = base + 12
            elif deg == '5': n = rb + (T[2] if len(T) > 2 else 7)
            elif deg == '3': n = rb + T[1]
            elif deg == '7': n = rb + (T[3] if len(T) > 3 else 10)
            else:
                nx = P.at(tt + d + 1e-3)
                if nx is c: n = rb + 7
                else:
                    nb = lo + ((nx.bass - lo) % 12); n = nb - 1 if nb - 1 >= lo - 1 else nb + 1
            if n > lo + 17: n -= 12
            s.add(ch, tt, d, n, inst, v); last = tt
        t += bar; b += 1

def drums(s, t0, bars, bar, noi=None, dmc=None, v=1.0, fill=None):
    """fill = dict(every=4, noi=[...], dmc=[...]) swaps in a fill on the last bar of every group."""
    for b in range(bars):
        fl = fill and (b + 1) % fill['every'] == 0
        for ch, pats in (('noi', fill['noi'] if fl else noi), ('dmc', fill['dmc'] if fl else dmc)):
            if not pats: continue
            idx = (b // fill['every']) if fl else b
            p = (pats if isinstance(pats, str) else pats[idx % len(pats)]).replace(' ', ''); st = bar / len(p)
            for i, x in enumerate(p):
                if x == '.': continue
                if ch == 'noi': s.add('noi', t0 + b * bar + i * st, st, 0, NK[x], v, bar=bar)
                else: s.add('dmc', t0 + b * bar + i * st, st, x, bar=bar)
    return t0 + bars * bar

def harm(s, src, dst, P, t0, t1, inst, v=.7, ivs=(3,4,8,9,5,7), fixed=None):
    """Second voice under the melody. A fixed interval is nudged a semitone when it would leave the chord's scale."""
    keep = s.shift
    for e in list(s.ev[src]):
        if t0 - 1e-6 <= e['t'] < t1 - 1e-6:
            n0 = int(round(e['n'] - e['sh'])); c = P.at(e['t'])
            tn = set((c.root + x) % 12 for x in Q[c.q][0]); sc = set((c.root + x) % 12 for x in Q[c.q][1]) | tn
            if fixed is not None:
                n = n0 + fixed
                if n % 12 not in sc: n = n - 1 if (n - 1) % 12 in sc else n + 1
            else:
                n = min((n0 - iv for iv in ivs), key=lambda m: (0 if m % 12 in tn else 1 if m % 12 in sc else 3) + ivs.index(n0 - m) * .3)
            s.shift = e['sh']; s.add(dst, e['t'], e['d'], n, inst, e['v'] * v)
    s.shift = keep

def viz_data(s):
    """20 Hz activity of each sound channel, for the page's live meters and band animation."""
    (fr, hits, NF) = s.viz; H = '0123456789abcdef'; out = {k: [] for k in ('p1', 'p2', 'tri', 'noi', 'dmc')}
    hit = {}
    for f0, name in hits: hit[f0 // 3] = {'k': '1', 'n': '2'}.get(name, '3')
    tp, ton = fr['tri']
    for k in range(0, NF // 3):
        a = k * 3; b = a + 3
        out['p1'].append(H[int(fr['p1'][1][a:b].max())]); out['p2'].append(H[int(fr['p2'][1][a:b].max())])
        on = ton[a:b].max() > 0
        onset = any(ton[f] and (f == 0 or not ton[f-1] or tp[f] != tp[f-1]) for f in range(a, b))
        out['tri'].append('2' if onset else '1' if on else '0')
        out['noi'].append(H[int(fr['noi'][1][a:b].max())]); out['dmc'].append(hit.get(k, '0'))
    res = {k: ''.join(v) for k, v in out.items()}
    import cues; res['cues'] = cues.export(s)
    return res


def _mark(s, b, k, who=None, det=None):
    if not hasattr(s, 'marks'): s.marks = []
    s.marks.append((b, k, who or ('r' if k == 's' else 'b'), det))
Song.mark = _mark
_fin0 = fin
def fin(s, t, *a, **k):
    s.mark(t + 1.0, 'e'); return _fin0(s, t, *a, **k)
