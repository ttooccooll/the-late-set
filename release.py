#!/usr/bin/env python3
"""Build the album download: album/download/<name>.zip.

Each track is a copy of album/NN.mp3 with the cover embedded as its album art (the sound is copied, not re-encoded),
and the cover is also in the folder as cover.png. The files the game streams stay as they are, without art, so they
load no slower.

    python3 release.py
"""
import os, subprocess, tempfile, zipfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
TITLES = ["Doors Open (Deck the Halls)", "Jingle Steps (Jingle Bells)", "Ice Cavern (O Come, O Come, Emmanuel)", "Snowfield at Night (Silent Night)",
          "Clock Tower (Carol of the Bells)", "Desert Caravan (We Three Kings)", "Candy Castle (Dance of the Sugar Plum Fairy)",
          "Mirror World (Joy to the World)", "Last Call (God Rest Ye Merry, Gentlemen)", "Closing Time (Auld Lang Syne)"]
COVER = os.path.join(HERE, 'cover', 'The-Late-Set-cover.png')
OUT = os.path.join(HERE, 'album', 'download', 'the-late-set-12014deea4.zip')      # the address the shop hands out: keep the name


def audio_md5(path):
    return subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-i', path, '-map', '0:a', '-c', 'copy', '-f', 'md5', '-'])


with tempfile.TemporaryDirectory() as tmp:
    jpg = os.path.join(tmp, 'cover.jpg')           # JPEG inside the tracks: every player shows it. The PNG in the folder is the clean copy.
    Image.open(COVER).convert('RGB').save(jpg, 'JPEG', quality=90, subsampling=0, optimize=True)
    files = []
    for n, title in enumerate(TITLES, 1):
        src = os.path.join(HERE, 'album', '%02d.mp3' % n); name = '%02d - %s.mp3' % (n, title.replace(',', '')); dst = os.path.join(tmp, name)
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-i', jpg, '-map', '0:a', '-map', '1:v', '-c', 'copy', '-id3v2_version', '3',
                        '-map_metadata', '0', '-metadata:s:v', 'title=Album cover', '-metadata:s:v', 'comment=Cover (front)', '-disposition:v:0', 'attached_pic', dst], check=True)
        assert audio_md5(src) == audio_md5(dst), 'the sound changed in ' + name
        files.append((dst, name))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
        for path, name in files: z.write(path, 'The Late Set/' + name)
        z.write(COVER, 'The Late Set/cover.png')
print(OUT, os.path.getsize(OUT), 'bytes,', len(files), 'tracks with art, plus cover.png')
