#!/usr/bin/env python3
"""Build album/index.html (the game) and album/about.html (the manual) from page/*.

    python3 assemble.py                         # relative links only (local previews)
    python3 assemble.py --site https://example.com
                                                # also writes canonical and absolute social-card URLs,
                                                # robots.txt and sitemap.xml for that address
    On Vercel the address is picked up from the build environment, so no flag is needed there.
"""
import json, os, sys, datetime, html

ROOT = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(ROOT, 'page')
OUT = os.path.join(ROOT, 'album')
site = os.environ.get('SITE_URL', '')
if not site and os.environ.get('VERCEL_PROJECT_PRODUCTION_URL'):      # set by Vercel during a build
    site = 'https://' + os.environ['VERCEL_PROJECT_PRODUCTION_URL']
if '--site' in sys.argv:
    site = sys.argv[sys.argv.index('--site') + 1]
if not site: site = 'https://www.thelateset.xyz'      # the site's own address, when nothing says otherwise
site = site.rstrip('/')

TITLE = "The Late Set: 8-bit Christmas jazz game and chiptune album"
DESC = ("Free 8-bit browser game: date night at a jazz club on Christmas Eve. Clap, woot and talk at the "
        "right moments while a chiptune quartet plays ten carols as jazz.")
OGTITLE = "The Late Set: date night at an 8-bit jazz club"
OGDESC = ("Guitar Hero for the audience. Clap, woot and keep your sweetheart talking through ten Christmas "
          "carols played as modern jazz on the NES sound chip.")
SHOP = "https://directcurrent.space/checkout/the-late-set"
TRACKS = [("Doors Open", "Deck the Halls", 89, "7/8, keys a major third apart"),
          ("Jingle Steps", "Jingle Bells", 112, "fast swing over Coltrane changes"),
          ("Ice Cavern", "O Come, O Come, Emmanuel", 151, "7/4 over a bass riff"),
          ("Snowfield at Night", "Silent Night", 149, "a ballad that rises by quarter tones"),
          ("Clock Tower", "Carol of the Bells", 95, "three, four and six at once"),
          ("Desert Caravan", "We Three Kings", 114, "a jazz waltz"),
          ("Candy Castle", "Dance of the Sugar Plum Fairy", 86, "5/8"),
          ("Mirror World", "Joy to the World", 111, "funk, with the tune upside down in the middle"),
          ("Last Call", "God Rest Ye Merry, Gentlemen", 97, "5/4, sax and piano trading phrases"),
          ("Closing Time", "Auld Lang Syne", 112, "a slow start, then swing")]
FAQ = [("Is The Late Set free?",
        "Yes. The game is free and has no ads. The record and the tip jar are there if you want them."),
       ("Does it work on a phone?",
        "Yes. It runs in the browser on phones, tablets and computers. On a phone, the Clap, Woot and Talk buttons sit under the screen."),
       ("How do I know when to clap?",
        "Clap when a solo ends and when a tune ends. Woot after a standout lick. The text under the stage tells you what you would notice from your table, and the rest of the room claps about half a second after the right moment."),
       ("Why does it sound like an old Nintendo?",
        "Every note is made by an emulation of the NES sound chip, which has two pulse waves, a triangle wave, a noise channel and a 1-bit sample channel. The arrangements are written for those five voices and nothing else."),
       ("Which carols are in it?",
        "Deck the Halls, Jingle Bells, O Come O Come Emmanuel, Silent Night, Carol of the Bells, We Three Kings, Dance of the Sugar Plum Fairy, Joy to the World, God Rest Ye Merry Gentlemen and Auld Lang Syne."),
       ("Can I just listen to the album?",
        "Yes. Choose Just Listen on the title screen. It plays all ten tunes with a short story."),
       ("How do I buy the record or leave a tip?",
        "Both take bitcoin over the Lightning Network. In the US, Cash App can pay the record's checkout code from a dollar balance. Otherwise install a Lightning wallet such as Strike, Wallet of Satoshi, Blink or Phoenix, scan the QR code, and confirm.")]


def url(path=''):
    return (site + '/' + path) if site else path


def read(name):
    with open(os.path.join(P, name), encoding='utf-8') as f:
        return f.read()


js = read('game.js')
for key, name in (('/*A*/', 'a.js'), ('/*B*/', 'b.js'), ('/*DATA*/', 'data.js')):
    js = js.replace(key, read(name))
js = js.replace('/*QR*/', read('qr.txt'))
# a short stamp of the audio and cue data: the page asks for them by it, so a new take is never hidden by an old cached file
import hashlib, glob
_h = hashlib.sha1()
for _f in sorted(glob.glob(os.path.join(OUT, '??.mp3'))) + [os.path.join(OUT, 'viz.json')]:      # the plain files only, so the stamp depends on nothing but their content
    _h.update(open(_f, 'rb').read())
