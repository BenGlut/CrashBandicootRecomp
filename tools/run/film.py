#!/usr/bin/env python3
"""film.py <folder>: a take in three parts, every guest picture (frames/f0000.png and up, 50 a second) and the game's sound of the same play
(sound.wav), inputs.txt, take.txt. Part 1: N. Sanity Beach from its start, the moves search.py proved (work/path.json from save state slot 1,
checked against work/pos.json after every move). Then other levels, each asked from the map by a memory write.
Start: IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-measure tools/run/film.py <folder>  (the sound dump needs a measure program)."""
import glob, json, os, sys, wave, zlib
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(W, 'tools', 'run'))
from dbg import call
from level import Game, MOVES, TAIL
if len(sys.argv) < 2: sys.exit(__doc__)
OUT = os.path.abspath(sys.argv[1]); os.makedirs(f'{OUT}/frames', exist_ok=True)
g = Game(); g.ok(call('pause'))
POS = f'{W}/work/pos.json'; expected = json.load(open(POS)) if os.path.exists(POS) else []     # search.py: where Crash stood after each move
moves = json.load(open(f'{W}/work/path.json')); PROVEN = min(len(moves), len(expected))
# the other parts, in this order until the take is long enough: (level file, its name, the pad). A part is cut two seconds before Crash is lost.
RUN = [('-', 30), ('up', 30), ('up+cross', 22), ('up', 30), ('square', 8), ('up', 26), ('-', 20), ('up+cross', 22), ('up', 30), ('square', 8), ('up', 30), ('up+cross', 22), ('up', 30), ('-', 42)]
OTHERS = [(0x0F, 'a river level', RUN),
          (0x0A, 'the first boss', [('-', 60), ('cross', 14), ('-', 40), ('left+cross', 20), ('-', 30), ('right+cross', 20), ('-', 40), ('up+cross', 20), ('-', 30), ('square', 8), ('-', 68)]),
          (0x0E, 'a jungle level', RUN), (0x16, 'a bridge level', RUN), (0x1E, 'a ride on the boar', [('-', 120), ('left', 10), ('-', 60), ('right', 14), ('-', 146)]),
          (0x03, 'another level', RUN), (0x11, 'another level', RUN), (0x1D, 'another level', RUN)]
WANT = 1560
def squeeze(path):
    """The picture is written uncompressed (6 MB at 4x): the same file, compressed."""
    d = open(path, 'rb').read(); out = [d[:8]]; i = 8; idat = b''
    while i < len(d):
        n = int.from_bytes(d[i:i + 4], 'big'); kind = d[i + 4:i + 8]; body = d[i + 8:i + 8 + n]; i += 12 + n
        if kind == b'IDAT': idat += body; continue
        if kind == b'IEND':
            body2 = zlib.compress(zlib.decompress(idat), 3)
            out.append(len(body2).to_bytes(4, 'big') + b'IDAT' + body2 + zlib.crc32(b'IDAT' + body2).to_bytes(4, 'big'))
        out.append(n.to_bytes(4, 'big') + kind + body + zlib.crc32(kind + body).to_bytes(4, 'big'))
    open(path, 'wb').write(b''.join(out))
def black(path): d = open(path, 'rb').read(); return d.count(0) > 0.97 * len(d)      # an uncompressed picture
def shot(path):
    if not call('screenshot_hires', path=path).get('ok'): sys.exit('FAILED: no picture')
def tap(): return g.ok(call('audio_wav', path=f'{OUT}/one.wav', tap=0, start=-1, count=1))['tap_total']
at = 0; dark = 0; runs = []; sound = []; parts = []
def film(keys, n):
    """n pictures with this pad; False at the first black one (Crash was lost: the screen goes black)"""
    global at, dark
    runs.append((keys, n)); g.pad(keys)
    for _ in range(n):
        g.step(1); p = f'{OUT}/frames/f{at:04d}.png'; shot(p)
        if black(p): dark += 1; return False
        squeeze(p); at += 1
    return True
