from chip import *
import os
SHOW = bool(os.environ.get('SHOW'))

def bars(text): return [b.strip() for b in text.split('|') if b.strip()]

# 6 ---------------------------------------------------------------- We Three Kings, modal jazz waltz
def t06():
    s = Song("Desert Caravan (We Three Kings)", 176); P = Prog()
    V = ("b4:2 a4:1 | g4:2 e4:1 | f#4:1 g4 f#4 | e4:3 | b4:2 a4:1 | g4:2 e4:1 | f#4:1 g4 f#4 | e4:3 | "
         "g4:2 g4:1 | a4:2 a4:1 | b4:2 b4:1 | d5:1 c5 b4 | a4:1 b4 a4 | g4:2 f#4:1 | e4:3 | r:3")
    C = ("f#4:3 | a4:3 | g4:2 g4:1 | g4:2 d4:1 | g4:2 e4:1 | g4:3 | g4:2 g4:1 | g4:2 d4:1 | g4:2 e4:1 | g4:3 | "
         "g4:2 g4:1 | a4:2 b4:1 | c5:2 b4:1 | a4:2 b4:1 | g4:2 g4:1 | g4:2 d4:1 | g4:2 e4:1 | g4:3")
    cV = ("Em9:3 Em9:3 Cmaj7#11:3 B7sus:3 Em9:3 A13:3 Cmaj7#11:3 B7sus:3 "
          "Gmaj7:3 D7sus:3 Em7:3 Cmaj7:3 Am9:3 B7b13:3 Em9:3 Em9:3")
    cC = ("D7:3 D7sus:3 Gmaj7:3 Ebmaj7:3 Cmaj7:3 Bb69:3 Gmaj7:3 Bbmaj7:3 Am7:3 Abmaj7:3 "
          "Em7:3 F#m7b5:3 Fmaj7#11:3 E7sus:3 Am9:3 D7sus:3 Cmaj7:3 Gmaj7:3")
    W2 = [(0,2,'R'),(2,1,'5'),(3,1,'R'),(4,1,'5'),(5,1,'a')]
    cV2 = ("Cmaj7#11:3 Am9:3 Gmaj7:3 F#7alt:3 Fmaj7#11:3 Em9:3 Em9:3 A7sus:3 "
           "Dm11:3 G13:3 Cmaj7:3 F#m7b5:3 Fmaj7#11:3 B7b13:3 Em9:3 Em9:3")
    def rhy(t0, nb, walking=False, cmp=True, seed=1, hemi=False, ride43=False):
        if walking: walk(s, P, t0, t0+nb*3, TB, seed=seed)
        elif hemi: bassline(s, P, t0, t0+nb*3, 3, [(0,1.5,'R'),(1.5,1.5,'5')], TB)       # two against three
        else: bassline(s, P, t0, t0+nb*3, 6, W2, TB)
        if cmp: comp(s, 'p2', P, t0, t0+nb*3, 6, [[(0,.9),(2,.6),(4,.6),(5.5,.5)], [(1,.6),(2.5,.5),(3,.9)], [(0,.6),(1.5,.6),(4,.9)], [(2,.9),(3.5,.5),(5,.6)]], COMP, ant=.3)
        drums(s, t0, nb, 3, noi=["r..r..r..r.."] if ride43 else ["r.hrh.","r.h.hr","r.hrhr","r.h.h."], dmc=["k.....","...n..","k.....","....n.","k....n","......","k.n...","....n."])
    # intro vamp
    P.add("Em9:3 F#m7/E:3", rep=4); rhy(0, 8)
    s.play('p1', 12, seq("b5:3 a5:3 b5:2 e5:1"), SOFT, v=.8); t = 24
    # head
    P.add(cV); P.add(cC); x = s.play('p1', t, seq(V + " | " + C), LEADB, tr=12)
    lint(s, P, 'p1', t, x, tag='kings'); rhy(t, 16); rhy(t+48, 18, hemi=True); s.mark(t+48+7, 'l'); t = x
    # solo: dorian vamp with side-slipping, then the major side of the vamp
    P.add("Em9:3 F#m7/E:3", rep=8); P.add("Emaj7:3 F#/E:3", rep=4)
    K1 = ("@b5 5:2 7:.5 ^1:.5 | 5:1.5 3:1.5 | 5:1.5 r:1.5 | r:2 3:1/3 4 5 | ^3:1 2:.5 1:.5 7:1 | 5:.5 4 3:2 | "
          "r:.5 1:.5 2 3 5 7 | ^1:1 7:.5 5 4 3 | n3:.5 #4 b6 n7:1.5 | 7:1 r:.5 5:.5 4 3 | "
          "@e5 1:1/3 4 7 5 ^1 4 3!:1 | 1:2 7:.5 5:.5 | 4:.5 3 1 7 5 7 | 3:1.5 r:1.5 | r:1 5:.5 7 ^1 3 | 4:.5 5 7 ^1%:1.5 | "
          "@g#5 r:1 3/:2 | ^5:.5 3 1:1 r:1 | ^7:1.5 5:.5 3 5 | 1:2 r:.5 3:.5 | 5:.5 7 ^2 ^3:1.5 | 1:.5 5 3 1 3 5 | 7:2 5:1 | 5:1.5 r:1.5 |")
    lick(s, 'p1', P, t, K1, SOPR, bar=3, bop=True, tag='kings', show=SHOW)
    rhy(t, 16, walking=True, seed=4); rhy(t+48, 8, walking=True, seed=6, ride43=True); drums(s, t+69, 1, 3, noi="r.s.ss", dmc="k.ntuu"); t += 72; s.mark(t, 's')
    # head out: verse harmonised, chorus full band
    P.add(cV2); P.add(cC); x = s.play('p1', t, seq(V + " | " + C), LEADB, tr=12); lint(s, P, 'p1', t, x, tag='kings out')
    harm(s, 'p1', 'p2', P, t, t+48, HARM, v=.65); rhy(t, 16, cmp=False); rhy(t+48, 18, hemi=True); t = x
    P.add("Em9:3 F#m7/E:3", rep=4); rhy(t, 8)
    s.play('p1', t, seq("b5:3 a5:3 b5:2 e5:1 | r:3 | b5:3 a5:3 f#5:3"), SOFT, v=.8); t += 24
    fin(s, t, "Emaj7#11", d=6, top=N('b5'))   # the minor waltz ends bright
    s.swing(0, t, .62)
    return s

