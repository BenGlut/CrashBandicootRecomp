#!/usr/bin/env python3
"""coverage.py <tag> [level numbers in hex]: how many textured draws the HD pack replaces, scene by scene, from the engine's counters. With the
pack switched on (tools/run/hd_state.sh <pack folder>) and a window (the counters need OpenGL):
  PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-release tools/run/coverage.py a            from power on: title, map, N. Sanity Beach played to its end
  PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-release tools/run/coverage.py b 14 0C      each level asked from a new game by its number, then walked
Rows go to logs/coverage.jsonl (matched, applied = really drawn in HD, textured draws), one picture of each scene to logs/cover/."""
import json, os, struct, sys
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(W, 'tools', 'run'))
from level import Game, MOVES, TAIL
from dbg import call
if len(sys.argv) < 2: sys.exit(__doc__)
TAG, ASKED = sys.argv[1], [int(x, 16) for x in sys.argv[2:]]
OUT = f'{W}/logs/coverage.jsonl'; PICS = f'{W}/logs/cover'; os.makedirs(PICS, exist_ok=True)
g = Game()
def count():
    r = call('hd_textures'); return {k: r.get(k, 0) for k in ('matched_draws', 'applied_draws', 'draw_queries', 'diagnostic', 'backend')}
def note(scene, a):
    b = count()
    row = dict(tag=TAG, scene=scene, matched=b['matched_draws'] - a['matched_draws'], applied=b['applied_draws'] - a['applied_draws'],
               queries=b['draw_queries'] - a['draw_queries'], shown='%02X' % g.level(), backend=b['backend'], diag=b['diagnostic'][:80])
    open(OUT, 'a').write(json.dumps(row) + '\n'); print('SCENE', row, flush=True)
    g.shot(f'{PICS}/{TAG}-{scene.replace(" ", "-")}.png'); return count()
g.ok(call('pause')); f = call('frame')['frame']
if f > 2800: sys.exit(f'FAILED: paused too late, at picture {f}')
a = count(); g.step(2900 - f); a = note('start and title', a)
g.run([('cross', 8), ('-', 500)]); a = note('after New Game', a)
g.run([('cross', 8)])
for _ in range(300):
    g.run([('-', 10)])
    if g.level() == 0x9: break
else: sys.exit('FAILED: N. Sanity Beach never came')
g.run([('-', 700)]); a = note('level 09 start', a)
if not ASKED:
    for i, m in enumerate(json.load(open(f'{W}/tools/run/path_n_sanity.json'))):
        g.run(MOVES[m] + TAIL)
        if g.level() == 0x2D: break
        if i % 15 == 14: g.shot(f'{PICS}/{TAG}-level-09-move-{i + 1:02d}.png')
    a = note('level 09 played', a)
    g.run([('-', 700)]); a = note('end screen', a)
    g.run([('cross', 8), ('-', 900)]); a = note('after the end screen', a)
for level in ASKED:
    a = count(); g.ok(call('write_bulk', addr='0x800563F4', hex=level.to_bytes(4, 'little').hex()))
    for _ in range(200):
        g.run([('-', 10)])
        if g.level() == level: break
    else: print('SKIP level %02X never came' % level, flush=True); continue
    g.run([('-', 600)]); a = note('level %02X start' % level, a)
    was = g.pos()
    for n in range(12):
        g.run(MOVES['J' if n % 3 else 'U'] + TAIL)
        if g.level() != level: break
    a = note('level %02X walked' % level, a)
    print('WALK %02X: %s -> %s' % (level, was, g.pos()), flush=True)
print('COVER OK')