def heard(a, pictures):
    """the sound since tap position a, as long as the pictures kept: the tap holds only the last seconds, so each part is taken at once"""
    b = tap(); g.ok(call('audio_wav', path=f'{OUT}/part.wav', tap=0, start=str(a), count=str(b - a)))
    with wave.open(f'{OUT}/part.wav') as w: sound.append((w.getparams(), w.readframes(pictures * w.getframerate() // 50)))
for old in glob.glob(f'{OUT}/frames/f*.png'): os.remove(old)
for attempt in range(6):
    g.load(1); g.pad('-'); g.save(9); at = 0; dark = 0; runs = []; a = tap(); lost = False
    for i, m in enumerate(moves[:PROVEN]):
        for keys, n in MOVES[m] + TAIL: film(keys, n)
        if dark: sys.exit(f'FAILED: a black picture in the first part, move {i + 1}')
        if list(g.pos()) != expected[i]:           # the play left the one the search proved
            print(f'attempt {attempt + 1}: the play differs after move {i + 1}', flush=True); lost = True; break
    if not lost: break
else: sys.exit('FAILED: the play never matched the path')
heard(a, at); parts.append(f'N. Sanity Beach from its start: pictures 0 to {at - 1}')
def ask(lid): call('write_bulk', addr='0x800563F4', hex=lid.to_bytes(4, 'little').hex())
for lid, name, pad in OTHERS:
    if at >= WANT: break
    g.load(1); g.pad('-'); ask(0x19); g.run([('-', 600)]); ask(lid); g.run([('-', 650)])
    if g.level() != lid: print(f'level {lid:#x} did not come', flush=True); continue
    first = at; had = len(runs); a = tap(); whole = True
    for keys, n in pad:
        if not film(keys, n): whole = False; break
    keep = at - first if whole else max(0, at - first - 100)
    for k in range(first + keep, at + 1):
        if os.path.exists(f'{OUT}/frames/f{k:04d}.png'): os.remove(f'{OUT}/frames/f{k:04d}.png')
    at = first + keep
    print(f'part {name}: {keep} pictures kept{"" if whole else ", cut before a black screen"}', flush=True)
    if keep < 120:
        for k in range(first, at): os.remove(f'{OUT}/frames/f{k:04d}.png')
        at = first; del runs[had:]; continue
    heard(a, keep); parts.append(f'{name} (asked from the map by a memory write): pictures {first} to {at - 1}')
    left = keep
    for k in range(had, len(runs)):                  # inputs.txt: only what was kept
        runs[k] = (runs[k][0], min(runs[k][1], left)); left -= runs[k][1]
NEED = at
with wave.open(f'{OUT}/sound.wav', 'wb') as w:
    w.setparams(sound[0][0])
    for _, d in sound: w.writeframes(d)
os.remove(f'{OUT}/one.wav'); os.remove(f'{OUT}/part.wav'); unknown = call('dispatch_stats').get('miss_total')
with wave.open(f'{OUT}/sound.wav') as w: samples = w.getnframes(); rate = w.getframerate()
open(f'{OUT}/inputs.txt', 'w').write(''.join(f'{n} {k}\n' for k, n in runs))
open(f'{OUT}/take.txt', 'w').write(f"""Crash Bandicoot (Europe), measure program of this project, take "main"
pictures: frames/f0000.png to f{NEED - 1:04d}.png, {NEED}, every guest picture, 50 a second, internal resolution {os.environ.get('IR', 'native')}
sound: sound.wav, {rate} Hz stereo, {samples} samples ({samples / rate:.2f} s), of the same play, the parts one after the other
""" + ''.join(f'part: {p}\n' for p in parts) + f"""how it was played: by a script, not a person
unknown dispatches: {unknown}
""")
if NEED < 1500: sys.exit(f'FAILED: only {NEED} pictures, {parts}')
if unknown != 0: sys.exit('FAILED: code was called that nobody translated')
print(f'FILM OK: {NEED} pictures, {samples / rate:.2f} s of sound')
