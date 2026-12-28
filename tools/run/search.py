#!/usr/bin/env python3
"""search.py [minutes]: find the way through N. Sanity Beach by itself, with save states. It plays New Game on the paused, stepped game, keeps the
level's start in slot 1, then tries short moves and keeps the one that brings Crash furthest without dying; stuck, it steps back and takes another.
The accepted moves go to work/path.json; started again, it replays them from slot 1 and goes on. Exit 0 = the level was left (finished).
Start: PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-measure tools/run/search.py 35"""
import json, os, sys, time
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(W, 'tools', 'run'))
from dbg import call
from level import Game, MOVES, TAIL
g = Game(); OUT = f'{W}/logs/search'; os.makedirs(OUT, exist_ok=True); PATH = f'{W}/work/path.json'
MINUTES = float(sys.argv[1] if len(sys.argv) > 1 else 35); T0 = time.time()
GOOD, LEAST = 380000, 60000
path = json.load(open(PATH)) if os.path.exists(PATH) else []
if path: g.load(1)
else: g.enter_level(); g.save(1)
def done():
    json.dump(path, open(PATH, 'w')); g.shot(f'{OUT}/end.png'); print(f'SEARCH OK: level left after {len(path)} moves, now level {g.level():#x}'); sys.exit(0)
def replay():
    """the same play again from the level's start; a move that puts Crash back (a death) cuts the path before it"""
    while True:
        g.load(1); g.pad('-'); g.save(9); x, y, z = g.pos()
        for i, m in enumerate(path):
            g.run(MOVES[m] + TAIL if m in MOVES else [('up', 100), ('-', 700)]); x1, y1, z1 = g.pos()
            if g.level() != 0x9: del path[i + 1:]; done()
            if z1 - z >= 150000 or y1 <= y - 300000:
                print(f'replay: Crash was put back at move {i + 1}, the path is cut to {max(0, i - 6)}', flush=True); del path[max(0, i - 6):]; break
            x, y, z = x1, y1, z1
        else: return
def alive(z1, y1):
    """A death shows only when the game puts Crash back, about four seconds later: wait that long, spinning now and then against what walks into him."""
    for _ in range(4):
        g.run([('square', 4), ('-', 41)])
        if g.level() != 0x9: return True
    x, y, z = g.pos(); return z - z1 < 150000 and y > y1 - 300000          # put back = z goes up again (he slides on a little after a move)
tried = [set() for _ in range(2000)]; replay(); g.save(2); best_z = g.pos()[2]; backs = 0
while time.time() - T0 < MINUTES * 60:
    d = len(path); x0, y0, z0 = g.pos(); picks = []
    for name, move in MOVES.items():
        if name in tried[d] or (name in ('W', 'B') and path[-1:] in (['W'], ['B'])): continue      # one wait at a time: waiting is not a way on
        g.load(2); g.run(move)
        if g.level() != 0x9: path.append(name); done()
        x1, y1, z1 = g.pos(); gain = z0 - z1
        if gain < LEAST and name not in ('B', 'W'): tried[d].add(name); continue
        g.save(3)
        if not alive(z1, y1): tried[d].add(name); continue
        picks.append((gain, name))
        if (gain, name) == max(picks): g.load(3); g.save(4)          # slot 4 = the best move so far, before the wait that proved it
        if gain >= GOOD: break
    if picks:
        gain, name = max(picks)
        g.load(4); g.save(2); tried[d].add(name); path.append(name)
        z = g.pos()[2]
        if z < best_z: best_z = z
        if len(path) % 12 == 0: g.shot(f'{OUT}/at{len(path):04d}.png'); json.dump(path, open(PATH, 'w'))
        print(f'{len(path):4d} {name:3s} gain {gain:7d} z {z} x {g.pos()[0]} y {g.pos()[1]} tried {len(tried[d])} backs {backs} {time.time() - T0:.0f} s', flush=True)
    else:
        g.load(2); g.run([('up', 100), ('-', 700)])                 # the end of the level: the game takes over and leaves by itself
        if g.level() != 0x9: path.append('END'); done()
        backs += 1
        if not d or backs > 300: break
        tried[d] = set(); back = 1 + (backs % 7 == 0) * 4
        for _ in range(min(back, len(path))): path.pop()
        g.shot(f'{OUT}/back{backs:03d}.png'); print(f'stuck at depth {d} z {z0}: back to {len(path)}', flush=True)
        replay(); g.save(2)
json.dump(path, open(PATH, 'w')); g.shot(f'{OUT}/stopped.png')
sys.exit(f'FAILED: not finished: {len(path)} moves, {backs} steps back, best z {best_z}')
