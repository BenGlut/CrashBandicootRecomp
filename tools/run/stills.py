#!/usr/bin/env python3
"""stills.py <folder>: the pictures of the README and the game's page, at 4x with HD textures. It fails when the HD pictures are not the ones
being drawn: it never switches the pack during the run and never loads a save state (see hd_counts in dbg.py).
From the save of the memory card: the title, the warp room, then levels asked by number and walked into for a moment. Needs HD textures on and
PSX_X_DEBUG_PAUSE=1: IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh <build folder> tools/run/stills.py <folder>"""
import os, runpy, sys, time
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(W, 'tools', 'run'))
from dbg import call, frames, hd_counts
if len(sys.argv) < 2: sys.exit(__doc__)
OUT = os.path.abspath(sys.argv[1]); os.makedirs(OUT, exist_ok=True)
LEVEL = 0x800563F0; ASK = LEVEL + 4; TITLE, WARP = 0x3C, 0x02
def lid(): return int.from_bytes(bytes.fromhex(call('read_ram', addr=hex(LEVEL), len=4)['hex']), 'little')
def ok(r):
    if not r.get('ok'): sys.exit(f'FAILED: {r}')
def take(name):
    asked, found = hd_counts(); frames(10); a, f = hd_counts(); asked, found = a - asked, f - found
    if not asked or found < 0.98 * asked: sys.exit(f'FAILED: {name}: {found} of {asked} textured draws have an HD picture')
    ok(call('pause')); ok(call('screenshot_hires', path=f'{OUT}/{name}.png')); ok(call('continue'))
    print(f'STILL {name}: level {lid():02X}, HD pictures on {found} of {asked} draws', flush=True)
def ask(want):
    for _ in range(4):
        call('write_bulk', addr=hex(ASK), hex=want.to_bytes(4, 'little').hex()); end = time.time() + 10
        while lid() != want and time.time() < end: time.sleep(0.2)
        if lid() == want: return
    sys.exit(f'FAILED: level {want:02X} never came')
call('turbo', enabled=1); limit = time.time() + 300
while lid() != TITLE or call('frame')['frame'] < 2600:
    if time.time() > limit: sys.exit('FAILED: the title never came')
    time.sleep(0.2)
call('turbo', enabled=0); frames(400); take('title')
B = dict(start=0x8, up=0x10)
saved = sys.argv; sys.argv = ['route.py', 'load']
try: runpy.run_path(os.path.join(W, 'tools', 'run', 'route.py'), run_name='__main__')
except SystemExit as e:
    if e.code not in (0, None): raise
sys.argv = saved; call('clear_input'); call('turbo', enabled=0); frames(100)
call('set_input', port=1, buttons=hex(0xFFFF ^ B['start'])); frames(8); call('clear_input'); frames(100)      # out of the pause menu
ask(WARP); frames(600); take('warproom')
for name, level, walk in (('turtle', 0x1E, 450), ('tiny', 0x03, 100), ('ripper', 0x06, 100), ('cortex', 0x07, 200), ('snow', 0x1B, 250), ('sewer', 0x0A, 250), ('snowgo', 0x1D, 250)):
    if lid() != WARP: ask(WARP); frames(300)
    ask(level); frames(300)
    call('set_input', port=1, buttons=hex(0xFFFF ^ B['up'])); frames(walk); take(name); call('clear_input')
print('STILLS OK')
