# Scripted players on the fake clock: ten tunes in a few seconds each.
import asyncio, sys, json
import os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from playwright.async_api import async_playwright
import sim
BOT = """
(cfg)=>{const g=window.__game;g.lvl=cfg.lvl||0;const log=[];let seen=new Set(),minD=100,minS=100,stage=-1,s=cfg.seed,rnd=()=>{s=(s*48271)%2147483647;return s/2147483647};
 let plan={},useWin={},held=null,relAt=0,talking=false,done=false,low=false,steps=0,talkS=0,bandS=0;
 const key=k=>document.dispatchEvent(new KeyboardEvent('keydown',{key:k}));
 key('Enter');
 while(!done&&steps<400000){__adv(50);steps++;const G=g.G;if(g.screen!=='play')continue;
  if(g.pm){held=null;talking=false;if(G&&(G.clear||G.over)){const k='end'+g.cur+G.score;if(!seen.has(k)){seen.add(k);log.push({stage:g.cur+1,res:G.over||'clear',info:g.pm.info[0],date:Math.round(G.date),staff:Math.round(G.staff),minD:Math.round(minD),minS:Math.round(minS),talk:Math.round(talkS),band:Math.round(bandS),oops:G.oops});minD=100;minS=100;talkS=0;bandS=0;
     if(G.over||g.cur===9)done=true;else key('Enter')}}continue}
  if(!G)continue;const now=g.a.currentTime;if(stage!==g.cur){stage=g.cur;held=null;talking=false}minD=Math.min(minD,G.date);minS=Math.min(minS,G.staff);
  if(held&&now>=relAt){g.up(held);held=null}
  g.CUES.forEach((c,i)=>{const k=g.cur+'-'+i,l=c.k==='l';if(!(k in plan))plan[k]=rnd()<cfg.hit?c.t+(l?0.8+rnd()*2.2:-0.2+rnd()*1.1):null;
    if(plan[k]!==null&&c.s===0&&!held&&now>=plan[k]&&now<c.t+(l?g.L.ww:g.L.win)-.1){held=l?'woot':'clap';g.down(held);relAt=Math.min(now+(cfg.holdfor||1.2)*(0.6+rnd()),c.t+(l?g.L.ww:g.L.win+.8))}});
  let want=false;const os=g.ownerState(now);
  g.OW.forEach((o,i)=>{const k=g.cur+'w'+i+Math.round(o.t0*10);if(!(k in useWin))useWin[k]=rnd()<cfg.win;if(useWin[k]&&now>o.t0+0.6+cfg.react&&now<o.t1-0.1&&G.date<97&&!(cfg.aware&&G.hear&&G.date>cfg.aware)&&!(cfg.aware&&g.CUES.some(c=>c.k==='l'&&c.m&&now>=c.t-.4&&now<=c.t+2.4)))want=true});
  if(G.date<cfg.panic)low=true;else if(G.date>cfg.panic+18)low=false;
  if(low&&(os.away||G.loud>.7||G.date<10)&&!(cfg.aware&&G.date>=10&&g.CUES.some(c=>c.k==='l'&&c.m&&now>=c.t-.4&&now<=c.t+2.4)))want=true;
  if(want&&!talking){g.down('talk');talking=true}else if(!want&&talking){g.up('talk');talking=false}
  if(talking){talkS+=.05;if(os.away&&G.hear)bandS+=.05}}
 return {log:log,run:g.RUN,stamps:g.SAVE.st,steps:steps}}
"""
SETS = [('average first date, never learns', dict(seed=11, hit=.6, win=.7, react=1.2, panic=30, lvl=0)),
        ('average first date, heeds the band', dict(seed=11, hit=.6, win=.7, react=1.2, panic=30, lvl=0, aware=45)),
        ('sloppy first date', dict(seed=5, hit=.5, win=.6, react=1.5, panic=25, lvl=0, aware=40)),
        ('diligent first date', dict(seed=7, hit=.9, win=1, react=.8, panic=25, lvl=0, aware=50)),
        ('average second date', dict(seed=3, hit=.7, win=.8, react=1.0, panic=30, lvl=1, aware=45)),
        ('diligent second date', dict(seed=7, hit=.9, win=1, react=.8, panic=25, lvl=1, aware=50)),
        ('diligent anniversary', dict(seed=7, hit=.9, win=1, react=.8, panic=30, lvl=2, aware=50)),
        ('talker only', dict(seed=9, hit=0, win=1, react=.6, panic=40, lvl=0))]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for seed in ([int(x) for x in sys.argv[1:]] or [7]):
            for name, cfg in SETS:
                pg = await sim.open_game(b, seed=seed * 131 + 1, still=True)
                r = await pg.evaluate(BOT, dict(cfg, seed=cfg['seed'] * seed))
                last = r['log'][-1] if r['log'] else {}
                print('%-36s seed %d: %s at stage %s | %s' % (name, seed, last.get('res'), last.get('stage'), ' '.join('%d:%s%d/%d' % (l['stage'], l['info'][6:7], l['minD'], l['minS']) for l in r['log'])), pg.errs[:2] or '', flush=True)
                await pg.close()
        await b.close()
asyncio.run(main())
