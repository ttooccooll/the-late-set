# Film the game on the fake clock: one low-res frame per logic step (20 a second), saved per scene with what was on screen.
import asyncio, sys, json, base64, pickle, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from playwright.async_api import async_playwright
import sim
MODE = sys.argv[1]                    # story | date
OUT = HERE + '/cap_' + MODE; os.makedirs(OUT, exist_ok=True)
STEP = """(n)=>{const g=window.__game,out=[];for(let i=0;i<n;i++){
  if(window.__bot)window.__bot();
  __adv(50);const G=g.G;
  out.push([g.off.toDataURL('image/png').slice(22),g.cur,+g.a.currentTime.toFixed(3),g.a.paused?0:1,g.pm?g.pm.title:'',g.screen,G?[G.hold.clap||g.a.currentTime<G.until.clap?1:0,G.hold.woot||g.a.currentTime<G.until.woot?1:0,G.hold.talk||g.a.currentTime<G.until.talk?1:0,Math.round(G.date),Math.round(G.staff),G.score]:null]);
  if(window.__stop&&window.__stop())break}return out}"""
key = lambda k: "document.dispatchEvent(new KeyboardEvent('keydown',{key:'%s'}))" % k
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await sim.open_game(b, seed=20261224, sfxlen=(40 if MODE == 'story' else 1260), kind='wav')
        frames = []; t0 = time.time()
        async def run(n):
            left = n
            while left > 0:
                got = await pg.evaluate(STEP, min(100, left)); frames.extend(got); left -= len(got)
                if len(got) < min(100, left + len(got)): return True
            return False
        if MODE == 'story':
            await run(44); await pg.evaluate(key('ArrowRight')); await run(22); await pg.evaluate(key('Enter'))
            await pg.evaluate("window.__stop=()=>!!(window.__game.pm&&window.__game.pm.title==='THE END')")
            while not await run(2000): print(len(frames), round(time.time() - t0), flush=True)
            await pg.evaluate("window.__stop=null"); await run(200)
        alog = await pg.evaluate("window.__alog")
        sfx = await pg.evaluate("""async()=>{if(!window.__oac)return '';const b=await window.__oac.startRendering(),d=b.getChannelData(0);let last=0;for(let i=0;i<d.length;i++)if(d[i]!==0)last=i;
            const n=Math.min(d.length,last+4410),o=new Int16Array(n);for(let i=0;i<n;i++)o[i]=Math.max(-32768,Math.min(32767,Math.round(d[i]*32767)));
            const u=new Uint8Array(o.buffer);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)}""")
        open(OUT + '/sfx.raw', 'wb').write(base64.b64decode(sfx))
        json.dump(alog, open(OUT + '/alog.json', 'w'))
        # scenes: the title, then one per tune, then whatever follows the last note
        plays = [e for e in alog if e['ev'] == 'play' and e['pos'] == 0]
        cuts = [0] + [int(round(e['t'] / 50)) - 1 for e in plays]
        ended = [i for i, f in enumerate(frames) if f[4] in ('THE END', 'YOU CLOSED THE PLACE')]
        if ended: cuts.append(ended[0])
        cuts.append(len(frames))
        for k in range(len(cuts) - 1):
            fr = frames[cuts[k]:cuts[k + 1]]
            pickle.dump({'start': cuts[k], 'png': [base64.b64decode(f[0]) for f in fr], 'meta': [f[1:] for f in fr]}, open(OUT + '/scene%02d.pkl' % k, 'wb'))
        print('frames', len(frames), 'scenes', len(cuts) - 1, 'cuts', cuts, 'errs', pg.errs[:3], 'sfx bytes', len(sfx) * 3 // 4, round(time.time() - t0), flush=True)
        await b.close()
asyncio.run(main())
