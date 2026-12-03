from chip import *
import os
SHOW = bool(os.environ.get('SHOW'))

def bars(text): return [b.strip() for b in text.split('|') if b.strip()]

# 1 ---------------------------------------------------------------- Deck the Halls, 7/8, major-third key cycle
def t01():
    s = Song("Title Screen (Deck the Halls)", 176); P = Prog(); E = .5; B = 3.5
    A  = "c5:2 bb4:1 a4:2 g4:2 | f4:2 g4:1 a4:2 f4:2 | g4:1 a4 bb4 g4 a4:2 g4:1 | f4:2 e4:1 f4:4"
    Bm = "g4:2 a4:1 bb4:2 g4:2 | a4:2 bb4:1 c5:2 g4:2 | a4:1 b4 c5 d5 e5 f5:2 | e5:2 d5:1 c5:4"
    A2 = "c5:2 bb4:1 a4:2 g4:2 | f4:2 g4:1 a4:2 f4:2 | d5:1 d5 d5 d5 c5:2 bb4:1 | a4:2 g4:1 f4:4"
    cA1 = "Fmaj7:7 Dm9:7 Gm7:3 C7:4 Fmaj7:3 Bb7#11:4"
    cA2 = "Fmaj7:7 Dm9:7 Gm7:3 Gb7alt:4 Fmaj7:7"
    cB  = "C9sus:7 Fmaj7:7 Am7:2 Ab7#11:2 G13:3 Cmaj7:3 C9sus:4"
    cA3 = "Fmaj7:7 Dm9:7 Bbmaj7:4 C7:3 Dbmaj7#5:3 Fmaj7:4"
    SOL = ("Fmaj7:3 Ab7:4 Dbmaj7:3 E7:4 Amaj7:3 C7:4 Fmaj7:7 Gm7:3 Ab7:4 Dbmaj7:3 E7:4 Amaj7:3 C7:4 Fmaj7:7 "
           "Bm7:3 E7:4 Amaj7:7 Ebm7:3 Ab7:4 Dbmaj7:7 Gm7:3 C7:4 Fmaj7:3 Ab7:4 Dbmaj7:3 E7:4 Amaj7:3 E7sus:4")
    P7 = [(0,1,'R'),(1,.5,'5'),(1.5,1,'x'),(2.5,.5,'8'),(3,.5,'a')]
    H = [(0,.5),(1.5,.5),(2.5,.5)]
    def groove(t0, n, fill=True):
        P7b = [(0,1,'R'),(1,.5,'8'),(1.5,1,'x'),(2.5,.5,'5'),(3,.5,'a')]
        P7c = [(0,.5,'R'),(.5,.5,'R'),(1,.5,'5'),(1.5,1,'x'),(2.5,1,'8')]
        HV = [H, [(0,.5),(1.5,1.0)], [(.5,.5),(1.5,.5),(3,.5)], [(0,1.0),(2.5,.5)]]
        bassline(s, P, t0, t0+n*B, B, [P7, P7, P7b, P7, P7c, P7, P7b, P7], TB)
        comp(s, 'p2', P, t0, t0+n*B, B, HV, COMP, v=.9)
        drums(s, t0, n, B, noi=["hhhshhh","hhhshho","hhhshhh","h.hsh.o"], dmc=["k..n.k.","k..n.kk","k.kn.k.","k..n..k"],
              fill=dict(every=4, noi=["hhhsssS","hhhshSS"], dmc=["k..nttu","k..n.tu"]) if fill else None)
    # intro
    P.add("Fmaj7:7 Fmaj7:7 Eb7#11:7 C9sus:7", u=E)
    s.play('p1', 0, seq("f5:1 a5 c6 e6 g6:3 | f5:1 a5 c6 e6 a6:3", E), BELL)
    echo(s, 'p1', 'p2', 0, 7, .5, ECHO)
    bassline(s, P, 0, 4*B, B, P7, TB); comp(s, 'p2', P, 2*B, 4*B, B, H, COMP)
    drums(s, 0, 4, B, noi=["h..h.h.","h..h.h.","hhhshhh","hhhsssS"], dmc=["k......","k......","k..n.k.","k..nttu"])
    t = 4*B
    # head in F
    for c in (cA1, cA2, cB, cA3): P.add(c, u=E)
    x = t
    for m in (A, A, Bm, A2): x = s.play('p1', x, seq(m, E), LEADB, tr=12)
    lint(s, P, 'p1', t, x, tag='deck F'); groove(t, 16); t = x
    # solo on a Coltrane cycle in 7
    D1 = "@f#4 r:.5 5/:1 3:.5 2:.5 1:1 | r:1 5:.5 3:.5 >:.25 <:.25 3:1 | @g4 r:.5 3:.5 5 7 ^2:1 1:.5 | 7:1.5 r:1 5:.5 3:.5 | @c#4 1:.25 2 3 5 7:.5 ^2 3:1 r:.5 | ^5!:2 3:.5 >:.25 <:.25 1:.5 | @d5 r:.5 7:.5 5:.5 b5:.5 4:.5 3:1 | 1:2 r:1.5 | @g#4 r:1 3:.5 5:.5 3:.5 5:.5 r:.5 | r:1 3:.5 5:.5 7:.5 5:.5 r:.5 | @c5 r:.5 3:.5 5 7 ^2:.5 ^3:1 | 2:.5 1 7 5:1 r:1 | @b4 v3:1/3 5 7 ^2:1/3 3 5 7:1 r:.5 | 5:.5 >:.25 <:.25 3:.5 2:.5 1:1 r:.5 | @d4 r:.5 5:.5 7 ^1 3t:1.5 | 1:.5 7:.5 5%:1.5 r:1 |"
    D2 = "@f#4 5:.25 7 ^2 3 5!:1.5 r:1 | 3:.5 2 1 >:.25 <:.25 7:1 r:.5 | @a#3 r:.5 5:.25 7 ^2 3 5:.5 3:.5 2:1 | 1/:2 r:.5 v5:.5 7:.5 | @a#3 ^3:.5 3:.5 r:.5 3:.5 5:.5 3:.5 r:.5 | ^5:.5 5:.5 r:.5 5:.5 7:.5 5:.5 r:.5 | @a5 ^1:.25 7 5 3 2 1 v7 5 3:1 r:.5 | r:1.5 ^5:.5 >:.25 <:.25 3:1 | @b4 ^1!t:2 7:.5 5:.5 3:.5 | 2:.5 1:.5 r:1 v5:.5 7:.5 ^2:.5 | @c4 3:1/3 5 7 ^2:.5 1 7:1 r:.5 | 5:1.5 3:.5 b3:.5 2:.5 1:.5 | @c#5 r:.5 1:.5 3 5 7:1 5:.5 | 3:.5 >:.25 <:.25 1:1 r:.5 v5:.5 7:.5 | @d#4 ^2:.5 3 5:1 3:.5 2 1:.5 | 1:1.5 r:2 |"
    P.add(SOL.replace("E7sus:4", "C7:4"), u=E)
    lick(s, 'p1', P, t, D1, TENOR, bar=B, tag='deck 1', show=SHOW); groove(t, 16); t += 16*B
    P.add(SOL, u=E)
    lick(s, 'p1', P, t, D2, TENOR, bar=B, tag='deck 2', show=SHOW); groove(t, 16); t += 16*B
    # head: A major, then D-flat
    P.add(cA1, tr=4, u=E); P.add("Fmaj7:7 Dm9:7 Gm7:3 Gb7alt:4 Fmaj7:3", tr=4, u=E); P.add("Ab7b9:4", u=E)
    P.add(cB, tr=-4, u=E); P.add(cA3, tr=-4, u=E)
    s.mark(t, 's'); s.mark(t+8*B+1.75, 'l'); x = t
    for m, tr in ((A,16),(A,16),(Bm,8),(A2,8)): x = s.play('p1', x, seq(m, E), LEADB, tr=tr)
    lint(s, P, 'p1', t, x, tag='deck A/Db'); groove(t, 16); t = x
    # tag back home in F
    P.add("Bbmaj7:4 C7:3 Dbmaj7#5:3 Gbmaj7#11:4 Bbmaj7:4 C7:3 Dbmaj7#5:3 Fmaj7:4", u=E)
    TAG = "d5:1 d5 d5 d5 c5:2 bb4:1 | a4:2 g4:1 f4:4"
    x = s.play('p1', t, seq(TAG + " | " + TAG, E), LEADB, tr=12)
    lint(s, P, 'p1', t, x, tag='deck tag'); groove(t, 4, fill=False); t = x
    fin(s, t, "Fmaj7#11", d=6, top=N('e6'))
    s.play('p1', t+.0, seq("f5:.25 a5 c6 e6", 1), BELL)
    return s

