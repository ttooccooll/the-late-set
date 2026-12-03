# Lay out each filmed frame at 1920x1080: the game on its TV screen at four times size, and beside it the set list and
# one oscilloscope strip per chip channel. Encodes one file per scene.
import sys, os, io, pickle, json, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MODE = sys.argv[1]; CAP = HERE + '/cap_' + MODE; OUT = HERE + '/out_' + MODE; os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080; SX, SY, SW, SH = 64, 60, 1024, 960; PX = 1166; PR = 1862
K, WH, LG, DG, GD, RD, GR, PK, PKD, NV, PU, CY = '#000000', '#FCFCFC', '#BCBCBC', '#7C7C7C', '#F8B800', '#F83800', '#00A800', '#F878F8', '#940084', '#0000BC', '#6844FC', '#3CBCFC'
TXT = [["DOORS OPEN", "DECK THE HALLS"], ["JINGLE STEPS", "JINGLE BELLS"], ["ICE CAVERN", "O COME, O COME, EMMANUEL"], ["SNOWFIELD AT NIGHT", "SILENT NIGHT"], ["CLOCK TOWER", "CAROL OF THE BELLS"],
       ["DESERT CARAVAN", "WE THREE KINGS"], ["CANDY CASTLE", "DANCE OF THE SUGAR PLUM FAIRY"], ["MIRROR WORLD", "JOY TO THE WORLD"], ["LAST CALL", "GOD REST YE MERRY, GENTLEMEN"], ["CLOSING TIME", "AULD LANG SYNE"]]
DUR = [float(subprocess.check_output(['ffprobe', '-v', '0', '-show_entries', 'format=duration', '-of', 'csv=p=0', ROOT + '/out/%02d.wav' % n])) for n in range(1, 11)]
ps = lambda s: ImageFont.truetype(HERE + '/fonts/press-start-2p.ttf', s)
vt = lambda s: ImageFont.truetype(HERE + '/fonts/vt323.ttf', s)
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
CH = [('SAX', PU), ('PIANO', GR), ('BASS', WH), ('DRUMS', RD)]
SCY, SCP, SCH, SCX, SCN = 760, 56, 48, PX + 112, 146        # scope strips: top, pitch, height, left, columns (4 px each)
LISTY, ROW = 262, 46

