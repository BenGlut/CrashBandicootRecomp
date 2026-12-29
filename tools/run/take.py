#!/usr/bin/env python3
"""take.py hd|original <take folder>: one side of a matched take for the HD comparison: 24 seconds of N. Sanity Beach, every guest
picture (50 a second) as JPG 1440x1080. Both sides play from power-on with the same inputs; "original" must find Crash where "hd"
had him after every move. "hd" keeps the game's sound. The pack and the dithering are set from outside (take.sh)."""
import json, os, subprocess, sys, wave
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from level import Game, MOVES, TAIL
from dbg import call

SIDE, OUT = sys.argv[1], os.path.abspath(sys.argv[2])
WANT = 24 * 50
DIR = f'{OUT}/{SIDE}'
os.makedirs(DIR, exist_ok=True)
for f in os.listdir(DIR):
    os.remove(f'{DIR}/{f}')
path = json.load(open(f'{W}/tools/run/path_n_sanity.json'))
g = Game()

def count():
    r = call('hd_textures')
    return r.get('applied_draws', 0), r.get('draw_queries', 0)

def tap():
    return g.ok(call('audio_wav', path=f'{OUT}/part.wav', tap=0, start=-1, count=1))['tap_total']

def black(p):
    d = open(p, 'rb').read()
    return d.count(0) > 0.97 * len(d)

waiting = []
def convert():
    if waiting:
        subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '90', '-z', '1080', '1440', *waiting, '--out', DIR],
                       check=True, stdout=subprocess.DEVNULL)
        for p in waiting:
            os.remove(p)
        waiting.clear()

def moves():
    """the route cut at WANT pictures: (move number, [(keys, pictures)])"""
    at = 0
    for i, m in enumerate(path):
        steps = []
        for keys, n in MOVES[m] + TAIL:
            steps.append((keys, min(n, WANT - at)))
            at += steps[-1][1]
        yield i, steps
        if at >= WANT:
            return

# Each side starts the game again and plays it from power-on with the same inputs, everything counted in stepped pictures, as
# play_n_sanity.py proved the route. Not from a save state: the play loaded from one left the proven route at its 23rd move.
g.new_game()
if g.level() != 0x9:
    sys.exit(f'FAILED: not in N. Sanity Beach, level {g.level():#x}')
want = json.load(open(f'{OUT}/places.json')) if SIDE == 'original' else None
places = []
sound = []
before = count()
at = 0
heard = tap() if SIDE == 'hd' else 0
for i, steps in moves():
    for keys, n in steps:
        g.pad(keys)
        for _ in range(n):
            g.step(1)
            p = f'{DIR}/f{at:04d}.png'
            g.ok(call('screenshot_hires', path=p))
            with open(p, 'rb') as f:
                width = int.from_bytes(f.read(24)[16:20], 'big')
            if width < 1200:        # no window: the picture would be the console's own size
                sys.exit(f'FAILED: a picture {width} wide, not 4x')
            if black(p):
                sys.exit(f'FAILED: a black picture at {at}, move {i + 1}')
            waiting.append(p)
            at += 1
    convert()
    if SIDE == 'hd':                # the tap holds only the last seconds: taken after every move
        now = tap()
        g.ok(call('audio_wav', path=f'{OUT}/part.wav', tap=0, start=str(heard), count=str(now - heard)))
        with wave.open(f'{OUT}/part.wav') as w:
            params = w.getparams()
            sound.append(w.readframes(w.getnframes()))
        heard = now
    places.append(list(g.pos()))
    print(f'move {i + 1} at picture {at}: {places[-1]}', flush=True)
    if want is not None and places[-1] != want[i]:
        sys.exit(f'FAILED: the two sides are not the same play after move {i + 1}')
after = count()
applied, asked = after[0] - before[0], after[1] - before[1]
if g.level() != 0x9:
    sys.exit(f'FAILED: left the level, now {g.level():#x}')
unknown = call('dispatch_stats').get('miss_total')
if unknown != 0:
    sys.exit(f'FAILED: {unknown} calls of code that nobody translated')
if SIDE == 'hd':
    with wave.open(f'{OUT}/sound.wav', 'wb') as w:
        w.setparams(params)
        for d in sound:
            w.writeframes(d)
    json.dump(places, open(f'{OUT}/places.json', 'w'))
    if not asked or applied < 0.97 * asked:
        sys.exit(f'FAILED: only {applied} of {asked} textured draws in HD')
else:
    if applied:
        sys.exit(f'FAILED: {applied} draws replaced on the original side')
os.remove(f'{OUT}/part.wav') if os.path.exists(f'{OUT}/part.wav') else None
if SIDE == 'hd':
    with wave.open(f'{OUT}/sound.wav') as w:
        print(f'sound.wav {w.getnframes() / w.getframerate():.2f} s at {w.getframerate()} Hz')
print(f'TAKE OK {SIDE}: {at} pictures, {i + 1} moves, HD draws {applied} of {asked}')
