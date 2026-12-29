"""save_proof.py save|load: a save on the memory card, seen again after a restart.
save: from a new game N. Sanity Beach is played to its end (pad only, path_n_sanity.json), then level 2 is entered from the map. The three
      Tawna tokens of a bonus round were not collected, so the round is asked by one memory write (the only one); it is then played with the pad
      (each move tried from a save state) up to its save platform, and the game is saved in block 1.
load: a new start with the same memory card: Load Game, block 1, the map. The pictures logs/save/load1.png and load2.png tell what was loaded.
  PSX_X_DEBUG_PAUSE=1 GAME_WINDOW=--headless SAVES=-proof tools/run/run.sh build-release tools/run/save_proof.py save   (then load)"""
import json, os, sys, time
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from level import Game, MOVES, SIDE, TAIL
from dbg import call
g = Game(); OUT = f'{W}/logs/save'; os.makedirs(OUT, exist_ok=True); T0 = time.time()
LEVEL, SECOND, BONUS, MAP, END = 0x9, 0xC, 0x24, 0x19, 0x2D
def known():
    n = call('dispatch_stats').get('miss_total')
    if n != 0: sys.exit(f'FAILED: {n} calls of code that nobody translated')
if sys.argv[1] == 'load':
    g.ok(call('pause')); g.step(2900 - call('frame')['frame'])
    g.run([('down', 6), ('-', 60), ('cross', 8), ('-', 700)]); g.shot(f'{OUT}/load1.png')
    g.run([('cross', 8), ('-', 900)]); g.shot(f'{OUT}/load2.png')
    if g.level() != MAP: sys.exit(f'FAILED: no map after loading, level {g.level():#x}')
    known(); print('LOAD OK: the saved game is back on the map (logs/save/load1.png, load2.png)'); sys.exit(0)

g.new_game()
for i, m in enumerate(json.load(open(f'{W}/tools/run/path_n_sanity.json'))):
    g.run(MOVES[m] + TAIL)
    if g.level() == END: break
    if g.level() != LEVEL: sys.exit(f'FAILED: left the level at move {i + 1}')
if g.level() != END: sys.exit('FAILED: the level did not end')
for k in range(30):                                     # the end screen, then the map
    g.run([('-', 200)])
    if g.level() == MAP: break
    if k > 8 and k % 3 == 0: g.run([('cross', 8)])
g.run([('-', 500), ('cross', 8), ('-', 1500)])
if g.level() != SECOND: sys.exit(f'FAILED: level 2 was not entered, level {g.level():#x}')
call('write_bulk', addr='0x800563F4', hex=BONUS.to_bytes(4, 'little').hex()); g.run([('-', 900)])
if g.level() != BONUS: sys.exit('FAILED: no bonus round')

def slot(n): return 3 + n % 8                           # save states 3 to 10: the path of the last moves, to step back
path, tried = [], {}; g.save(slot(0))
while g.pos()[0] < 2430000:                             # the platform stands at x 2.45 million
    if time.time() - T0 > 1200 or len(path) > 25: sys.exit(f'FAILED: bonus round not crossed, {len(path)} moves, {g.pos()}')
    d = len(path); g.load(slot(d)); x = g.pos()[0]; picks = []
    for name in SIDE:
        if name in tried.setdefault(d, set()): continue
        g.load(slot(d)); g.run(MOVES[name] + TAIL); g.run([('-', 20)]); p = g.pos(); g.run([('-', 130)]); q = g.pos()
        if g.level() != BONUS or q[0] < p[0] - 150000 or q[0] < x - 20000 or q[0] > 2580000 or q[1] < 500000: tried[d].add(name); continue
        if q[0] - x < 20000 and name not in ('bW', 'bU'): continue
        picks.append((q[0] - x, name))
        if q[0] - x > 250000: break
    if not picks or (max(picks)[0] < 20000 and path[-3:] and all(m in ('bW', 'bU') for m in path[-3:])):
        if not path: sys.exit('FAILED: no first move in the bonus round')
        for _ in range(2):
            if path: tried.pop(len(path), None); bad = path.pop(); tried[len(path)].add(bad)
        continue
    name = max(picks)[1]; g.load(slot(d)); g.run(MOVES[name] + TAIL); g.run([('-', 150)]); path.append(name); g.save(slot(len(path)))
g.save(11)
for up, on in ((22, 4), (34, 2), (22, 12), (10, 8), (34, 24)):        # the platform is deeper in the picture: up and jump
    g.load(11); g.run([('up+cross', up), ('up', on), ('-', 90)])
    if g.pos()[1] > 900000: break
else: sys.exit('FAILED: not on the save platform')
g.run([('-', 1200)]); g.shot(f'{OUT}/menu.png')                       # "select block for saved game"
g.run([('cross', 8), ('-', 500)]); g.shot(f'{OUT}/saved.png')
card = os.environ.get('CARD') or f'{W}/saves-test{os.environ.get("SAVES", "")}/card1.mcd'      # CARD: a kit's card
if b'BESCES-00344' not in open(card, 'rb').read(): sys.exit('FAILED: no save on the card')
known(); print(f'SAVE OK: {len(path)} moves in the bonus round, saved in block 1 of the memory card')