def base(cur, show_inputs=False):
    """The frame without the moving parts, for one current track (-1 none yet, 10 all played)."""
    im = Image.new('RGB', (W, H), K); d = ImageDraw.Draw(im); d.fontmode = '1'
    # the TV: a faint glow, a ring and a bezel, as on the site
    glow = Image.new('RGB', (W, H), K); ImageDraw.Draw(glow).rounded_rectangle((SX - 10, SY - 10, SX + SW + 10, SY + SH + 10), 22, fill=(12, 38, 52))
    im = Image.blend(im, glow.filter(ImageFilter.GaussianBlur(22)), 1.0); d = ImageDraw.Draw(im); d.fontmode = '1'
    d.rounded_rectangle((SX - 8, SY - 8, SX + SW + 7, SY + SH + 7), 20, fill='#383838'); d.rounded_rectangle((SX - 6, SY - 6, SX + SW + 5, SY + SH + 5), 18, fill='#1c1c1c')
    d.rounded_rectangle((SX, SY, SX + SW - 1, SY + SH - 1), 12, fill=K)
    # the name, as on the title screen
    d.text((PX + 4, 84 + 4), 'THE', font=ps(24), fill=NV); d.text((PX, 84), 'THE', font=ps(24), fill=WH)
    t = 'CHRISTMAS EVE'; d.text((PR - d.textlength(t, font=ps(16)), 90), t, font=ps(16), fill=GD)
    d.text((PX + 5, 128 + 5), 'LATE SET', font=ps(64), fill=PKD); d.text((PX, 128), 'LATE SET', font=ps(64), fill=PK)
    d.line((PX, 240, PR, 240), fill='#383838', width=2)
    for i, (name, carol) in enumerate(TXT):
        y = LISTY + i * ROW; on = i == cur; done = i < cur
        d.text((PX + 28, y), '%02d %s' % (i + 1, name), font=ps(16), fill=GD if on else DG if done else WH)
        d.text((PX + 76, y + 18), carol, font=vt(24), fill=GR if on else '#585858' if done else DG)
        t = '%d:%02d' % (DUR[i] // 60, DUR[i] % 60); d.text((PR - d.textlength(t, font=ps(16)), y), t, font=ps(16), fill=GD if on else DG if done else LG)
    d.line((PX, SCY - 22, PR, SCY - 22), fill='#383838', width=2)
    for i, (lab, col) in enumerate(CH):
        y = SCY + i * SCP; d.text((PX, y + 16), lab, font=ps(16), fill=col)
        d.line((SCX, y + SCH // 2, SCX + SCN * 4 - 1, y + SCH // 2), fill='#202020', width=4)
    d.line((PX, 988, PR, 988), fill='#383838', width=2)
    d.text((PX, 1012), 'PLAY IT FREE', font=ps(16), fill=LG); t = 'THELATESET.XYZ'; d.text((PR - d.textlength(t, font=ps(16)), 1012), t, font=ps(16), fill=GD)
    return np.array(im)

# what the site lays over the picture tube: scan lines, darker corners, a little gloss, and the tube's rounded corners
def tube():
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    m = np.ones((SH, SW), np.float32); m[0::3] *= 1 - .2
    r = np.sqrt(((xx - SW / 2) / (SW / 2 * 2 ** .5)) ** 2 + ((yy - SH / 2) / (SH / 2 * 2 ** .5)) ** 2)
    m *= 1 - .4 * np.clip((r - .6) / .4, 0, 1)
    e = np.minimum.reduce([xx, yy, SW - 1 - xx, SH - 1 - yy]); m *= 1 - .5 * np.clip(1 - e / 14, 0, 1) ** 2
    mask = Image.new('L', (SW, SH), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, SW - 1, SH - 1), 12, fill=255); m *= np.array(mask) / 255.0
    gl = np.clip(1 - ((xx / SW + yy / SH) / 2) / .36, 0, 1) * .07 * 255 * (np.array(mask) / 255.0)
    return (m * 256).astype(np.uint16)[:, :, None], gl.astype(np.uint16)[:, :, None]
TM, TG = tube()

def screen(png):
    """The 256x240 picture at four times size with the same colour bleed the game draws."""
    a = np.array(Image.open(io.BytesIO(png)).convert('RGB')); b = np.repeat(a, 4, axis=1).astype(np.int16)        # 240 x 1024
    for sh, al in ((2, 123), (-2, 67), (5, 67)):                                                          # lighten, at .48 .26 .26, as on a desktop screen
        s = np.empty_like(b)
        if sh > 0: s[:, sh:] = b[:, :-sh]; s[:, :sh] = b[:, :sh]
        else: s[:, :sh] = b[:, -sh:]; s[:, sh:] = b[:, sh:]
        b += ((np.maximum(b, s) - b) * al) >> 8
    big = np.repeat(b.astype(np.uint16), 4, axis=0)
    return np.minimum((big * TM >> 8) + TG, 255).astype(np.uint8)

def scope(sig, pos, gain):
    """A 20 ms slice of one channel as a chunky trace, started on a rising edge so it holds still."""
    n = 882; c = int(pos * 44100)
    if c < 2000 or c + n + 1200 >= len(sig): return None
    w = sig[c - 600:c + 600]; z = np.nonzero((w[:-1] < 0) & (w[1:] >= 0))[0]
    c0 = c - 600 + int(z[np.argmin(np.abs(z - 600))]) if len(z) else c
    y = sig[c0:c0 + n][(np.arange(SCN) * n / SCN).astype(int)] * gain
    if np.abs(y).max() < .02: return None
    return np.clip(np.round(5.5 - np.clip(y, -1, 1) * 5.5), 0, 11).astype(int)          # 12 rows of 4 px

def draw_scopes(fr, stems, gains, pos):
    for i, (lab, col) in enumerate(CH):
        r = scope(stems[i], pos, gains[i]) if stems is not None else None
        if r is None: continue
        y0 = SCY + i * SCP; c = rgb(col); lo = np.minimum(r, np.roll(r, 1)); hi = np.maximum(r, np.roll(r, 1)); lo[0] = hi[0] = r[0]
        cell = np.zeros((12, SCN), bool); rows = np.arange(12)[:, None]; cell[(rows >= lo[None, :]) & (rows <= hi[None, :])] = True
        m = np.repeat(np.repeat(cell, 4, axis=0), 4, axis=1); reg = fr[y0:y0 + 48, SCX:SCX + SCN * 4]; reg[m] = c

def snow(fr, f):
    af = f >> 1
    for i in range(34):
        y = (i * 37 + af * (1 + (i % 3))) % 270; x = (i * 61 + int(round(5 * np.sin((af + i * 9) / 14)))) % 178
        X, Y = PX + x * 4 - 8, y * 4
        if X + 12 <= W and Y + 12 <= H and Y >= 8 and X > SX + SW + 48 and not fr[Y - 8:Y + 12, X - 8:X + 12].any(): fr[Y:Y + 4, X:X + 4] = rgb(WH if i % 5 else '#A4E4FC')

def encode(name, n_frames, make, fade_out=0):
    """make(i) gives frame i (20 a second); every frame is shown three times for 60 a second."""
    tmp = OUT + '/tmp_' + name + '.mp4'
    vf = 'scale=out_color_matrix=bt709:out_range=tv:flags=neighbor,format=yuv420p,fps=60'
    if fade_out: vf += ',fade=t=out:st=%.3f:d=%.3f' % (n_frames / 20 - fade_out, fade_out)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-framerate', '20', '-i', '-',
                          '-vf', vf, '-c:v', 'libx264', '-preset', os.environ.get('PRESET', 'veryfast'), '-crf', '17', '-g', '120', '-pix_fmt', 'yuv420p',
                          '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-video_track_timescale', '15360', tmp], stdin=subprocess.PIPE)
    for i in range(n_frames): p.stdin.write(make(i).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, OUT + '/' + name + '.mp4')
    else: raise SystemExit('ffmpeg failed on ' + name)

