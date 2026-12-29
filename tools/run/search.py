#!/usr/bin/env python3
"""search.py [minutes]: find the way through N. Sanity Beach (and its bonus round) by itself. A save state taken and loaded again does not
always give the same play, so the path is only what a continuous replay from the level's start gives: moves are tried from a state (quick,
to rank them), and the best one is kept only if the whole path, replayed with it, leaves Crash further and alive.
Level start: save state slot 1 (made here on the first run). The path: work/path.json (read if there, written after every kept move).
In the level forward = z goes down; in the bonus round (0x24) forward = x goes up. Exit 0 = the level was left for the map.
Start: PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-release tools/run/search.py 35 [bonus level, e.g. 26: that round alone]"""
import json, os, sys, time
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(W, 'tools', 'run'))
from dbg import call
from level import Game, MOVES, MOVES_BACK, SIDE, TAIL
g = Game(); OUT = f'{W}/logs/search' + (sys.argv[2] if len(sys.argv) > 2 else ''); os.makedirs(OUT, exist_ok=True); PATH = f'{W}/work/path.json'
MINUTES = float(sys.argv[1] if len(sys.argv) > 1 else 35); T0 = time.time(); LEVEL, BONUS, MAP = 0x9, 0x24, 0x19; WAITS = ('W', 'B', 'bW', 'bU'); LEAST = (60000, 30000)
def forward(lid, a, b): return a[2] - b[2] if lid == LEVEL else b[0] - a[0]
ALONE = int(sys.argv[2], 16) if len(sys.argv) > 2 else 0      # a bonus round alone, asked from the map by a memory write
START = 1
if ALONE: PATH = f'{W}/work/bonus{ALONE:02x}.json'; BONUS = ALONE
path = json.load(open(PATH)) if os.path.exists(PATH) else []
if path or ALONE: g.ok(call('pause'))
else: g.enter_level(); g.save(1)
if ALONE:
    def ask(lid): call('write_bulk', addr='0x800563F4', hex=lid.to_bytes(4, 'little').hex())
    g.load(1); g.pad('-'); ask(MAP); g.run([('-', 600)]); ask(ALONE); g.run([('-', 800)]); START = 7; g.save(START)
POS = PATH.replace('.json', '-pos.json') if ALONE else f'{W}/work/pos.json'; expected = json.load(open(POS)) if os.path.exists(POS) else []     # where Crash stood after each kept move
def replay(moves):
    """the same, again when the play left the known one (a loaded state sometimes does): three times, then what comes is taken"""
    for attempt in range(3):
        seen = once(moves)
        if all(list(seen[i + 1][0]) == expected[i] for i in range(min(len(expected), len(moves)))): break
    return seen
def once(moves):
    """the path as the film plays it; returns (position, level) before the first move and after every move"""
    g.load(START); g.pad('-'); g.save(9); seen = [(g.pos(), g.level())]
    for m in moves:
        was = g.level(); g.run(MOVES[m] + TAIL); now = g.level()
        if now != was:                                                  # into the bonus round or out of it: let it load
            g.run([('-', 500)]); now = g.level()
        seen.append((g.pos(), now))
    return seen
def wait_alive(lid, before):
    """A death shows only when the game puts Crash back, a few seconds later; spin now and then against what walks into him."""
    for _ in range(4):
        g.run([('square', 4), ('-', 41)])
        if g.level() != lid: return False
    return forward(lid, before, g.pos()) > -150000      # put back = behind again; the ground itself goes up and down
def keep(): json.dump(path, open(PATH, 'w')); json.dump(expected[:len(path)], open(POS, 'w'))
seen = replay(path)
for i in range(1, len(seen)):                                          # cut a path that no longer holds
    (p, lid), (q, was) = seen[i], seen[i - 1]
    if lid == was and forward(lid, q, p) <= -150000:
        print(f'replay: Crash was put back at move {i}, the path is cut to {max(0, i - 4)}', flush=True); del path[max(0, i - 4):]; break
expected = [list(p) for p, _ in seen[1:len(path) + 1]]; keep()
tried = {}; backs = 0; shots = 0
while time.time() - T0 < MINUTES * 60:
    d = len(path); p0, lid = replay(path)[-1]; g.save(2); picks = []
    for name in SIDE if lid == BONUS else MOVES_BACK:
        move = MOVES[name]
        if name in tried.get(d, ()) or (name in WAITS and path and path[-1] in WAITS): continue
        g.load(2); g.run(move + TAIL)
        if g.level() != lid: picks.append((10**9, name)); continue     # something happens there: verify it
        p = g.pos(); gain = forward(lid, p0, p)
        if gain >= LEAST[lid == BONUS] or name in WAITS: picks.append((gain, name))
        else: tried.setdefault(d, set()).add(name)
        if gain >= 380000: break
    ranked = sorted(picks, reverse=True)
    for gain, name in ranked[:3] + [c for c in ranked[3:] if c[1] in WAITS]:
        seen = replay(path + [name]); p, now = seen[-1]; tried.setdefault(d, set()).add(name)
        if now != lid:
            shots += 1; g.shot(f'{OUT}/change{shots:02d}.png'); print(f'CHANGE {shots}: level {lid:#x} -> {now:#x} after {d + 1} moves ({name})', flush=True)
            if lid == LEVEL and now == MAP:                             # the level's end, or the last life lost: the picture tells
                path.append(name); expected.append(list(p)); keep(); g.run([('-', 300)]); g.shot(f'{OUT}/end.png')
                print(f'SEARCH OK: level left after {len(path)} moves'); sys.exit(0)
            if lid == LEVEL and now == BONUS: path.append(name); expected[:] = [list(q) for q, _ in seen[1:]]; keep(); break
            if lid == BONUS and now != BONUS:                           # a fall also comes back: the picture tells
                json.dump(path + [name], open(f'{W}/work/exit{shots:02d}.json', 'w'))
            continue
        if forward(lid, p0, p) < LEAST[lid == BONUS] and name not in WAITS: continue
        if not wait_alive(lid, p): continue
        path.append(name); expected[:] = [list(q) for q, _ in seen[1:]]; keep(); print(f'{len(path):4d} {name:3s} level {lid:#x} gain {forward(lid, p0, p):7d} pos {p} {time.time() - T0:.0f} s', flush=True)
        if len(path) % 8 == 0: g.shot(f'{OUT}/at{len(path):04d}.png')
        break
    else:
        backs += 1; g.shot(f'{OUT}/stuck{backs % 30:02d}.png')
        if not path or backs > 200: break
        for k in range(d, d + 4): tried.pop(k, None)
        path.pop(); del expected[len(path):]; keep(); print(f'stuck at depth {d} level {lid:#x} {p0}: back to {len(path)}', flush=True)
keep(); g.shot(f'{OUT}/stopped.png')
sys.exit(f'FAILED: not finished: {len(path)} moves, {backs} steps back')