# 7 ---------------------------------------------------------------- Sugar Plum Fairy, 5/8, octatonic key cycle
def t07():
    s = Song("Candy Castle (Dance of the Sugar Plum Fairy)", 120); P = Prog(); E = .5; B = 2.5
    T1 = "g5:1 e5:1 g5:3 | f#5:1 d#5:1 e5:3 | d5:.5 d5:.5 d5:1 c#5:.5 c#5:.5 c#5:1 r:1 | c5:.5 c5:.5 c5:1 b4:1 e5:1 c5:1 | e5:1 b4:4"
    T2 = "g5:1 e5:1 g5:3 | f#5:1 d#5:1 e5:3 | e5:.5 e5:.5 e5:1 f#5:.5 f#5:.5 f#5:1 r:1 | g5:.5 g5:.5 g5:1 a5:1 f#5:1 d#5:1 | e5:5"
    c1 = "Em69:5 B7b9:2 Em69:3 Em9:2 A13:3 Am9:2 F#m7b5:3 Em69:1 F7#11:4"   # last bar: tritone substitute, the tune sitting on its #11
    c2 = "Em69:5 B7b9:2 Em69:3 C#m7b5:2 F#7#11:3 Em9:2 B7#9:3 Em69:5"
    P5 = [(0,1,'R'),(1,.5,'x'),(1.5,.5,'8'),(2,.5,'5')]
    RUN = "b5:.25 a5 g#5 f#5 f5 d#5 d5 c5"
    def rhy(t0, nb, stab=True, poly=False):
        P5b = [(0,1,'R'),(1,.5,'x'),(1.5,1,'5')]
        if poly:
            for k in range(12):
                tt = t0 + k; c = P.at(tt); T = Q[c.q][0]
                n = 33 + ((c.bass - 33) % 12) if k % 2 == 0 else 33 + ((c.root - 33) % 12) + (T[2] if len(T) > 2 else 7)
                s.add('tri', tt, 1.5 if k == 11 else 1, n - 12 if n > 50 else n, TS)
        else: bassline(s, P, t0, t0+nb*B, B, [P5, P5, P5b, P5], TS)
        if stab: comp(s, 'p2', P, t0, t0+nb*B, B, [[(0,.4),(1.5,.4)], [(.5,.4),(1.5,.4),(2,.4)], [(0,.4),(1,.4)], [(.5,.4),(2,.4)]], STAB, v=.8)   # stabs pushed off the beat
        drums(s, t0, nb, B, noi=["x.x.x","x.xxx","x.x.h","xxx.x"], dmc=["k.n..","k.n.k","k.n..","k.nk."],
              fill=dict(every=5, noi=["x.sss"], dmc=["k.ntu"]))
    P.add("Em69:5 Em69:5 Cmaj7#11:5 F7#11:5", u=E); rhy(0, 4); t = 4*B
    # theme
    P.add(c1, u=E); P.add(c2, u=E); x = s.play('p1', t, seq(T1 + " | " + T2, E), BELL)
    lint(s, P, 'p1', t, x, mind=.5, tag='sugar'); rhy(t, 10); t = x
    # theme through the diminished axis: E, G, B-flat, C-sharp minor
    for key in (0, 3, 6, 9):
        P.add(c1, tr=key, u=E); s.play('p1', t, seq(T1, E), BELL, tr=key); rhy(t, 5, poly=True)
        s.play('p2', t+4*B+.5, seq(RUN), PLUCK, tr=key); t += 5*B; s.mark(t, 'l')
    # solo over the same cycle
    t0 = t
    for key in (0, 3, 6, 9): P.add(c1, tr=key, u=E)
    S1 = "@e5 1.:.5 ^5.:.5 3:.5 2:.25 1:.25 7:.5 | 3:.25 5 7 b2 5:.5 r:.5 3.:.5 | 1:.25 3 5 7 3:1 r:.5 | r:.5 3:.5 7:.5 5:.25 3 1:.5 | 5:.5 r:1 3:.25 2 1 7 |"
    S2 = "@d6 5:1.5 3:.5 1:.5 | 7:.5 b2:.5 5:.5 3.:.5 r:.5 | r:1 v3:.25 5 7 ^2 3:.5 | 3!:1 7:1 r:.5 | 5.:.5 r:.5 3:.5 b2:.5 1.:.5 |"
    S3 = "@f5 r:.5 5:.25 7 ^1 2 3:1 | 3:.5 b2:.5 5t:1.5 | v1:.25 3 5 7 ^2:.25 1 7 5 3:.5 | r:.5 5:.5 3:.5 1:.5 r:.5 | 1:.5 3:.25 5 7 b2 7:1 |"
    S4 = "@g#5 5:.5 ^1:.5 ^3!:1.5 | 3:.25 2 1 7 5:.5 3.:.5 r:.5 | 1:.5 3:.5 3:.5 5:.5 7.:.5 | 7:1 v5:.25 3 1 3 5:.5 | 1:.5 7:.25 5 3 b2 3:1 |"
    for i, ph in enumerate((S1, S2, S3, S4)):
        lick(s, 'p1', P, t + i*5*B, ph, SOPR, bar=B, tag='sugar %d' % i, show=SHOW)
    rhy(t, 20); t += 20*B; s.mark(t, 's')
    # theme again, harmonised
    P.add(c1, u=E); P.add(c2, u=E); x = s.play('p1', t, seq(T1 + " | " + T2, E), BELL)
    harm(s, 'p1', 'p2', P, t, x, HARM, v=.6); rhy(t, 10, stab=False); t = x
    # coda: octatonic run
    P.add("Em:5 B7b9:5 Em:10", u=E); rhy(t, 2)
    s.play('p1', t, seq("e5:.25 f5 g5 g#5 a#5 b5 c#6 d6 e6:.5 | b5:.25 c6 d6 d#6 f6 f#6 g#6 a6 b6:.5"), PLUCK)
    s.play('p2', t+2.5, seq(RUN), PLUCK)
    fin(s, t+2*B, "EmM7", d=5, top=N('e6'))
    return s

