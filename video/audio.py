# The sound track: each tune's lossless render placed where the fake clock started it, plus the game's own sound effects.
import sys, json, wave, numpy as np, subprocess, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MODE = sys.argv[1]; CAP = HERE + '/cap_' + MODE; SR = 44100
alog = json.load(open(CAP + '/alog.json')); total = float(sys.argv[2])
mix = np.zeros(int(total * SR) + SR, np.float32)
def put(x, at, g=1.0):
    i = int(round(at * SR)); 
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), len(mix) - i); mix[i:i + n] += x[:n] * g
for k, e in enumerate(alog):
    if e['ev'] != 'play': continue
    w = wave.open(ROOT + '/out/' + e['f'].replace('.mp3', '.wav')); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32768
    stop = next((s['t'] for s in alog[k + 1:] if s['ev'] == 'stop'), None)
    x = x[int(e['pos'] * SR):]
    if stop is not None: x = x[:int((stop - e['t']) / 1000 * SR) + 1]
    put(x, e['t'] / 1000 - .025); print(e['f'], 'at %.3f' % (e['t'] / 1000 - .025), 'for %.2f s' % (len(x) / SR))
sfx = np.frombuffer(open(CAP + '/sfx.raw', 'rb').read(), '<i2').astype(np.float32) / 32768
put(sfx, -.05, float(os.environ.get('SFXGAIN', '1.0'))); print('sfx %.1f s, peak %.3f' % (len(sfx) / SR, np.abs(sfx).max() if len(sfx) else 0))
mix = mix[:int(total * SR)]; print('peak %.3f' % np.abs(mix).max())
mix = np.clip(mix, -1, 1)
with wave.open(CAP + '/mix.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
