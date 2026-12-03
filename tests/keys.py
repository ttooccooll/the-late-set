import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg=await b.new_page(viewport={'width':1280,'height':720}); errs=[]
        pg.on('pageerror', lambda e: errs.append('PAGEERROR '+str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(600)
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(1500)
        await pg.evaluate("window.__game.a.pause()"); await pg.wait_for_timeout(300)
        print('outside pause ->', await pg.evaluate("window.__game.pm&&window.__game.pm.title"))
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(500)
        print('resume ->', await pg.evaluate("[window.__game.pm,window.__game.a.paused]"))
        # hold a key: one action only
        g0=await pg.evaluate("window.__game.G.staff"); await pg.wait_for_timeout(4000)
        await pg.keyboard.down('c'); await pg.wait_for_timeout(1500); await pg.keyboard.up('c'); g1=await pg.evaluate("window.__game.G.staff"); print('held C: staff',g0,'->',g1)
        await pg.keyboard.press('Control+c'); print('ctrl+c: staff ->',await pg.evaluate("window.__game.G.staff"))
        print('errors',errs); await b.close()
asyncio.run(main())
