import asyncio
from playwright.async_api import async_playwright
ST="(()=>{const g=window.__game;return {screen:g.screen,mode:g.mode,cur:g.cur,pm:g.pm&&g.pm.title,items:g.pm&&g.pm.items.map(i=>i[0]).join('/'),auto:g.pm&&g.pm.auto?1:0,paused:g.a.paused,t:+g.a.currentTime.toFixed(1),live:document.getElementById('live').textContent.slice(0,60),pad:document.getElementById('pad').className,G:g.G&&{date:Math.round(g.G.date),staff:g.G.staff,score:g.G.score,over:g.G.over,clear:g.G.clear}}})()"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg=await b.new_page(viewport={'width':900,'height':700}); errs=[]
        pg.on('pageerror', lambda e: errs.append('PAGEERROR '+str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(600)
        st=lambda: pg.evaluate(ST)
        fast="window.__game.a.defaultPlaybackRate=16;window.__game.a.playbackRate=16"
        # game: stage 7 to its end, then let the countdown run
        await pg.keyboard.press('ArrowDown'); await pg.keyboard.press('Enter')
        for i in range(7): await pg.keyboard.press('ArrowDown')
        s=await st(); print('selected:',s['live'])
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(400); await pg.evaluate(fast)
        # keep the date alive
        for i in range(14):
            await pg.wait_for_timeout(500); s=await st()
            if s['pm']: break
            await pg.evaluate("window.__game.G.date=80")
        print('ended ->',s['pm'],s['items'],s['auto'],s['G'],'|',s['live']); await pg.screenshot(path='t4_clear.png')
        await pg.evaluate("window.__game.a.defaultPlaybackRate=1")
        await pg.wait_for_timeout(4000); s=await st(); print('4s later ->',s['cur'],s['pm'])
        await pg.wait_for_timeout(6000); s=await st(); print('10s later ->',s['cur'],s['pm'],s['paused'],s['G'])
        # hover cancels the countdown
        await pg.evaluate(fast)
        for i in range(16):
            await pg.wait_for_timeout(500); s=await st()
            if s['pm']: break
            await pg.evaluate("window.__game.G.date=80")
        await pg.evaluate("window.__game.a.defaultPlaybackRate=1")
        print('ended again ->',s['pm'],s['cur'])
        await pg.keyboard.press('ArrowDown'); await pg.wait_for_timeout(10500); s=await st(); print('after arrow + 10s ->',s['cur'],s['pm'],s['auto'])
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300); s=await st(); print('enter on stage select ->',s['screen'],s['live'])
        # last stage in game mode
        await pg.keyboard.press('ArrowDown'); print((await st())['live'])
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(400); await pg.evaluate(fast)
        for i in range(20):
            await pg.wait_for_timeout(500); s=await st()
            if s['pm']: break
            await pg.evaluate("window.__game.G&&(window.__game.G.date=80)")
        print('last stage ->',s['pm'],s['items'],s['auto']); await pg.screenshot(path='t4_end.png')
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300); print(' ->',(await st())['screen'])
        # listen mode: stage 10 ends, album over
        box=await pg.locator('#scene').bounding_box()
        def xy(x,y): return (box['x']+x/256*box['width'], box['y']+y/240*box['height'])
        await pg.mouse.click(*xy(60,224)); await pg.wait_for_timeout(200)
        await pg.mouse.click(*xy(100,30)); await pg.wait_for_timeout(200); print('mode ->',(await st())['mode'])
        await pg.mouse.click(*xy(100,47+9*17+3)); await pg.wait_for_timeout(500); await pg.evaluate(fast)
        s=await st(); print('listen stage',s['cur'],s['paused'],s['pad'])
        await pg.wait_for_timeout(9000); s=await st(); print('listen end ->',s['cur'],s['pm'],s['items'],s['paused'])
        await pg.screenshot(path='t4_theend.png')
        print('errors',errs[:6]); await b.close()
asyncio.run(main())
