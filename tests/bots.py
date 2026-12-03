import asyncio, sys, json
from playwright.async_api import async_playwright
BOT="""
(cfg)=>{const g=window.__game;g.lvl=cfg.lvl||0;g.a.defaultPlaybackRate=4;g.a.playbackRate=4;window.__log=[];let seen=new Set(),minD=100,minS=100,stage=-1,rnd=(()=>{let s=cfg.seed;return()=>{s=(s*16807)%2147483647;return s/2147483647}})();
 let plan={},useWin={},held=null,relAt=0,talking=false;
 setInterval(()=>{const G=g.G;if(g.screen!=='play')return;
  if(g.pm){ held=null;talking=false; if(G&&(G.clear||G.over)&&!window.__done){ if(!seen.has('end'+g.cur+G.score)){seen.add('end'+g.cur+G.score);window.__log.push({stage:g.cur+1,res:G.over||'clear',info:g.pm.info.join(' | '),date:Math.round(G.date),staff:Math.round(G.staff),minD:Math.round(minD),minS:Math.round(minS),t:+g.a.currentTime.toFixed(1)});minD=100;minS=100;
      if(G.over||g.cur===9){window.__done=true}else{document.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter'}))}}} return}
  if(!G)return;const now=g.a.currentTime;if(stage!==g.cur){stage=g.cur;held=null;talking=false}minD=Math.min(minD,G.date);minS=Math.min(minS,G.staff);
  if(held&&now>=relAt){g.up(held);held=null}
  g.CUES.forEach((c,i)=>{const k=g.cur+'-'+i,l=c.k==='l';if(!(k in plan)){plan[k]=rnd()<cfg.hit?c.t+(l?0.45+rnd()*0.8:-0.2+rnd()*1.1):null}
    if(plan[k]!==null&&c.s===0&&!held&&now>=plan[k]&&now<c.t+g.L.win-.1){held=l?'woot':'clap';g.down(held);relAt=Math.min(now+(cfg.holdfor||1.2)*(0.6+rnd()),c.t+(l?g.L.win:g.L.win+.8))}});
  let want=false;
  g.OW.forEach((o,i)=>{const k=g.cur+'w'+i+Math.round(o.t0*10);if(!(k in useWin))useWin[k]=rnd()<cfg.win;if(useWin[k]&&now>o.t0+0.6+cfg.react&&now<o.t1-0.1&&G.date<97)want=true});
  if(cfg.panic&&((G.date<cfg.panic&&G.loud>.55)||G.date<8))want=true;
  if(cfg.chatty&&g.L&&G.staff>cfg.chatty&&G.date<60&&G.loud>.7)want=true;
  if(want&&!talking){g.down('talk');talking=true}else if(!want&&talking){g.up('talk');talking=false}
 },20)}
"""
async def run(b,name,cfg):
    pg = await b.new_page(viewport={'width':390,'height':760})
    errs=[]
    pg.on('console', lambda m: errs.append(m.text) if m.type in('error',) else None)
    pg.on('pageerror', lambda e: errs.append('PAGEERROR '+str(e)))
    await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(800)
    await pg.evaluate(BOT,cfg)
    await pg.keyboard.press('Enter')
    for i in range(420):
        await pg.wait_for_timeout(1000)
        if await pg.evaluate("!!window.__done"): break
    log=await pg.evaluate("window.__log")
    print('==',name,cfg)
    for l in log: print('  ',l)
    print('   errors',errs[:5],'run',await pg.evaluate('JSON.stringify(window.__game.RUN)'),'stamps',await pg.evaluate('JSON.stringify(window.__game.SAVE.st)'),'top',await pg.evaluate('JSON.stringify(window.__game.SAVE.top)'))
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
        await asyncio.gather(
          run(b,'average first date',dict(seed=11,hit=.6,win=.7,react=1.2,panic=30,lvl=0)),
          run(b,'diligent second date',dict(seed=7,hit=.9,win=1,react=.8,panic=25,lvl=1)),
          run(b,'diligent anniversary',dict(seed=7,hit=.9,win=1,react=.8,panic=30,lvl=2)))
        await b.close()
asyncio.run(main())
