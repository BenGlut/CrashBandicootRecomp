#!/usr/bin/env python3
"""film.py <folder> [seconds]: the first seconds of N. Sanity Beach as the route search found them (work/path.json), from the level's start
(save state slot 1, made by search.py): every guest picture (frames/f0000.png and up, 50 a second), the game's sound of the same play
(sound.wav), inputs.txt, take.txt. Start: IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-measure tools/run/film.py <folder>
(the sound dump needs a measure program)."""
import json, os, sys, zlib
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(W, 'tools', 'run'))
from dbg import call
from level import Game, MOVES, TAIL
if len(sys.argv) < 2: sys.exit(__doc__)
OUT = os.path.abspath(sys.argv[1]); NEED = 50 * int(sys.argv[2] if len(sys.argv) > 2 else 30); os.makedirs(f'{OUT}/frames', exist_ok=True)
g = Game(); g.ok(call('pause'))
POS = f'{W}/work/pos.json'; expected = json.load(open(POS)) if os.path.exists(POS) else []     # search.py: where Crash stood after each move
moves = json.load(open(f'{W}/work/path.json')); total = 0; used = 0
for m in moves:
    if total < NEED: total += sum(n for _, n in MOVES[m] + TAIL); used += 1
if total < NEED: sys.exit(f'FAILED: the path is only {total} pictures long')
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
for attempt in range(6):
    g.load(1); g.pad('-'); g.save(9); at = 0; dark = 0; a = tap(); where = []; runs = []; lost = False
    for i, m in enumerate(moves[:used]):
        for keys, n in MOVES[m] + TAIL:
            n = min(n, NEED - at)
            if not n: continue
            runs.append((keys, n)); g.pad(keys)
            for _ in range(n):
                g.step(1); p = f'{OUT}/frames/f{at:04d}.png'; shot(p); dark += at % 100 == 0 and black(p); squeeze(p); at += 1
                if at % 50 == 0: where.append(g.pos()[2])
        if at < NEED and i < len(expected) and list(g.pos()) != expected[i]:           # the play left the one the search proved
            print(f'attempt {attempt + 1}: the play differs after move {i + 1}', flush=True); lost = True; break
    if not lost: break
else: sys.exit('FAILED: the play never matched the path')
b = tap(); g.ok(call('audio_wav', path=f'{OUT}/sound.wav', tap=0, start=str(a), count=str(b - a))); os.remove(f'{OUT}/one.wav')
unknown = call('dispatch_stats').get('miss_total')
open(f'{OUT}/inputs.txt', 'w').write(''.join(f'{n} {k}\n' for k, n in runs))
open(f'{OUT}/take.txt', 'w').write(f"""Crash Bandicoot (Europe), measure program of this project, take "main": N. Sanity Beach from its start
pictures: frames/f0000.png to f{NEED - 1:04d}.png, {NEED}, every guest picture, 50 a second, internal resolution {os.environ.get('IR', 'native')}
sound: sound.wav, 44100 Hz stereo, {b - a} samples ({(b - a) / 44100:.2f} s), of the same play
how it was played: by a script, not a person: the moves a search kept, replayed from the level's start
unknown dispatches: {unknown}
""")
print('z every second:', where)
if dark: sys.exit(f'FAILED: {dark} black pictures')
if unknown != 0: sys.exit('FAILED: code was called that nobody translated')
print(f'FILM OK: {NEED} pictures, {(b - a) / 44100:.2f} s of sound')
