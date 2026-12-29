#!/usr/bin/env python3
"""media.py <take folder>: what the README and the site need from a take of film.py.
  docs/readme/hero.webp     seven seconds of the beach (pictures 100 to 449), 25 a second, in real time
  <take>/site-sound.wav     thirty seconds of the take's sound: the beach, the boss, the bridge (pictures 0-1150 and 1501-1850)
Needs a Python with Pillow (on the mini: python-img)."""
import os, sys, wave
from PIL import Image
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
take = sys.argv[1]
with wave.open(f'{take}/sound.wav') as w:
    info = w.getparams(); per = w.getframerate() // 50; data = w.readframes(w.getnframes())
cut = lambda a, b: data[a * per * 4:b * per * 4]
with wave.open(f'{take}/site-sound.wav', 'wb') as w:
    w.setparams(info); w.writeframes(cut(0, 1151) + cut(1501, 1850))
with wave.open(f'{take}/site-sound.wav') as w: print(f'site-sound.wav {w.getnframes() / w.getframerate():.2f} s')
pictures = [Image.open(f'{take}/frames/f{i:04d}.png').convert('RGB').resize((640, 480), Image.LANCZOS) for i in range(100, 450, 2)]
os.makedirs(f'{W}/docs/readme', exist_ok=True); p = f'{W}/docs/readme/hero.webp'
for quality in (80, 70, 60, 50, 40):
    pictures[0].save(p, save_all=True, append_images=pictures[1:], duration=40, loop=0, quality=quality, method=4)
    if os.path.getsize(p) < 4_850_000: break
print(f'MEDIA OK: {p} {os.path.getsize(p) // 1024} KB, quality {quality}')