# 8 ---------------------------------------------------------------- Joy to the World, negative harmony
def t08():
    s = Song("Mirror World (Joy to the World)", 108); P = Prog()
    JW = ("c5:1 b4:.75 a4:.25 g4:1.5 f4:.5 | e4:1 d4:1 c4:1.5 g4:.5 | a4:1.5 a4:.5 b4:1.5 b4:.5 | c5:3.5 c5:.5 | "
          "c5:.5 b4 a4 g4 g4:.75 f4:.25 e4:.5 c5:.5 | c5:.5 b4 a4 g4 g4:.75 f4:.25 e4:.5 e4:.5 | "
          "e4:.5 e4 e4 e4:.25 f4:.25 g4:1.5 f4:.25 e4:.25 | d4:.5 d4 d4 d4:.25 e4:.25 f4:1.5 e4:.25 d4:.25 | "
          "c4:.5 c5:1 a4:.5 g4:.75 f4:.25 e4:.5 f4:.5 | e4:1 d4:1 c4:2")
    cN = ("Cmaj7:2 Fmaj7#11:2 Em7:1 Dm7:1 Cmaj7:2 Fmaj7:2 G13:2 C69:2 Abmaj7:1 Bbmaj7:1 Am9:2 Dm9:2 Fmaj7#11:2 Em7:2 "
          "Am9:2 D9sus:2 Dm9:2 Db7#11:2 Cmaj7:1.5 Fmaj7:1.5 G9sus:1 Cmaj7:1 G13:1 C69:2")
    cM = ("Abmaj7:2 Gm7:2 Abmaj7:1 Bb7:1 Cm9:2 Ebmaj7:2 Dm7b5:2 Cm9:2 Dbmaj7#11:1 Ebmaj7:1 Ebmaj7:2 Gm7:2 Abmaj7:2 Fm9:2 "
          "Cm9:2 F9:2 Dm7b5:2 G7b13:2 Cm9:1.5 Abmaj7#11:1.5 G7b13:1 Abmaj7:1 Bb7:1 Cm69:2")
    FB = [(0,.75,'R'),(.75,.25,'8'),(1.5,.5,'x'),(2,.75,'R'),(2.75,.25,'8'),(3.5,.5,'a')]
    def funk(t0, nb, stab=True):
        FBb = [(0,.75,'R'),(.75,.25,'R'),(1,.5,'y'),(1.5,.5,'x'),(2,.5,'R'),(2.5,.25,'8'),(2.75,.75,'5'),(3.5,.5,'a')]
        bassline(s, P, t0, t0+nb*4, 4, [FB, FBb, FB, FB, FBb, FB], Inst(gate=.75))
        SV = [[(.5,.25),(1.25,.25),(2.5,.25),(3.25,.5)], [(0,.25),(.75,.25),(2.5,.5)], [(1.5,.25),(2.25,.25),(3.5,.25)], [(.5,.5),(2,.25),(2.75,.25),(3.25,.25)]]
        if stab: comp(s, 'p2', P, t0, t0+nb*4, 4, SV, STAB, ant=.1)
        drums(s, t0, nb, 4, noi=["h.h.s.hhh.h.s.h.","h..hs.h..h..s..h","h.hhs.h.h.h.s.hh","h..hs.h..h..s..o"],
              dmc=["k..kn.....k.n...","k..kn..k..k.n...","k...n..k.kk.n...","k..kn.....k.n.k."])
    P.add("Cmaj7:4 Bbmaj7#11:4", rep=2); funk(0, 4); drums(s, 12, 1, 4, noi="h.h.s.hhs.s.SsSs", dmc="k..kn...n.t.tuuu"); t = 16
    # the real world: C major
    P.add(cN); x = s.play('p1', t, seq(JW), LEADB, tr=12); lint(s, P, 'p1', t, x, tag='joy'); funk(t, 10); t = x
    P.add("Cmaj7:4 Bbmaj7#11:4", rep=4)
    F1 = ("@e5 r:.5 3g:.25 5:.25 6:.5 5.:.25 3:.25 r:.5 1:.25 2:.25 3!:1 | r:1 7:.25 6 4 6 7:.5 ^2:1.5 | "
          "r:.25 2:.25 1 6 5:1 r:.5 3:.25 5 6:.5 ^1.:.5 | 3:1.5 2:.5 r:1 v3:.25 4 6 7 | "
          "^1:.25 2 3 5 6!:1 5:.5 3:.5 r:1 | r:.5 6.:.5 r:.25 6:.25 7:.5 6:.25 4:.25 3:.5 2:1 | "
          "5:.25 6 5 3 b3 2 1 v6 5:1 r:1 | r:.5 ^3:.25 4 6:.5 7:.5 ^2!%:1.5 r:.5 |")
    lick(s, 'p1', P, t, F1, TENOR, bar=4, tag='joy', show=SHOW); funk(t, 8); t += 32; s.mark(t, 's')
    # warp: whole-tone fall
    P.add("G7#5:8")
    for k in range(28): s.add('p1', t+k*.25, .25, 91-2*k, PLUCK)
    for k in range(16): s.add('tri', t+k*.5, .5, 31+(12 if k % 2 else 0), TS)
    drums(s, t, 2, 4, noi=["c...............","s.s.s.s.ssssSSSS"], dmc=["k...............","........t.t.uuuu"]); t += 8; s.mark(t+1, 'l')
    # the mirror world: every note reflected around the tonic/dominant axis
    P.add(cM); MIR = [(None if p is None else 139-p, d) for p, d in seq(JW)]
    x = s.play('p1', t, MIR, LEAD); lint(s, P, 'p1', t, x, tag='joy mirror')
    arps(s, 'p2', P, t, t+40, .25, ARP, pat=(0,2,4,1,3,5), lo=55, v=.8)
    bassline(s, P, t, t+40, 4, [(0,2,'R'),(2,2,'x')], TL)
    drums(s, t, 10, 4, noi="x.x.x.x.s.x.x.x.", dmc="k.......n.k....."); t = x
    P.add("Cm69:4 B13sus:4"); arps(s, 'p2', P, t, t+8, .25, ARP, pat=(0,2,4,5,7,5,4,2), lo=55)
    bassline(s, P, t, t+8, 4, [(0,4,'R')], TL); drums(s, t, 2, 4, noi=["x.x.x.x.s.x.x.x.","s.s.s.s.ssssSSSS"], dmc=["k.......n.......","k...k...t.t.uuuu"]); t += 8
    # back through the mirror, a major third higher: E major
    cN2 = cN.replace("Cmaj7:2 Fmaj7#11:2 Em7:1 Dm7:1 Cmaj7:2 ", "Cmaj7:1 Eb7#5:1 Abmaj7:2 Am9:1 Ab7#11:1 Dbmaj7:2 ", 1); assert cN2 != cN
    P.add(cN2, tr=4); x = s.play('p1', t, seq(JW), LEADB, tr=16); lint(s, P, 'p1', t, x, tag='joy E')
    s.mark(t+1.5, 'l'); s.mark(t-56+8, 'l'); s.add('noi', t, 1, 0, NK['c']); funk(t, 10); t = x
    P.add("Cmaj7:1.5 Fmaj7:1.5 G9sus:1 Cmaj7:1 G13:1 C69:2", tr=4)
    x = s.play('p1', t, seq(" | ".join(bars(JW)[8:])), LEADB, tr=16); funk(t, 2); t = x
    fin(s, t, "E69", d=6, top=N('e6')); s.play('p1', t, seq("e5:.25 g#5 b5 c#6"), BELL)
    return s