# 2 ---------------------------------------------------------------- Jingle Bells, fast swing, Coltrane changes
def t02():
    s = Song("Stage 1: Jingle Steps (Jingle Bells)", 232); P = Prog()
    V1 = "d4:1 b4:.5 a4:1 g4:1.5 | d4:2.5 r:.5 d4:.5 d4:.5 | d4:.5 b4:1 a4:1 g4:1.5 | e4:2.5 r:1.5 | e4:1 c5:.5 b4:1 a4:1.5 | f#4:2.5 r:1.5 | d5:1 d5:.5 c5:1 a4:1 b4:3.5 r:1"
    V2 = "d4:1 b4:.5 a4:1 g4:1.5 | d4:2 r:1 d4:.5 d4:.5 | d4:.5 b4:1 a4:1 g4:1.5 | e4:2.5 r:.5 e4:1 | e4:.5 c5:1 b4:1 a4:1.5 | d5:1 d5:.5 d5:1 d5:1.5 | e5:1 d5:.5 c5:1 a4:1.5 | g4:1.5 r:.5 d5:2"
    C1 = "b4:1 b4:.5 b4:2.5 | b4:.5 b4:1 b4:2 r:.5 | b4:1 d5:.5 g4:2 a4:.5 | b4:3 r:1 | c5:1 c5:.5 c5:2 c5:.5 | c5:1 b4:.5 b4:1.5 b4:.5 b4:.5 | b4:1 a4:.5 a4:1 b4:1.5 | a4:1.5 r:.5 d5:2"
    C2 = "b4:.5 b4:1 b4:2.5 | b4:1 b4:.5 b4:2 r:.5 | b4:1 d5:.5 g4:2 a4:.5 | b4:3 r:1 | c5:1 c5:.5 c5:2 c5:.5 | c5:1 b4:.5 b4:1.5 b4:.5 b4:.5 | d5:1 d5:.5 c5:1 a4:1.5 | g4:4"
    cV = ("Gmaj7:4 Bbmaj7#11:4 G/B:2 Bbdim7:2 Am9:4 F#m7b5:2 B7alt:2 Em9:2 A13:2 Ebmaj7:2 D7b9:2 Gmaj7:2 Ab7alt:2 "
          "Gmaj7:4 Bbmaj7#11:4 G/B:2 Bbdim7:2 Am9:4 F#m7b5:2 B7alt:2 Em7:2 A7sus:2 Am9:2 Ab7alt:2 Gmaj7:2 %s:2")
    cC = ("Gmaj7:2 Bb7b9:2 Ebmaj7#5:2 F#7sus:2 Bmaj7:1 D9sus:3 Gmaj7:2 Dm7:1 G7:1 Cmaj7:2 Eb7:2 Abmaj7:1 B7:3 Em7:1 A7:3 Am7:2 Ab7#11:2 "
          "Gmaj7:2 Bb7b9:2 Ebmaj7#5:2 F#7sus:2 Bmaj7:1 D9sus:3 Gmaj7:2 Dm7:1 G7:1 Cmaj7:2 Eb7:2 Abmaj7:1 B7:3 Am7:2 D7b9:2 G69:4")
    HITS = [(0,.5),(1.5,.6),(5.5,.5),(7.5,.5)]
    def rhy(t0, nb, seed, two=0, sn=("k.......","......n.","k....n..","...n...."), fill=True):
        if two: walk(s, P, t0, t0+two*4, TB, seed=seed, step=2)
        walk(s, P, t0+two*4, t0+nb*4, TB, seed=seed+1)
        HV = [HITS, [(0,1.0),(3.5,.5),(5.5,.6)], [(1.5,.5),(2.5,.5),(6,.5),(7.5,.5)], [(0,.5),(2,.5),(3.5,.5),(6.5,.5)], [(0,.6),(1.5,.6),(3,.6),(4.5,.6),(6,.6),(7.5,.5)]]
        comp(s, 'p2', P, t0, t0+nb*4, 8, HV, COMP, ant=.55)
        drums(s, t0, nb, 4, noi=["r.hrr.hr","r.hrr.hr","r.hr.rhr","rrhrr.hr"], dmc=list(sn))
        if fill: drums(s, t0+(nb-1)*4, 1, 4, noi="r.hrs.ss", dmc="k....ntu")
    # intro: sleigh bells
    P.add("D9sus:8 D9sus:6 D7alt:2")
    drums(s, 0, 4, 4, noi=["j.j.j.j.","j.j.j.jj"], dmc=["k.......","k.....k."])
    bassline(s, P, 0, 16, 4, [(0,1.5,'R'),(1.5,.5,'R'),(2,1,'8'),(3,1,'5')], TB)
    comp(s, 'p2', P, 8, 16, 8, HITS, COMP, ant=.3)
    t = 16
    # head
    P.add(cV % 'D9sus'); x = s.play('p1', t, seq(V1 + " | " + V2), LEADB, tr=12)
    lint(s, P, 'p1', t, x, tag='jingle verse'); rhy(t, 16, 3, two=8); t = x
    P.add(cC); x = s.play('p1', t, seq(C1 + " | " + C2), LEADB, tr=12)
    lint(s, P, 'p1', t, x, tag='jingle chorus'); rhy(t, 16, 5); t = x
    # two solo choruses on the Coltrane changes
    cS = ("Gmaj7:2 Bb7:2 Ebmaj7:2 F#7:2 Bmaj7:2 D7:2 Gmaj7:2 Dm7:1 G7:1 Cmaj7:2 Eb7:2 Abmaj7:2 B7:2 Em7:2 A7:2 Am7:2 D7:2 "
          "Gmaj7:2 Bb7:2 Ebmaj7:2 F#7:2 Bmaj7:2 D7:2 Gmaj7:2 Dm7:1 G7:1 Cmaj7:2 Eb7:2 Abmaj7:2 B7:2 Am7:2 D7b9:2 G69:2 D7alt:2")
    J1 = "@g#4 r:.5 5:.5 3 >:.25 <:.25 3:1 r:1 | r:.5 3:.5 5 7 ^2 1 7 5 | @a4 3:1 r:.5 5:.5 3:1/3 5 7 ^2:1 | 1!:1.5 7:.5 5 3 >:.25 <:.25 v7:.5 | @a#3 r:1 3:.5 5 7 ^2 3 5 | ^1:.5 7 5 3 2:1 r:1 | @f4 r:.5 5:.5 r:.5 5:.5 3:.5 5 7:1 | ^2:.5 1 7 b7 6:.5 5 3 b2!:.5 | @a3 5:1 r:1.5 3:.5 5:.5 7:.5 | ^3:2 2:.5 1 7 5 | @a4 r:.5 3:.5 >:.25 <:.25 5:.5 7 ^2 1 7 | 5:.5 3 2 1 v7:1 r:1 | @a3 r:1 1:1/3 3 5 7:.5 ^2 3 5 | ^1!:1.5 7:.5 5:.5 3 2 1 | @c#5 7:.5 5 3 >:.25 <:.25 1:1 r:1 | r:.5 5:.5 3:1 1%:1 r:1 |"
    J2a = "@g#4 r:.5 5:.5 5:.5 r:.5 3:.5 5 7:1 | ^2:.5 1 7 5 3:1 r:1 | @a3 r:.5 3:1/3 5 7 ^2:.5 3 5!:1.5 | 3:.5 1 v5:1 r:2 |"
    J2b = "@c5 5.:.5 r:.5 5.:.5 r:.5 3:.5 5 3 1 | 7:1 r:.5 ^5:.5 >:.25 <:.25 3:1.5 | @g4 r:.5 1:.5 3 5 7 ^2 3 5 | 1!:1.5 r:2.5 |"
    J2c = "@e5 r:.5 3:.5 5 7 ^2:1 1:.5 7:.5 | 5:.5 >:.25 <:.25 3:1 r:.5 5:.5 ^1!:1 |"
    # chorus 1: starts from the tune's three repeated notes, held as a common tone across the changes
    P.add(cS); lick(s, 'p1', P, t, J1, TENOR, bar=4, bop=True, tag='jingle 1', show=SHOW); rhy(t, 16, 7); t += 64
    # chorus 2: trading fours with the drums
    P.add(cS.replace("G69:2 D7alt:2", "G69:4")); busy = ("k.....n.","...n...k","k..n..n.","..n..n..")
    lick(s, 'p1', P, t, J2a, TENOR, bar=4, bop=True, tag='jingle 2a', show=SHOW); rhy(t, 4, 9, sn=busy, fill=False)
    drums(s, t+16, 4, 4, noi=["s.ss.s.s","s..s.ss.","ssssS.s.","s.s.SSSS"], dmc=["n..k.n.k","k.tt.u.k","n.n.k.tu","ttuuk.kk"])
    lick(s, 'p1', P, t+32, J2b, TENOR, bar=4, bop=True, tag='jingle 2b', show=SHOW); rhy(t+32, 4, 10, sn=busy, fill=False)
    s.add('noi', t+32, 1, 0, NK['c']); s.mark(t+32.5, 'l', 'g')
    drums(s, t+48, 2, 4, noi=["s.ss.sss","S.S.SSSS"], dmc=["k.t.tu.u","n.n.ttuu"])
    lick(s, 'p1', P, t+56, J2c, TENOR, bar=4, bop=True, tag='jingle 2c', show=SHOW); rhy(t+56, 2, 12, sn=busy)
    s.add('noi', t+56, 1, 0, NK['c']); s.mark(t+56.5, 'l', 'g'); t += 64; s.mark(t, 's')
    # out head: verse in G, chorus a major third down in E-flat
    P.add(cV % 'Bb7'); x = s.play('p1', t, seq(V1 + " | " + V2), LEADB, tr=12)
    lint(s, P, 'p1', t, x, tag='jingle verse2'); rhy(t, 16, 11); t = x
    s.mark(t+2, 'l'); P.add(cC, tr=-4); x = s.play('p1', t, seq(C1 + " | " + C2), LEADB, tr=8)
    lint(s, P, 'p1', t, x, tag='jingle chorus Eb'); rhy(t, 16, 13, sn=("k.....n.","...n...k","k..n..n.","..n..n..")); t = x
    # tag: the major-thirds cycle, twice
    P.add("Ebmaj7:2 F#7:2 Bmaj7:2 D7:2 Gmaj7:2 Bb7:2", rep=2)
    JT = "@a3 r:.5 1:.5 3 5 7:1 r:.5 5:.5 | ^3:1.5 2:.5 1 7 5 3 | @f4 r:1 3:1/3 5 7 ^2:.5 1 7 5 | 3!:2 r:1 v5:.5 7:.5 | @c#4 ^2:.5 3 5 >:.25 <:.25 3:.5 2 1 v7 | 3:1 5:1 7:.5 5 3 b2 |"
    lick(s, 'p1', P, t, JT, TENOR, bar=4, bop=True, tag='jingle tag', show=SHOW)
    walk(s, P, t, t+24, TB, seed=2); comp(s, 'p2', P, t, t+24, 4, [(0,.5),(2,.5)], COMP)
    drums(s, t, 6, 4, noi="r.hrr.hr", dmc=["k.....n.","k..n.ntu"]); t += 24
    fin(s, t, "Ebmaj7#11", d=6, top=N('d6')); drums(s, t, 1, 4, noi="j.j.j.j.")
    s.swing(0, t, .6)
    return s

