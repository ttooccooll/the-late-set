import asyncio, sys, json
from playwright.async_api import async_playwright
ST="(()=>{const g=window.__game;return {screen:g.screen,mode:g.mode,cur:g.cur,pm:g.pm&&g.pm.title,items:g.pm&&g.pm.items.map(i=>i[0]).join('/'),paused:g.a.paused,t:+g.a.currentTime.toFixed(1),live:document.getElementById('live').textContent.slice(0,60),pad:document.getElementById('pad').className,G:g.G&&{date:Math.round(g.G.date),staff:g.G.staff,score:g.G.score,over:g.G.over,clear:g.G.clear}}})()"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()   # normal autoplay policy
        # ---------- A: touch phone ----------
        ctx=await b.new_context(viewport={'width':390,'height':760},has_touch=True,is_mobile=True)
        pg=await ctx.new_page(); errs=[]
        pg.on('console', lambda m: errs.append(m.text) if m.type in('error',) else None)
        pg.on('pageerror', lambda e: errs.append('PAGEERROR '+str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(800)
        st=lambda: pg.evaluate(ST)
        box=await pg.locator('#scene').bounding_box(); print('title box',box)
        def xy(x,y): return (box['x']+x/256*box['width'], box['y']+y/240*box['height'])
        # untrusted start -> play() refused -> READY overlay
        await pg.evaluate("window.__game.a.play=()=>Promise.reject(new DOMException('no','NotAllowedError'));document.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter'}))"); await pg.wait_for_timeout(500)
        await pg.evaluate("delete window.__game.a.play")
        s=await st(); print('untrusted start:',s['pm'],s['paused'],s['pad'])
        box=await pg.locator('#scene').bounding_box(); print('play box',box)
        hits=await pg.evaluate("window.__game.HIT.map(h=>[h.x,h.y,h.w,h.h])")
        await pg.touchscreen.tap(*xy(128,hits[0][1]+6)); await pg.wait_for_timeout(1500)
        s=await st(); print('tap START:',s['pm'],s['paused'],s['t'])
        # tap pad buttons: one action each
        for bid in ['#b1','#b2','#b3']:
            g0=(await st())['G']; bb=await pg.locator(bid).bounding_box(); await pg.touchscreen.tap(bb['x']+30,bb['y']+20); await pg.wait_for_timeout(700); g1=(await st())['G']
            print(' tap',bid,'staff',g0['staff'],'->',g1['staff'],'date',g0['date'],'->',g1['date'],(await st())['live'])
        await pg.wait_for_timeout(3500)
        for bid in ['#b1','#b3']:
            g0=(await st())['G']; bb=await pg.locator(bid).bounding_box(); await pg.touchscreen.tap(bb['x']+30,bb['y']+20); await pg.wait_for_timeout(700); g1=(await st())['G']
            print(' tap',bid,'staff',g0['staff'],'->',g1['staff'],'date',g0['date'],'->',g1['date'],(await st())['live'])
        # hidden tab pauses the game
        await pg.evaluate("Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))"); await pg.wait_for_timeout(200)
        s=await st(); print('hidden ->',s['pm'],s['paused'])
        await pg.evaluate("Object.defineProperty(document,'hidden',{value:false,configurable:true})")
        hits=await pg.evaluate("window.__game.HIT.map(h=>[h.x,h.y,h.w,h.h])")
        await pg.touchscreen.tap(*xy(128,hits[0][1]+6)); await pg.wait_for_timeout(600); s=await st(); print('tap RESUME ->',s['pm'],s['paused'])
        # jump near the end: stage clear, countdown, auto-advance
        await pg.evaluate("window.__game.a.currentTime=window.__game.a.duration-2.5"); await pg.wait_for_timeout(3500)
        s=await st(); print('ended ->',s['pm'],s['items'],s['G'],s['live'])
        await pg.screenshot(path='t3_clear.png')
        await pg.wait_for_timeout(9500); s=await st(); print('auto ->',s['cur'],s['pm'],s['paused'],s['t'],s['G'])
        # get thrown out: talk repeatedly
        await pg.wait_for_timeout(5500)
        await pg.evaluate("window.__game.G.tut=null;window.__game.G.staff=3")      # out of the practice round, where nobody can be thrown out, and close to the edge
        for i in range(8):
            bb=await pg.locator('#b3').bounding_box(); await pg.touchscreen.tap(bb['x']+30,bb['y']+20); await pg.wait_for_timeout(1400)
            s=await st()
            if s['pm']: break
        print('thrown out ->',s['pm'],s['items'],s['G'],s['paused'])
        await pg.screenshot(path='t3_over.png')
        hits=await pg.evaluate("window.__game.HIT.map(h=>[h.x,h.y,h.w,h.h])")
        await pg.touchscreen.tap(*xy(128,hits[0][1]+6)); await pg.wait_for_timeout(800); s=await st(); print('try again ->',s['cur'],s['pm'],s['paused'],s['G'])
        # date leaves: wait with no talk (speed up)
        await pg.evaluate("window.__game.G.tut=null;window.__game.a.playbackRate=4"); await pg.wait_for_timeout(19000); s=await st(); print('date gone ->',s['pm'],s['G'],s['t'])
        hits=await pg.evaluate("window.__game.HIT.map(h=>[h.x,h.y,h.w,h.h])")
        await pg.touchscreen.tap(*xy(128,hits[3][1]+6)); await pg.wait_for_timeout(500); s=await st(); print('title ->',s['screen'],s['pad'],s['paused'])
        box2=await pg.locator('#scene').bounding_box(); print('title box again',box2)
        print('errors',errs[:6])
        await ctx.close()
        # ---------- B: last stage in listen mode ends ----------
        pg=await b.new_page(viewport={'width':900,'height':700}); errs=[]
        pg.on('pageerror', lambda e: errs.append('PAGEERROR '+str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(600)
        await pg.keyboard.press('ArrowRight'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(800)
        await pg.keyboard.press('ArrowLeft'); await pg.wait_for_timeout(1200)   # stage 10
        s=await pg.evaluate(ST); print('listen 10:',s['cur'],s['paused'])
        await pg.evaluate("window.__game.a.currentTime=window.__game.a.duration-1.5"); await pg.wait_for_timeout(2500)
        s=await pg.evaluate(ST); print('end of album ->',s['pm'],s['items'])
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300); print(' ->',(await pg.evaluate(ST))['screen'])
        # stage 9 -> 10 rollover in listen mode
        await pg.keyboard.press('ArrowRight'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(600)
        await pg.evaluate("window.__game.a.currentTime=window.__game.a.duration-1.5"); await pg.wait_for_timeout(3000)
        s=await pg.evaluate(ST); print('listen 1 ended ->',s['cur'],s['paused'],s['pm'],s['t'])
        print('errors',errs[:6]); await b.close()
asyncio.run(main())
