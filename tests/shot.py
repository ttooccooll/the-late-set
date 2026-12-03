import asyncio, sys
from playwright.async_api import async_playwright
VP={'phone':(390,760),'desk':(1280,720),'pane':(760,900),'sq':(820,700),'land':(844,390),'small':(320,568),'tall':(390,844)}
async def main():
    vp=sys.argv[1]; w,h=VP[vp]
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width':w,'height':h}, device_scale_factor=1)
        errs=[]
        pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(900)
        for what in sys.argv[2:]:
            await pg.evaluate(f"window.__shot('{what}')"); await pg.wait_for_timeout(150)
            await pg.screenshot(path=f'shot_{vp}_{what}.png', full_page=False)
        print('errors:', errs[:6]); await b.close()
asyncio.run(main())
