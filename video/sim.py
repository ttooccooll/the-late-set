import json, subprocess, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
def durations(kind='mp3'):
    d = {}
    for n in range(1, 11):
        path = ROOT + '/album/%02d.mp3' % n if kind == 'mp3' else ROOT + '/out/%02d.wav' % n
        d['%02d.mp3' % n] = float(subprocess.check_output(['ffprobe', '-v', '0', '-show_entries', 'format=duration', '-of', 'csv=p=0', path]))
    return d
def init_script(seed=7, sfxlen=0, kind='mp3'):
    s = open(os.path.join(HERE, 'sim_init.js')).read()
    return s.replace('__SEED__', str(seed)).replace('__DUR__', json.dumps(durations(kind))).replace('__SFXLEN__', str(sfxlen))
async def open_game(browser, seed=7, sfxlen=0, kind='mp3', viewport=(1280, 720), url='http://localhost:8765/index.html', still=False):
    pg = await browser.new_page(viewport={'width': viewport[0], 'height': viewport[1]})
    if still: await pg.emulate_media(reduced_motion='reduce')      # the game then redraws twice a second: fine for a scripted player
    pg.errs = []
    pg.on('console', lambda m: pg.errs.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: pg.errs.append('PAGEERROR ' + str(e)))
    await pg.add_init_script(init_script(seed, sfxlen, kind))
    await pg.goto(url)
    for _ in range(100):
        if await pg.evaluate("(()=>{try{return !!window.__game&&!!window.__adv}catch(e){return false}})()"): break
        await pg.wait_for_timeout(50)
    await pg.wait_for_timeout(400)      # viz.json arrives by a real fetch
    return pg