# 9 ---------------------------------------------------------------- God Rest Ye Merry Gentlemen, 5/4 boss fight
def t09():
    s = Song("Final Boss (God Rest Ye Merry, Gentlemen)", 184); P = Prog(); B = 5
    A1 = "e4:1 b4 b4 a4:2 | g4:1 f#4 e4 d4:2 | e4:1 f#4 g4 a4:2 | b4:4 e4:1"
    A2 = "e4:1 b4 b4 a4:2 | g4:1 f#4 e4 d4:2 | e4:1 f#4 g4 a4:2 | b4:4 b4:1"
    Bm = "c5:1 a4 b4 c5:2 | d5:1 e5 b4 a4:2 | g4:1 e4 f#4 g4:2 | a4:3 g4:1 a4:1"
    C  = "b4:2 c5:1 b4:2 | b4:1 a4 g4 f#4:2 | e4:2 g4:.5 f#4:.5 e4:2 | a4:3 g4:1 a4:1 | b4:1 c5 d5 e5:2 | b4:1 a4 g4 f#4:2 | e4:5"
    cA1 = "Em9:5 Cmaj7#11:3 D7sus:2 Cmaj7#11:3 F#m7b5:2 B7sus:2 B7b9:2 Em9:1"
    cA2 = "Em9:5 Am9:3 D13:2 Gmaj7:3 F#m7b5:2 B7sus:2 B7b9:3"
    cB  = "Am9:5 D9sus:2 Em7:1 A7sus:2 Cmaj7#11:3 Em7:2 F#m7b5:3 B7b13:2"
    cC  = "Cmaj7:5 Am9:3 B7b13:2 Em9:5 Am7:3 D7sus:2 Em7:1 Am7:1 Bm7:1 Cmaj7:2 Am9:3 B7b13:2 Em9:5"
    B5 = [(0,.5,'R'),(.5,.5,'R'),(1,.5,'y'),(1.5,.5,'R'),(2,.5,'x'),(2.5,.5,'7'),(3,.5,'x'),(3.5,.5,'R'),(4,.5,'y'),(4.5,.5,'a')]
    STV = [[(0,.5),(1.5,.5),(3,.5)], [(0,.5),(2,.5),(3,.5),(4,.5)], [(1.5,.5),(3,1.0)], [(0,1.0),(3,.5),(4.5,.5)]]
    def rhy(t0, nb, p2='arp'):
        B5b = [(0,1,'R'),(1,.5,'y'),(1.5,.5,'R'),(2,.5,'x'),(2.5,.5,'8'),(3,1,'x'),(4,.5,'y'),(4.5,.5,'a')]
        bassline(s, P, t0, t0+nb*B, B, [B5, B5, B5, B5b], Inst(gate=.8))
        if p2 == 'arp': arps(s, 'p2', P, t0, t0+nb*B, .25, ARP, pat=(0,2,4,2,5,2,4,2), lo=57, v=.9)
        if p2 == 'stab': comp(s, 'p2', P, t0, t0+nb*B, B, STV, STAB)
        drums(s, t0, nb, B, noi=["hhhhhhshhh","hhhhhhshho","hhhhhhshhh","h.hhhhsh.h"], dmc=["k..k..n.k.","k..k..n.kk","k.kk..n.k.","k..k..nk.k"])
        drums(s, t0+(nb-1)*B, 1, B, noi="hhhhhhsSsS", dmc="k..k..nttu")
    P.add("Em9:5 Fmaj7#11:5 Em9:5 B7alt:5"); rhy(0, 4); s.add('noi', 0, 1, 0, NK['c']); t = 20
    # head in E minor
    for c in (cA1, cA2, cB, cC): P.add(c)
    x = s.play('p1', t, seq(" | ".join((A1, A2, Bm, C))), LEADB, tr=12)
    lint(s, P, 'p1', t, x, tag='boss'); rhy(t, 19); t = x
    # solo: minor keys descending by major thirds (E, C, A-flat), 8ths then 16ths
    P.add("Em9:5 G7alt:5 Cm9:5 Eb7alt:5 Abm9:5 B7alt:5 Em9:5 B7alt:5")
    P.add("Em9:5 G7alt:5 Cm9:5 Eb7alt:5 Abm9:5 B7alt:5 Em9:5 D7alt:5")
    XA = "@e5 1:.5 3 5 7 ^2 ^3:1.5 r:1 | v3:.5 #2 2 1 7 5 4:1 r:1 |"
    XB = "@g5 r:1 5:1 7:.5 ^1:.5 ^3:1 2:.5 1:.5 | 7:1.5 5:.5 3:1 r:.5 #2:.5 3:1 |"
    XC = ("@eb6 5:2 4:.5 3 1 v7 5:1 | r:.5 3:.5 5 7 ^2:1 #2:.5 3!:1.5 | "
          "1!:1.5 7:.5 5:1 r:2 | r:2.5 3:.5 #2 2 1 7 |")
    Y = ("@e5 1:.25 2 3 5 7:.5 ^2:1 r:.5 1:.5 7:.5 5:1 | v3:.5 5:.25 7 ^2 #2 3:1.5 r:.5 2:.5 1 7 | "
         "^1:1 r:.5 5:.5 7:1/3 ^1 2 3:1 5:1 | 3:.25 2 1 7 5 4 v3 2 1:1.5 r:1.5 | "
         "r:1 5:.5 7 ^1:1 ^5!t:2 | 3:.5 #2 2:.5 1:1 r:.5 7:.25 5 4 3 #2:.5 2:.5 | "
         "^1:.5 ^1.:.5 r:.5 v7:.5 ^1.:.5 r:.5 v5:.5 ^1.:.5 r:1 | v3:.5 5 7 ^2 #2 3:.5 5!:1.5 r:.5 |")
    # first half: two voices trade phrases down through the keys; second half: one long build
    ST = STV
    lick(s, 'p1', P, t, XA, TENOR, hi=96, bar=B, tag='boss a', show=SHOW); comp(s, 'p2', P, t, t+10, B, ST, STAB)
    lick(s, 'p2', P, t+10, XB, ALTO, hi=96, bar=B, tag='boss b', show=SHOW); comp(s, 'p1', P, t+10, t+20, B, ST, STAB)
    lick(s, 'p1', P, t+20, XC, TENOR, hi=96, bar=B, tag='boss c', show=SHOW); comp(s, 'p2', P, t+20, t+40, B, ST, STAB)
    lick(s, 'p1', P, t+40, Y, TENOR, hi=96, bar=B, tag='boss d', show=SHOW)
    s.mark(t+40, 'l', 'd'); rhy(t, 8, p2=None); rhy(t+40, 8, p2='stab'); t += 80; s.mark(t, 's'); s.mark(t+60, 'l')
    # head up a minor third, G minor; melody doubled in fourths
    for c in (cA1, cA2, cB, cC): P.add(c, tr=3)
    x = s.play('p1', t, seq(" | ".join((A1, A2, Bm, C))), LEADB, tr=15); s.add('noi', t, 1, 0, NK['c'])
    harm(s, 'p1', 'p2', P, t, t+40, HARM, v=.7, fixed=-5); rhy(t, 8, p2=None)
    rhy(t+40, 4); harm(s, 'p1', 'p2', P, t+60, x, HARM, v=.7, fixed=-5); rhy(t+60, 7, p2=None); t = x
    fin(s, t, "GmM7", d=5, top=N('d6')); s.play('p1', t, seq("g5:.25 bb5 d6 e6"), BELL)
    return s