VER = _h.hexdigest()[:8]
js = js.replace('/*VER*/', VER)
# ...and each file is also written under a name that carries the stamp, which no browser or app can have cached
import shutil
for _f in glob.glob(os.path.join(OUT, '??.????????.mp3')) + glob.glob(os.path.join(OUT, 'viz.????????.json')):
    os.remove(_f)
for _f in sorted(glob.glob(os.path.join(OUT, '??.mp3'))):
    shutil.copyfile(_f, _f[:-4] + '.' + VER + '.mp3')
shutil.copyfile(os.path.join(OUT, 'viz.json'), os.path.join(OUT, 'viz.' + VER + '.json'))

ATITLE = "How to play The Late Set, the music, and the tip jar"
ADESC = ("How to play The Late Set, the ten-track chiptune jazz soundtrack, and how to tip or buy the record "
         "with bitcoin over Lightning, the easy way.")
album_id, game_id = url('#album'), url('#game')
graph = [
    {"@type": "WebSite", "@id": url('#site'), "name": "The Late Set", "description": DESC, "inLanguage": "en",
     **({"url": site + '/'} if site else {})},
    {"@type": "VideoGame", "@id": game_id, "name": "The Late Set", "description": DESC,
     "genre": ["Rhythm game", "Music game", "Christmas game"], "gamePlatform": ["Web browser", "Mobile web"],
     "applicationCategory": "GameApplication", "operatingSystem": "Any", "playMode": "SinglePlayer",
     "numberOfPlayers": {"@type": "QuantitativeValue", "value": 1}, "inLanguage": "en",
     "isAccessibleForFree": True, "datePublished": "2026-12-03", "image": url('thumb.png'), "screenshot": url('thumb.png'),
     "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD", "availability": "https://schema.org/InStock"},
     "audio": {"@id": album_id}, **({"url": site + '/'} if site else {})},
    {"@type": "MusicAlbum", "@id": album_id, "name": "The Late Set (Original Soundtrack)",
     "description": "Ten public-domain Christmas carols rearranged as modern jazz and played on an emulation of the NES sound chip.",
     "genre": ["Chiptune", "Jazz", "Christmas music", "Video game music"], "numTracks": len(TRACKS),
     "albumProductionType": "https://schema.org/SoundtrackAlbum", "albumReleaseType": "https://schema.org/AlbumRelease",
     "datePublished": "2026-12-03", "image": url('cover.png'), "byArtist": {"@type": "MusicGroup", "name": "The Late Set"},
     "track": [{"@type": "MusicRecording", "position": i + 1, "name": f"{a} ({b})", "duration": f"PT{d // 60}M{d % 60}S",
                "inAlbum": {"@id": album_id},
                "audio": {"@type": "AudioObject", "contentUrl": url(f"{i + 1:02d}.mp3"), "encodingFormat": "audio/mpeg"}}
               for i, (a, b, d, _) in enumerate(TRACKS)],
     "offers": {"@type": "Offer", "url": SHOP, "availability": "https://schema.org/InStock"}},
]
agraph = [
    {"@type": "WebPage", "@id": url('about.html'), "name": ATITLE, "description": ADESC, "inLanguage": "en",
     "isPartOf": {"@id": url('#site')}, "about": {"@id": game_id}, **({"url": site + '/about.html'} if site else {})},
    {"@type": "FAQPage", "@id": url('about.html#questions'),
     "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
]
dump = lambda g: json.dumps({"@context": "https://schema.org", "@graph": g}, separators=(',', ':')).replace('</', '<\\/')

# the story, as readable text: the game holds it in capitals, a page at a time
import re as _re
def _sentence(t):
    t = _re.sub(r'(^|[.!?]\s+)([a-z])', lambda m: m.group(1) + m.group(2).upper(), t.lower())
    for w in ('Doc', 'Rudy', 'Amos', 'Gus', 'Christmas Eve', 'Christmas', 'Coal Street', 'Blue Spruce'):
        t = _re.sub(r'\b' + w + r'\b', w, t, flags=_re.I)
    return t
_story = json.loads(_re.search(r'var STORY=(\[.*?\]);', read('data.js'), _re.S).group(1))
story = '\n'.join(f'<h3>{i + 1}. {html.escape(TRACKS[i][0])}</h3>\n<p>{html.escape(" ".join(_sentence(l) for l in pages))}</p>' for i, pages in enumerate(_story))
tracks = '\n'.join(f'<li><b>{html.escape(a)}</b> <span>({html.escape(b)}, {d // 60}:{d % 60:02d}). {html.escape(n[0].upper() + n[1:])}.</span></li>'
                   for a, b, d, n in TRACKS)
tracks_plain = '\n'.join(f'<li>{html.escape(a)} ({html.escape(b)}), {d // 60}:{d % 60:02d}</li>' for a, b, d, n in TRACKS)
faq = '\n'.join(f'<dt>{html.escape(q)}</dt>\n<dd>{html.escape(a)}</dd>' for q, a in FAQ)
canon = f'<link rel="canonical" href="{site}/">\n<meta property="og:url" content="{site}/">\n' if site else ''
acanon = f'<link rel="canonical" href="{site}/about.html">\n<meta property="og:url" content="{site}/about.html">\n' if site else ''


def fill(name, pairs):
    page = read(name)
    for key, val in pairs:
        assert key in page, (name, key)
        page = page.replace(key, val)
    assert '{{' not in page.split('<script>')[0], name + ': unfilled placeholder'
    return page


page = fill('shell.html', (('{{TITLE}}', html.escape(TITLE)), ('{{DESC}}', html.escape(DESC, quote=True)), ('{{OGTITLE}}', html.escape(OGTITLE, quote=True)),
                           ('{{OGDESC}}', html.escape(OGDESC, quote=True)), ('{{CANON}}', canon), ('{{IMG}}', url('thumb.png')),
                           ('{{JSONLD}}', dump(graph)), ('{{TRACKS_PLAIN}}', tracks_plain), ('/*SCRIPT*/', js)))
about = fill('about.html', (('{{ATITLE}}', html.escape(ATITLE, quote=True)), ('{{ADESC}}', html.escape(ADESC, quote=True)), ('{{ACANON}}', acanon),
                            ('{{IMG}}', url('thumb.png')), ('{{AJSONLD}}', dump(agraph)), ('{{TRACKS}}', tracks), ('{{FAQ}}', faq), ('{{STORY}}', story)))

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(page)
with open(os.path.join(OUT, 'about.html'), 'w', encoding='utf-8') as f:
    f.write(about)
# One small page per way a night can end. A share from the end of a game links here, so the link's own preview card says
# what happened even on a site that keeps nothing but the link. People who follow it land in the game. The sentences are
# the ones game.js writes into the share note.
if site:
    TAIL = 'The Late Set is basically Guitar Hero for audience members.'
    NIGHTS = {'heard': 'I just heard The Late Set from start to finish.'}
    for n in range(1, 11):
        NIGHTS['owner-%d' % n] = 'The club owner threw me out of the Blue Spruce during tune %d. It is cold out here.' % n
        NIGHTS['date-%d' % n] = 'My sweetheart walked out on me at the Blue Spruce during tune %d. I watched the band all night. My sweetheart watched the door.' % n
    for slug, lv in (('first-date', 'first date'), ('second-date', 'second date'), ('anniversary', 'anniversary')):
        NIGHTS['clear-' + slug] = 'I closed the Blue Spruce. All ten tunes on a %s night.' % lv
    os.makedirs(os.path.join(OUT, 'night'), exist_ok=True)
    for slug, line in NIGHTS.items():
        t = html.escape(line, quote=True); d = html.escape(TAIL + ' A one-screen 8-bit game in a jazz club on Christmas Eve, free in the browser.', quote=True)
        with open(os.path.join(OUT, 'night', slug + '.html'), 'w', encoding='utf-8') as f:
            f.write(f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<meta name="robots" content="noindex,follow">
<link rel="canonical" href="{site}/">
<meta property="og:type" content="website"><meta property="og:site_name" content="The Late Set">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{site}/night/{slug}.html">
<meta property="og:image" content="{url('thumb.png')}"><meta property="og:image:type" content="image/png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{t}"><meta name="twitter:description" content="{d}"><meta name="twitter:image" content="{url('thumb.png')}">
<style>body{{background:#000;color:#fff;font:20px/1.4 monospace;padding:2em;text-align:center}}a{{color:#f8b800}}</style>
</head><body><p>{t}</p><p><a href="../">Play The Late Set</a></p><script>location.replace('../')</script></body></html>
''')
with open(os.path.join(OUT, 'site.webmanifest'), 'w', encoding='utf-8') as f:
    json.dump({"name": "The Late Set", "short_name": "The Late Set", "description": DESC, "start_url": ".", "display": "standalone",
               "background_color": "#000000", "theme_color": "#000000",
               "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
                         {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"}]}, f, indent=1)
for name in ('robots.txt', 'sitemap.xml'):
    path = os.path.join(OUT, name)
    if os.path.exists(path):
        os.remove(path)
if site:
    with open(os.path.join(OUT, 'robots.txt'), 'w') as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {site}/sitemap.xml\n")
    with open(os.path.join(OUT, 'sitemap.xml'), 'w') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
                '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
                f'  <url><loc>{site}/</loc><lastmod>{datetime.date.today().isoformat()}</lastmod>'
                f'<image:image><image:loc>{site}/thumb.png</image:loc></image:image><image:image><image:loc>{site}/cover.png</image:loc></image:image></url>\n'
                f'  <url><loc>{site}/about.html</loc><lastmod>{datetime.date.today().isoformat()}</lastmod></url>\n</urlset>\n')
print('index.html', len(page), '| about.html', len(about), '| title', len(TITLE), 'chars | description', len(DESC), 'chars |', 'site ' + site if site else 'no site address')