# 3 ---------------------------------------------------------------- O Come O Come Emmanuel, 7/4 as 4+3
def t03():
    s = Song("Ice Cavern (O Come, O Come, Emmanuel)", 104); P = Prog()
    PH = ["g4:1 b4 b4 b4 a4:1 c5:.5 b4:.5 a4:1 | g4:4 r:2 a4:1",
          "b4:1 g4 e4 g4 a4:1 f#4:.5 e4:.5 d4:1 | e4:4 r:2 a4:1",
          "a4:1 e4 e4 f#4 g4:1.5 f#4:.5 e4:1 | d4:4 r:2 g4:1",
          "a4:1 b4 b4 b4 a4:1 c5:.5 b4:.5 a4:1 | g4:4 r:2 d5:1",
          "d5:3 b4:1 b4:2 b4:1 | a4:1 c5 b4 a4 g4:2 a4:1 | b4:1 g4 e4 g4 a4:1 f#4:.5 e4:.5 d4:1 | e4:7"]
    CH = ("Em9:4 Am9:3 Cmaj7#11:4 D7sus:3 Gmaj7:4 D69:3 Em9:4 B7alt:3 Am11:4 Gmaj7:3 Bm7:4 B7b13:3 "
          "Em9:4 Am9:3 Cmaj7#11:4 D7sus:3 Gmaj7:4 Em9:3 Am9:4 Cmaj7:3 Gmaj7:4 D69:3 Cmaj7#11:4 Em9:3")
    # one riff shape in every bar: four beats, then three
    RB = [(0,1,'R'),(1,.5,'R'),(1.5,.5,'8'),(2,1,'5'),(3,.5,'7'),(3.5,.5,'8'),(4,1,'R'),(5,1,'5'),(6,.5,'8'),(6.5,.5,'a')]
    NO = ["ohhhshhhhhhhsh", "hhhhshhhhhhhsh"]; DM = "k..kn...k...n."
    AP = (0,2,4,3,5,2,4,1,3,5,2,4,3,1)
    MEL = seq("e4:1 " + " | ".join(PH))
    # intro: the riff alone, then the kit
    P.add("Em9:4 Cmaj7#11:3", rep=4)
    bassline(s, P, 0, 28, 7, RB, TB)
    drums(s, 0, 2, 7, noi="h.h.h.h.h.h.h."); drums(s, 14, 2, 7, noi=NO, dmc=DM)
    arps(s, 'p2', P, 14, 28, .5, ARP, pat=AP, lo=59)
    s.play('p1', 14, seq("b6:2 f#6:2 e6:3 b6:2 g6:2"), BELL, v=.6)
    t = 28
    # head 1
    P.add(CH); x = s.play('p1', t-1, MEL, LEAD, tr=12)
    lint(s, P, 'p1', t-1, x, tag='emmanuel')
    arps(s, 'p2', P, t, t+84, .5, ARP, pat=AP, lo=57)
    bassline(s, P, t, t+84, 7, RB, TB); drums(s, t, 12, 7, noi=NO, dmc=DM)
    drums(s, t+77, 1, 7, noi="ohhhshhhhhsSsS", dmc="k..kn...k.nttu"); t += 84
    # solo: minor keys a minor third apart (the diminished axis)
    P.add("Em9:7 Gm9:7 Bbm9:7 C#m9:4 B7alt:3", rep=2)
    E1 = "@f4 5/:3 r:1 7:.5 ^1:.5 5:2 | @f#4 r:1 4:.5 5 7 ^1:1.5 7:.5 5:1 4:.5 3:1 | @g4 r:2 3:1/3 4 5 7:1 ^1:2 r:1 | @e5 ^3!:2 2:.5 1 7:1 5t:1.5 4:.5 3%:1 | @a#3 r:.5 1:.25 3 4 5 7:.5 ^1 3:2 r:1 4:.5 3 1 | @b4 7:1.5 r:1 5:.5 7 ^1 3:1 4:.5 3:1.5 | @b4 r:1 v1:.5 3 4 5 7 ^1 3 4 5!t:2 | @c6 4:.5 3 1 7:1 5:1.5 r:1 3:.5 2:1 r:.5 |"
    lick(s, 'p1', P, t, E1, SOPR, bar=7, tag='emmanuel', show=SHOW)
    comp(s, 'p2', P, t, t+56, 7, [(0,.5),(1.5,.5),(4,.5),(5.5,.5)], COMP, v=.8)
    bassline(s, P, t, t+56, 7, RB, TB); drums(s, t, 8, 7, noi=NO, dmc=DM)
    drums(s, t+49, 1, 7, noi="ohhhshhhhhsSsS", dmc="k..kn...k.nttu"); t += 56; s.mark(t, 's')
    # head 2: melody doubled a fourth below (parallel organum)
    P.add(CH); x = s.play('p1', t-1, MEL, LEADB, tr=12)
    harm(s, 'p1', 'p2', P, t-1, x, HARM, v=.65, fixed=-5)
    bassline(s, P, t, t+84, 7, RB, TB)
    drums(s, t, 12, 7, noi=NO, dmc="k..kn..kk...n."); s.add('noi', t, 1, 0, NK['c']); t += 84
    P.add("Emaj7#11:8"); fin(s, t, "Emaj7#11", d=8, top=N('g#6'))
    s.play('p1', t, seq("e5:.5 b5 d#6 a#6"), BELL)
    return s

