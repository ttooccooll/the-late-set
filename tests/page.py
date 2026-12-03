import asyncio
from playwright.async_api import async_playwright
ST="(()=>{const g=window.__game;return {screen:g.screen,cur:g.cur,pm:g.pm&&g.pm.title,paused:g.a.paused,live:document.getElementById('live').textContent.slice(0,70),y:Math.round(scrollY),shop:!document.getElementById('shop').hidden,src:document.getElementById('shopframe').getAttribute('src'),cls:document.getElementById('app').className}})()"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx=await b.new_context(viewport={'width':1280,'height':720})
        pg=await ctx.new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append('PAGEERROR '+str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(600)
        st=lambda: pg.evaluate(ST)
        box=await pg.locator('#scene').bounding_box(); print('box',box)
        def xy(x,y): return (box['x']+x/256*box['width'], box['y']+y/240*box['height'])
        await pg.keyboard.press('ArrowRight'); await pg.keyboard.press('ArrowDown'); await pg.keyboard.press('Enter')   # MORE
        await pg.keyboard.press('ArrowDown'); await pg.keyboard.press('Enter'); s=await st(); print('merch:',s['screen'],'|',s['live'])
        for i in range(3): await pg.keyboard.press('ArrowDown')
        s=await st(); print('sel:',s['live'])
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(1200); s=await st(); print('why bitcoin -> scrollY',s['y'], await pg.evaluate("Math.round(document.getElementById('why-bitcoin').getBoundingClientRect().top)"))
        await pg.keyboard.press('ArrowUp'); await pg.keyboard.press('Enter'); s2=await st(); print('keys while reading: screen',s2['screen'],'live same:',s2['live']==s['live'])
        await pg.click('text=Back to the game >> nth=1'); await pg.wait_for_timeout(1200); print('back -> scrollY',(await st())['y'])
        # shop on a normal site: the Direct Current frame opens in the page
        await pg.mouse.click(*xy(150,100)); await pg.wait_for_timeout(300); s=await st(); print('buy click: shop open',s['shop'],s['src'])
        await pg.keyboard.press('Escape'); s=await st(); print('esc: shop open',s['shop'],s['src'],'screen',s['screen'])
        print('sel',(await st())['live'])
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(200); s=await st(); print('buy enter: shop open',s['shop'])
        await pg.click('#shopx'); print('closed',not (await st())['shop'])
        # game still plays; class and wheel
        await pg.keyboard.press('Escape'); await pg.keyboard.press('Escape'); await pg.keyboard.press('ArrowLeft'); await pg.keyboard.press('ArrowUp'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(900)
        s=await st(); print('play:',s['screen'],s['paused'],'class',s['cls'])
        await pg.mouse.move(640,300); await pg.mouse.wheel(0,600); await pg.wait_for_timeout(500); print('wheel during play -> scrollY',(await st())['y'])
        await pg.evaluate("document.getElementById('about').scrollIntoView({behavior:'auto'})"); await pg.wait_for_timeout(700); s=await st(); print('scrolled away mid-tune ->',s['pm'],s['paused'])
        print('errors',errs[:5])
        # inside a frame: the buy link is a plain link to the checkout
        pg2=await ctx.new_page(); await pg2.set_content('<iframe src="http://localhost:8765/index.html" style="width:1200px;height:680px;border:0"></iframe>'); await pg2.wait_for_timeout(900)
        fr=pg2.frames[1]; await fr.evaluate("window.__shot('merch')")
        fb=await fr.locator('#buy').bounding_box()
        async with ctx.expect_page(timeout=5000) as np:
            await pg2.mouse.click(fb['x']+40,fb['y']+10)
        n=await np.value; print('framed buy opened new tab:',n.url[:60],'| modal open:',await fr.evaluate("!document.getElementById('shop').hidden"))
        await b.close()
asyncio.run(main())
