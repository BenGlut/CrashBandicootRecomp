"""play_n_sanity.py: N. Sanity Beach from a new game to its end screen, the pad only: no save state, no memory write. The moves are
path_n_sanity.json (their names: level.py MOVES), found in short pieces from save states. Run on a stepped game:
  PSX_X_DEBUG_PAUSE=1 GAME_WINDOW=--headless tools/run/run.sh build-release tools/run/play_n_sanity.py"""
import json, os, sys
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from level import Game, MOVES, TAIL
from dbg import call
g = Game(); OUT = f'{W}/logs/play'; os.makedirs(OUT, exist_ok=True)
path = json.load(open(f'{W}/tools/run/path_n_sanity.json'))
g.new_game()
for i, m in enumerate(path):
    g.run(MOVES[m] + TAIL)
    if g.level() == 0x2D: break
    if g.level() != 0x9: g.shot(f'{OUT}/lost.png'); sys.exit(f'FAILED: left the level at move {i + 1} for {g.level():#x}')
else: g.shot(f'{OUT}/lost.png'); sys.exit(f'FAILED: the level did not end, at {g.pos()}')
g.run([('-', 700)]); g.shot(f'{OUT}/end.png')
unknown = call('dispatch_stats').get('miss_total')
if unknown != 0: sys.exit(f'FAILED: {unknown} calls of code that nobody translated')
print(f'PLAY OK: N. Sanity Beach to its end screen in {i + 1} moves, unknown {unknown}')
