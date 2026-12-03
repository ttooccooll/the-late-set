# The game page must never scroll; the manual is a separate page reached by one link.
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name, (w, h), touch in (('desk', (1280, 720), False), ('phone', (390, 844), True)):
            ctx = await b.new_context(viewport={'width': w, 'height': h}, has_touch=touch, is_mobile=touch)
            pg = await ctx.new_page(); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(800)
            print(name, 'scrollHeight', await pg.evaluate("document.documentElement.scrollHeight"), 'viewport', h)
            await pg.mouse.move(w / 2, h / 2); await pg.mouse.wheel(0, 800); await pg.wait_for_timeout(300)
            print('  after wheel: scrollY', await pg.evaluate("scrollY"))
            await pg.click('#downlink'); await pg.wait_for_timeout(900); print('  link ->', pg.url)
            print('  manual overflows sideways:', await pg.evaluate("document.documentElement.scrollWidth>innerWidth"))
            await pg.click('text=Back to the game >> nth=0'); await pg.wait_for_timeout(700); print('  back ->', pg.url)
            await ctx.close()
        await b.close()
asyncio.run(main())