# 4 ---------------------------------------------------------------- Silent Night, ballad, quarter-tone modulation
def t04():
    s = Song("Snowfield at Night (Silent Night)", 72); P = Prog()
    SN = ("f4:1.5 g4:.5 f4:1 | d4:3 | f4:1.5 g4:.5 f4:1 | d4:3 | c5:2 c5:1 | a4:3 | bb4:2 bb4:1 | f4:3 | "
          "g4:2 g4:1 | bb4:1.5 a4:.5 g4:1 | f4:1.5 g4:.5 f4:1 | d4:3 | g4:2 g4:1 | bb4:1.5 a4:.5 g4:1 | f4:1.5 g4:.5 f4:1 | d4:3 | "
          "c5:2 c5:1 | eb5:1.5 c5:.5 a4:1 | bb4:3 | d5:3 | bb4:1.5 f4:.5 d4:1 | f4:1.5 eb4:.5 c4:1 | bb3:3 | r:3")
    CH = ("Bbmaj9:3 Dm7:3 Ebmaj9:3 Gm7:3 Cm9:3 F13:3 Gm9:3 Dbmaj7:3 Ebmaj9:3 Em7b5:2 A7b9:1 Dm7:3 G7b9:3 "
          "Cm9:3 F9sus:3 Bbmaj9:3 Bb13:3 Ebmaj9:3 F7:1.5 B7b9:1.5 Bbmaj7:3 Gm11:3 Cm11:3 Dbmaj9:3 Bmaj7#11:3 Bbmaj9:3")
    CH2 = ("Gm11:3 Gbmaj7#5:3 Fm9:3 E7alt:3 Ebmaj9:3 Dm11:3 Dbmaj7:3 C9sus:3 Bmaj7#5:3 Bbmaj7:3 A7alt:3 Abmaj7#11:3 Gm9:3 "
           "Gb7alt:3 F13sus:3 E7alt:3 Ebmaj9:3 F7:1.5 B7b9:1.5 Bbmaj7:3 Abmaj7#11:3 Gm11:3 Gbmaj7#11:3 Bmaj7#11:3 Bbmaj9:3")
    WB = [(0,2,'R'),(2,1,'x')]
    # intro
    P.add("Bbmaj9:3 Gbmaj7#11:3 Bbmaj9:3 F9sus:3")
    arps(s, 'p2', P, 0, 12, .5, ARP, pat=(0,2,4,5,4,2), lo=58)
    s.play('p1', 0, seq("f6:1.5 d6:1.5 bb5:3 f6:1.5 c6:1.5 g5:3"), BELL, v=.7)
    bassline(s, P, 0, 12, 3, [(0,3,'R')], TL, lo=34); t = 12
    # verse 1, B-flat
    P.add(CH); x = s.play('p1', t, seq(SN), SOFT, tr=12)
    lint(s, P, 'p1', t, x, tag='silent')
    arps(s, 'p2', P, t, t+72, .5, ARP, pat=(0,2,4,5,4,2), lo=58)
    bassline(s, P, t, t+72, 3, WB, TL, lo=34)
    drums(s, t+24, 16, 3, noi="..x.x."); t += 72
    # interlude: everything drifts up a quarter tone
    P.add("Cm11:3 F9sus:3")
    arps(s, 'p2', P, t, t+3, .5, ARP, pat=(0,2,4,5,4,2), lo=58); s.add('tri', t, 3, 36, TL)
    s.shift = .5
    pad(s, 'p2', P, t+3, t+6, PAD, v=1.6, bend=(-.5, 130)); s.add('tri', t+3, 3, 41, TL, bend=(-.5, 130))
    s.play('p1', t+3, seq("g6:1 c6:1 f6:1"), BELL, v=.6, bend=(-.5, 30)); t += 6; s.mark(t+1.5, 'l'); s.mark(t+49, 'l'); s.mark(t-78+.5, 'l')
    # verse 2: bars 1-16 in "B half-flat", bars 17-24 another quarter tone up, in B
    P.add(CH2); BR = bars(SN); x = t
    BR[3] = "d4:2 e4:.5 f4:.5"; BR[7] = "f4:2 g4:.5 a4:.5"; BR[11] = "d4:1.5 eb4:.5 f4:1"; BR[18] = "bb4:2 c5:1"
    for i, b in enumerate(BR):
        if i == 16: s.shift = 1.0
        x = s.play('p1', x, seq(b), LEAD, tr=12, v=.9, **(dict(rise=(.5, 50)) if i == 15 else {}))
    lint(s, P, 'p1', t, x, tag='silent 2')
    s.shift = .5
    arps(s, 'p2', P, t, t+24, .75, ARP, pat=(0,2,4,3,5,2,4,1), lo=58, v=1.0)            # four notes across each bar of three
    arps(s, 'p2', P, t+24, t+45, .25, ARP, pat=(0,2,4,5,7,5,4,2), lo=58, v=.85)
    bassline(s, P, t, t+45, 3, WB, TL, lo=34)
    pad(s, 'p2', P, t+45, t+48, PAD, v=1.6, rise=(.5, 50)); s.add('tri', t+45, 3, 34, TL, rise=(.5, 50))
    s.shift = 1.0
    harm(s, 'p1', 'p2', P, t+48, t+72, HARM, v=.6)
    bassline(s, P, t+48, t+72, 3, [(0,1,'R'),(1,1,'5'),(2,1,'x')], TL, lo=34)
    drums(s, t, 24, 3, noi="x..x..x..x..", dmc=["k.....","......"]); t += 72
    # coda in B
    P.add("Ebmaj7#11:3 Bbmaj9:9")
    s.rit(t, t+12, 72, 46, 6)
    arps(s, 'p2', P, t, t+6, .5, ARP, pat=(0,2,4,5,4,2), lo=58); bassline(s, P, t, t+6, 3, [(0,3,'R')], TL, lo=34)
    s.play('p1', t, seq("f6:1.5 d6:1.5 bb5:1 d6:1 f6:1"), BELL, v=.7)
    fin(s, t+6, "Bbmaj9", d=6, top=N('f6'), tr=0, crash=False)
    return s

