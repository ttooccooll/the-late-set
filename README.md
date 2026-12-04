# The Late Set

An 8-bit game for the browser. It's Christmas Eve at a jazz club: you hold Clap, Woot and Talk at the right moments to
keep your sweetheart happy without getting thrown out of the Blue Spruce by its owner. The band plays ten Christmas carols as modern
jazz on an emulation of the NES sound chip. The game is one screen that never scrolls (`index.html`). The manual is a
separate page in the same style (`about.html`): how to play, the track list and how the tip jar works.

Everything the site needs is in `album/`. It is a static site with no server code.

## Run it locally

    cd album && python3 -m http.server 8000

Then open http://localhost:8000. Opening `index.html` straight from disk also works, but the band animation and the
cues need `viz.json`, which browsers only load over http.

## Deploy on Vercel

1. In Vercel, choose Add New, Project, and import this repository.
2. Leave every setting as it is and press Deploy. `vercel.json` tells Vercel to serve `album/` and to run
   `python3 assemble.py` first, which stamps the site's real address into the canonical link, the social-card tags,
   `robots.txt` and `sitemap.xml`. If Python is missing on the build machine, the committed `album/index.html` is
   served as it is.
3. For a domain or subdomain of your own: Project, Settings, Domains, add it, and create the DNS record Vercel shows
   there. Then redeploy once so the pages carry the new address.

Any other static host works too. Build with the address and upload `album/`:

    python3 assemble.py --site https://your.address

## Things to set before release

| What | Where |
| --- | --- |
| Shop link and embedded checkout (`directcurrent.space/checkout/the-late-set`, the same page Direct Current's own widget frames) | `SHOP` and `EMBED` in `page/game.js`, `SHOP` in `assemble.py`, two links in `page/shell.html` |
| Tip jar Lightning address | `TIP` in `page/game.js`; the QR code in `page/qr.txt` must be regenerated to match |
| Page title, description, FAQ, track notes | top of `assemble.py` |
| The manual page | `page/about.html` |

The shop links expect a Direct Current product named exactly "The Late Set". Until it exists they lead to a "Product not
found" page. On the site, Buy the Record opens the Direct Current checkout in a frame over the page. If the game is
itself shown inside another site's frame, the same button opens the checkout in a new tab.

## How it is put together

    page/shell.html   the game page: markup, styles and the SEO head (placeholders are filled by assemble.py)
    page/about.html   the manual page
    page/game.js      the game
    page/a.js         palette, bitmap font and the background picture
    page/b.js         the band sprites
    page/data.js      stage names, the Just Listen story, track lengths
    page/qr.txt       the tip jar QR code as bits
    assemble.py       builds album/index.html and album/about.html (plus robots.txt and sitemap.xml when it knows the address)

    chip.py           NES sound chip emulation and the arranging tools
    tracks_a.py       tunes 1 to 5
    tracks_b.py       tunes 6 to 10
    build.py          renders tunes to out/NN.wav and writes album/viz.json     python3 build.py [numbers]
    encode.py         out/NN.wav to album/NN.mp3 with tags                     python3 encode.py [numbers]
    cues.py           works out the game's cues from the notes
    recue.py          rewrites only the cues in album/viz.json, no audio render
    release.py        builds the album download: the ten tracks with the cover embedded, plus cover.png
    audit.py          prints every solo and cue with its time, for checking

The music tools need Python 3 with numpy and scipy, and ffmpeg.

### Cues

`album/viz.json` holds, for each tune, the activity of the five sound channels 20 times a second and a list of cues:
`[seconds, kind, who, line]`. Kind `s` is the end of a solo and `e` the end of the tune; those want a clap. Kind `l` is
a moment that wants a woot, and it carries a line of text for the game to show. `cues.py` works every word of that
line out from the notes and the chord chart: a held note and its place in the chord, the drums in a fill, the keys of a
key change, the ratio of a cross-rhythm, trading, a figure moved through the changes, parallel harmony, a bass line
walking down by half steps. That exact sentence is what gets checked. The game shows a plainer one made from it,
without note, chord or key names ("Rudy holds a high note for two beats", "four against three"), and "high" is said
only when the note is high. A marked moment where nothing of the kind can be
found in the notes is dropped, so the game never describes something the band did not play.

### Rules, in short

Holding a button moves the meters for as long as it is held. A tap is a short hold.

- Talk fills the hearts. It costs notes while the club owner can hear it: a lot when the band is quiet, less when it
  is loud, a little under applause. While he is in the kitchen it costs nothing over a loud band, and a little when
  the band is playing soft enough to hear your table.
- Clap earns notes at the end of a solo and the end of a tune. Woot earns them at a cue. Either costs notes at any
  other time, and more when the band is quiet. While you are doing either, the hearts drain a little faster.
- No hearts: your sweetheart goes home. No notes: the club owner shows you out.

The numbers for the three nights are in `LV` in `page/game.js`.

## Video

`video/` films the game for YouTube. `sim_init.js` gives the page a fake clock, so the game runs the same way every
time and only as fast as it is stepped. `capture.py story` saves one frame per logic step, `stems.py` renders each chip
channel on its own for the oscilloscope strips, `compose.py story` lays the frames out at 1920x1080 and encodes one
file per tune, and `audio.py` builds the sound track from the lossless renders. `bots.py` runs scripted players through
all ten tunes on the same fake clock, in a few seconds each, to check the balance of the three nights. The two fonts
(Press Start 2P and VT323, both under the Open Font License) are not in the repo; put their `.ttf` files in
`video/fonts/`.

## Tests

The scripts in `tests/` use Playwright against a local server on port 8765:

    cd album && python3 -m http.server 8765 &
    python3 tests/shot.py phone title game merch     # screenshots at several window sizes
    python3 tests/bots.py                            # scripted players run all ten tunes at 4x speed
    python3 tests/hold.py                            # holding a button on a touch screen
    python3 tests/touch.py; python3 tests/keys.py; python3 tests/endings.py; python3 tests/page.py