# 10 --------------------------------------------------------------- Auld Lang Syne, credits
def t10():
    s = Song("Staff Roll (Auld Lang Syne)", 76); P = Prog()
    b1 = "f4:1.5 f4:.5 f4:1 a4:1 | g4:1.5 f4:.5 g4:1 a4:1 | f4:1.5 f4:.5 a4:1 c5:1 | d5:3"
    b2 = "c5:1.5 a4:.5 a4:1 f4:1 | g4:1.5 f4:.5 g4:1 a4:1 | f4:1.5 d4:.5 d4:1 c4:1 | f4:3"
    b3 = "c5:1.5 a4:.5 a4:1 f4:1 | g4:1.5 f4:.5 g4:1 d5:1 | c5:1.5 a4:.5 a4:1 c5:1 | d5:3"
    # part 1: ballad
    P.add("C9sus:1 Fmaj9:4 Dm9:2 G13:2 Dm7:2 F13:2 Bbmaj9:2 E7alt:2 Am7:2 D7b9:2 Gm9:2 C13:2 Bbmaj7:2 C9sus:2 F69:4")
    x = s.play('p1', 0, seq("c4:1 " + b1 + " d5:1 " + b2), SOFT, tr=12); lint(s, P, 'p1', 0, x, tag='auld ballad')
    arps(s, 'p2', P, 1, 33, .5, ARP, pat=(0,2,4,5,4,2,3,1), lo=57)
    bassline(s, P, 1, 33, 4, [(0,2,'R'),(2,2,'x')], TL)
    s.rit(29, 33, 76, 58, 4); s.tempo(33, 152); t = 33
    s.add('p1', 32, 1, N('c5'), LEADB); s.mark(34, 'l'); s.mark(33+32, 'l')
    # part 2: each phrase a major third higher than the last (F, A, D-flat, F)
    s1 = "f4:1.5 f4:.5 f4:.5 a4:1.5 | g4:1.5 f4:.5 g4:.5 a4:1.5 | f4:1.5 f4:.5 a4:.5 c5:1.5 | d5:2 e5:.5 d5:.5"
    s2 = "c5:1.5 a4:.5 a4:.5 f4:1.5 | g4:1.5 f4:.5 g4:.5 a4:1.5 | f4:1.5 d4:.5 d4:.5 c4:1.5 | f4:2 g4:.5 f4:.5"
    s3 = "c5:1.5 a4:.5 a4:.5 f4:1.5 | g4:1.5 f4:.5 g4:.5 d5:1.5 | c5:1.5 a4:.5 a4:.5 c5:1.5 | d5:2 e5:.5 d5:.5"
    keys = [0, 4, -4, 0]; bodies = (s1, s2, s3, s2)
    K = ["Fmaj7:2 D7b9:2 Gm7:2 C7b9:2 Fmaj7:2 F7:2 Bbmaj7:2", "Fmaj7:2 Dm7:2 Gm7:2 C7:2 Bbmaj7:2 C9sus:2 Fmaj7:2",
         "Fmaj7:2 Dm7:2 Gm7:2 C9sus:2 Am7:2 D7b9:2 Bbmaj7:2", "Fmaj7:2 Dm7:2 Gm7:2 C7:2 Bbmaj7:2 C9sus:2 F69:4"]
    V = ["E7:2", "Ab7b9:1 Ab7:1", "C7:2"]
    def groove(t0, nb, cmp=True):
        G1 = [(0,1.5,'R'),(1.5,.5,'5'),(2,1.5,'R'),(3.5,.5,'a')]; G2 = [(0,1,'R'),(1,.5,'8'),(1.5,.5,'5'),(2,1,'R'),(3,.5,'5'),(3.5,.5,'a')]
        bassline(s, P, t0, t0+nb*4, 4, [G1, G1, G2, G1], TB)
        CV = [[(0,.75),(1.5,.5),(2.5,.5),(3.5,.5)], [(0,.6),(1.5,.6),(3,.6)], [(.5,.6),(2,.6),(3.5,.5)], [(0,.5),(1,.5),(2.5,1.0)], [(0,1.0),(2,.5),(3,.5)]]
        if cmp: comp(s, 'p2', P, t0, t0+nb*4, 4, CV, COMP, ant=.3)
        drums(s, t0, nb, 4, noi=["hhshhhsh","hhshhhso","hhshh.sh","h.shhhsh"], dmc=["k..k.k..","k..k..k.","k..kk...","k..k..k."])
        drums(s, t0+(nb-1)*4, 1, 4, noi="hhshs.sS", dmc="k..k.ntu")
    def chorus(t0, mode):
        for i in range(4):
            P.add(K[i], tr=keys[i])
            if i < 3: P.add(V[i])
            if mode != 'solo':
                a = t0 + 16*i; s.play('p1', a, seq(bodies[i]), LEADB, tr=12 + keys[i])
                if i < 3: s.add('p1', a+15, 1, N('d5') + 12 + keys[i+1], LEADB)
        if mode != 'solo': lint(s, P, 'p1', t0, t0+64, tag='auld ' + mode)
    chorus(t, 'head'); groove(t, 16); s.add('noi', t, 1, 0, NK['c']); t += 64
    A1 = ("@c6 r:.5 5:.5 3:.5 5:1.5 ^1:1 | 5:1 3:.5 2:.5 5:1.5 r:.5 | r:.5 1:.5 3 5 7:1 6:.5 5:.5 | 3:2 5:.5 3:.5 2:1 | "
          "^3:1.5 5:.5 v3:.5 1 v7:1 | r:1 3:.5 5:.5 3:.5 5 7:1 | 7:1.5 6:.5 3:.5 5 ^1:1 | 5!:2 r:1 3:.5 5:.5 | "
          "3:1 2:.5 1:.5 5:1 3:.5 1:.5 | r:.5 3:.5 5 7 5:2 | 7:.5 5 3 1 3:.5 5 7 b2 | 3:1.5 2:.5 3:.5 5 7 ^2 | "
          "5:1 r:.5 7:.5 ^3:1.5 2:.5 | 5:.5 3 1 3 6:1 5:.5 3:.5 | r:.5 3:.5 5 7 5:1.5 3:.5 | r:.5 3:.5 5:.5 6:.5 ^1!:1 r:1 |")
    chorus(t, 'solo'); lick(s, 'p1', P, t, A1, TENOR, bar=4, tag='auld', show=SHOW); groove(t, 16); t += 64; s.mark(t, 's'); s.mark(t+32, 'l')
    s.add('p1', t-1, 1, N('c5'), LEADB)
    chorus(t, 'out'); harm(s, 'p1', 'p2', P, t, t+64, HARM, v=.65); groove(t, 16, cmp=False); s.add('noi', t, 1, 0, NK['c']); t += 64
    # coda
    P.add("Bbmaj7:4 Dbmaj7:4 F69:8"); s.rit(t, t+8, 152, 96, 6)
    s.play('p1', t, seq("a5:1 d6:1 f6:2 ab5:1 c6:1 f6:2"), BELL)
    pad(s, 'p2', P, t, t+8, PAD, v=1.6); bassline(s, P, t, t+8, 4, [(0,4,'R')], TL)
    fin(s, t+8, "F69", d=7, top=N('f6'))
    s.play('p1', t+8, seq("f5:.25 g5 a5 c6 d6 f6 g6 a6"), BELL)
    return s