# 5 ---------------------------------------------------------------- Carol of the Bells, polymeter
def t05():
    s = Song("Clock Tower (Carol of the Bells)", 160); P = Prog()
    M = "bb4:1 a4:.5 bb4:.5 g4:1"; U = "d5:1 c5:.5 d5:.5 bb4:1"
    DESC = "Gm:3 Gm/F:3 Em7b5:3 Ebmaj7#11:3 Cm9:3 A7b9:3 Dsusb9:6"
    TH2 = "g5:1 g5:.5 g5:.5 f5:.5 eb5:.5 | d5:1 d5:.5 d5:.5 c5:.5 bb4:.5 | c5:1 c5:.5 c5:.5 d5:.5 c5:.5 | g4:1 g4:.5 g4:.5 g4:1"
    def motif(ch, t0, n, inst, tr=12, v=1.0, text=M):
        for b in range(n): s.play(ch, t0+b*3, seq(text), inst, tr=tr, v=v)
    def poly(t0, t1):   # bass in dotted eighths: 4 against the bar's 3
        k = 0; tt = t0
        while tt < t1 - 1e-6:
            c = P.at(tt); base = 34 + ((c.bass - 34) % 12)
            s.add('tri', tt, .75, base + (0, 7, 12, 7)[k % 4], TS); k += 1; tt += .75
    # S1: the bell alone, with a dotted-eighth echo
    P.add("Gm:24"); motif('p1', 0, 8, BELL); echo(s, 'p1', 'p2', 0, 24, .75, ECHO, v=.5)
    drums(s, 0, 8, 3, noi="x.x.x."); s.add('tri', 12, 12, 31, TL); t = 24
    # S2: descending bass, upper line joins
    P.add(DESC, rep=2); motif('p1', t, 16, BELL); motif('p2', t, 8, HARM, tr=0, v=.7, text=U)
    arps(s, 'p2', P, t+24, t+48, .5, ARP, pat=(0,2,4,3,5,2), lo=55)
    bassline(s, P, t, t+24, 3, [(0,3,'R')], TL); bassline(s, P, t+24, t+48, 3, [(0,2,'R'),(2,1,'5')], TB)
    drums(s, t, 8, 3, noi="x.x.x.", dmc="k....."); drums(s, t+24, 8, 3, noi="x.x.s.", dmc="k....."); t += 48
    # S3: second theme over the ostinato, then the rising line on a dominant pedal
    P.add("Ebmaj7:3 Gm7:3 Cm9:3 Gm:3 Ebmaj7#11:3 Bbmaj7:3 Cm9:3 Dsusb9:3 D7b13:24")
    x = s.play('p1', t, seq(TH2 + " | " + TH2), LEADB); lint(s, P, 'p1', t, x, tag='carol th2')
    motif('p2', t, 8, BELL, tr=0, v=.7)
    bassline(s, P, t, t+24, 3, [(0,2,'R'),(2,1,'5')], TB); drums(s, t, 8, 3, noi="h.hhs.", dmc="k..k.."); t += 24
    RISE = "d5:.5 e5 f#5 g5 a5 bb5 | c6:.5 d6:.5 c6:1 bb5:1"
    x = s.play('p1', t, seq(" | ".join([RISE]*4)), LEADB); lint(s, P, 'p1', t, x, tag='carol rise')
    harm(s, 'p1', 'p2', P, t+12, t+24, HARM, v=.7, ivs=(3,4))
    bassline(s, P, t, t+24, 3, [(0,.5,'R'),(.5,.5,'R'),(1,.5,'8'),(1.5,.5,'R'),(2,.5,'R'),(2.5,.5,'8')], TS)
    drums(s, t, 8, 3, noi=["h.hhs.","h.hhs.","h.hhs.","s.s.ss"], dmc=["k..k..","k..k..","k..k..","k.n.tu"]); t += 24; s.mark(t, 'l')
    # S4: polymetric development, keys climbing by minor thirds
    P.add("Gm9:12 Bbm9:12 C#m9:12 Em9:9 D7alt:3")
    cell = [N('bb5'), N('a5'), N('bb5'), N('g5')]
    for k, key in enumerate((0, 3, 6, 9)):
        for j in range(18 if k == 3 else 24): s.add('p1', t+k*12+j*.5, .5, cell[j % 4] + key, PLUCK)
        motif('p2', t+k*12, 3 if k == 3 else 4, BELL, tr=key, v=.7)
    s.play('p1', t+45, seq("d5:.5 eb5 f5 f#5 ab5 bb5"), LEADB)
    poly(t, t+48); drums(s, t, 16, 3, noi="h.hhs.", dmc="k....."); drums(s, t+45, 1, 3, noi="s.s.ss", dmc="k.n.tu"); t += 48; s.mark(t, 'l')
    # S5: climax, 6/8 against 3/4 against the bass's 4
    P.add(DESC); P.add("Gm:3 Gm/F:3 Em7b5:3 Ebmaj7#11:3 Cm9:3 Asusb9:3 Dsusb9:6")
    motif('p1', t, 8, LEADB); motif('p2', t, 8, HARM, tr=12, v=.8, text=U)
    x = s.play('p1', t+24, seq(TH2 + " | " + TH2), LEADB, tr=12); lint(s, P, 'p1', t+24, x, tag='carol climax')
    motif('p2', t+24, 8, HARM, tr=12, v=.7)
    poly(t, t+48); drums(s, t, 16, 3, noi="hxxhxx", dmc="k..n.."); drums(s, t+45, 1, 3, noi="S.s.ss", dmc="k.ttuu"); t += 48; s.mark(t+.5, 'l')
    # S6: the bell alone again, winding down
    P.add("Gm:24")
    for b in range(8): s.play('p1', t+b*3, seq(M), BELL, tr=12, v=1.0 - b*.09)
    echo(s, 'p1', 'p2', t, t+24, .75, ECHO, v=.5); s.add('tri', t, 24, 31, TL); s.add('noi', t, 1, 0, NK['c'])
    drums(s, t+3, 7, 3, noi="x.x.x.", v=.7); s.rit(t+12, t+24, 160, 96, 8); t += 24
    s.mark(t+1, 'e'); s.mark(72, 'l'); s.add('p1', t, 4, N('g6'), BELL); s.add('p2', t, 4, N('d6'), BELL, .6); s.add('tri', t, 3, 31, TL)
    return s
