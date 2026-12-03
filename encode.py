#!/usr/bin/env python3
"""Encode out/NN.wav to album/NN.mp3 with tags.  python3 encode.py        (all ten)   python3 encode.py 7 9"""
import subprocess, sys
TITLES = ["Doors Open (Deck the Halls)", "Jingle Steps (Jingle Bells)", "Ice Cavern (O Come, O Come, Emmanuel)", "Snowfield at Night (Silent Night)",
          "Clock Tower (Carol of the Bells)", "Desert Caravan (We Three Kings)", "Candy Castle (Dance of the Sugar Plum Fairy)",
          "Mirror World (Joy to the World)", "Last Call (God Rest Ye Merry, Gentlemen)", "Closing Time (Auld Lang Syne)"]
for n in ([int(x) for x in sys.argv[1:]] or range(1, 11)):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", f"out/{n:02d}.wav", "-codec:a", "libmp3lame", "-b:a", "160k", "-ac", "1",
                    "-metadata", f"title={TITLES[n-1]}", "-metadata", "artist=The Late Set", "-metadata", "album=The Late Set",
                    "-metadata", f"track={n}/10", "-metadata", "date=2026", "-metadata", "genre=Chiptune Jazz", f"album/{n:02d}.mp3"], check=True)
    print(f"album/{n:02d}.mp3")
