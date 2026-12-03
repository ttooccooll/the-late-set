import asyncio
from playwright.async_api import async_playwright
G="(()=>{const g=window.__game,G=g.G;return G&&{date:+G.date.toFixed(1),staff:+G.staff.toFixed(1),hits:G.hits,t:+g.a.currentTime.toFixed(1),loud:+G.loud.toFixed(2),msg:G.msg.slice(0,60),on:document.getElementById('b3').className}})()"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx=await b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
        pg=await ctx.new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append('PAGEERROR '+str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(700)
        box=await pg.locator('#scene').bounding_box(); print('title box',box)
        def xy(x,y): return (box['x']+x/256*box['width'], box['y']+y/240*box['height'])
        # stage select on touch: first tap picks, second starts
        await pg.touchscreen.tap(*xy(60,224)); await pg.wait_for_timeout(300)
        await pg.touchscreen.tap(*xy(100,47+2*17+3)); await pg.wait_for_timeout(300); print('first tap ->',await pg.evaluate("window.__game.screen"),'|',await pg.evaluate("document.getElementById('live').textContent"))
        await pg.touchscreen.tap(*xy(100,47+2*17+3)); await pg.wait_for_timeout(1200); print('second tap ->',await pg.evaluate("window.__game.screen"),await pg.evaluate("window.__game.cur"))
        await pg.wait_for_timeout(4500)   # past the warm-up
        bb=await pg.locator('#b3').bounding_box(); print('talk button',round(bb['width']),'x',round(bb['height']))
        cdp=await ctx.new_cdp_session(pg)
        async def touch(kind,x,y): await cdp.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':[{'x':x,'y':y}] if kind!='touchEnd' else []})
        g0=await pg.evaluate(G); print('before hold',g0)
        await touch('touchStart',bb['x']+40,bb['y']+30); await pg.wait_for_timeout(1000); g1=await pg.evaluate(G); print('holding talk 1s',g1)
        await pg.wait_for_timeout(1000); g2=await pg.evaluate(G); print('holding talk 2s',g2)
        await touch('touchEnd',0,0); await pg.wait_for_timeout(1200); g3=await pg.evaluate(G); print('released    ',g3)
        await pg.screenshot(path='t8_play.png')
        print('scrollY',await pg.evaluate("scrollY"),'main class',await pg.evaluate("document.getElementById('app').className"))
        print('errors',errs[:5]); await b.close()
asyncio.run(main())