def story_frame(sc, i, bases, stems, gains):
    cur, t, playing, pm, scr = sc['meta'][i][:5]; f = sc['start'] + i + 1
    k = -1 if scr != 'play' else 10 if (pm == 'THE END') else cur
    fr = bases[k].copy(); fr[SY:SY + SH, SX:SX + SW] = np.where(TM > 0, screen(sc['png'][i]), fr[SY:SY + SH, SX:SX + SW])
    if 0 <= k < 10:
        if (f >> 2) & 3: ImageDraw.Draw(im := Image.fromarray(fr[LISTY + k * ROW:LISTY + k * ROW + 16, PX:PX + 20])).text((0, 0), '>', font=ps(16), fill=RD); fr[LISTY + k * ROW:LISTY + k * ROW + 16, PX:PX + 20] = np.array(im)
        if playing: draw_scopes(fr, stems, gains, t)
    snow(fr, f)
    return fr

def load_stems(n):
    s = np.load(HERE + '/stem%02d.npy' % n); g = []
    for c in s:
        m = np.abs(c[44100:]); m = m[m > .004]; g.append(.85 / max(1e-4, float(np.percentile(m, 92)) if len(m) else 1))
    return s, g

if __name__ == '__main__':
    bases = {k: base(k) for k in range(-1, 11)}
    scenes = sorted(x for x in os.listdir(CAP) if x.startswith('scene'))
    if len(sys.argv) > 2 and sys.argv[2] == 'preview':
        # a few whole frames at full size, to look at before the long render
        for spec in sys.argv[3:]:
            si, fi = [int(x) for x in spec.split(':')]; sc = pickle.load(open(CAP + '/' + scenes[si], 'rb')); fi = min(fi, len(sc['png']) - 1)
            st = load_stems(sc['meta'][fi][0] + 1) if sc['meta'][fi][4] == 'play' and sc['meta'][fi][0] >= 0 else (None, None)
            Image.fromarray(story_frame(sc, fi, bases, st[0], st[1])).save(HERE + '/preview_%s_%d_%d.png' % (MODE, si, fi))
        raise SystemExit
    todo = [int(x) for x in sys.argv[2:]] or range(len(scenes))
    for si in todo:
        if os.path.exists(OUT + '/scene%02d.mp4' % si) and not sys.argv[2:]: continue
        sc = pickle.load(open(CAP + '/' + scenes[si], 'rb')); n = min(len(sc['png']), int(os.environ.get('LIMIT', 10 ** 9)))
        cur = sc['meta'][n // 2][0]; st = load_stems(cur + 1) if sc['meta'][n // 2][4] == 'play' and cur >= 0 else (None, None)
        encode('scene%02d' % si, n, lambda i: story_frame(sc, i, bases, st[0], st[1]), fade_out=1.5 if si == len(scenes) - 1 else 0)
        print('scene', si, n, 'frames', flush=True)
