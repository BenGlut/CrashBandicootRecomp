"""level.py: N. Sanity Beach on a paused, stepped game (PSX_X_DEBUG_PAUSE=1): entry from the title, pad, save states, Crash's position.
Memory (NOTES.md): the level number 0x800563F0 (0x19 title and map, 0x9 N. Sanity Beach); the pointer to Crash's object 0x80056390,
his x, y, z at +0x80 of it (forward = z goes down)."""
import struct, sys, time
from dbg import call, picture
MOVES = {'U': [('up', 32)], 'J': [('up+cross', 22), ('up', 18)], 'S': [('up+square', 6), ('up', 26)], 'UL': [('up+left', 14), ('up', 18)],
         'UR': [('up+right', 14), ('up', 18)], 'JS': [('up+cross', 14), ('up+square', 6), ('up', 20)], 'L': [('left', 14), ('up', 18)],
         'R': [('right', 14), ('up', 18)], 'LJ': [('up+cross', 22), ('up+left', 18)], 'RJ': [('up+cross', 22), ('up+right', 18)],
         'W': [('-', 24), ('up', 16)], 'B': [('down', 16), ('up+cross', 24), ('up', 16)]}
# The bonus rounds are seen from the side: forward is right.
SIDE = {'bR': [('right', 32)], 'br': [('right', 14)], 'bJ': [('right+cross', 22), ('right', 18)], 'bj': [('right+cross', 10), ('right', 20)],
        'bH': [('cross', 14), ('right+cross', 10), ('right', 20)], 'bU': [('cross', 22), ('-', 30)], 'bW': [('-', 30)], 'bL': [('left', 16)]}
MOVES_BACK = tuple(MOVES)
MOVES.update(SIDE)
# search.py saves and loads states between two moves: a continuous replay is the same play only with these neutral frames after each
# move (measured on 14 moves, same positions; without them the play drifts and Crash dies).
TAIL = [('-', 3)]
B = dict(start=0x8, up=0x10, right=0x20, down=0x40, left=0x80, cross=0x4000, square=0x8000, circle=0x2000)
class Game:
    def __init__(self):
        for _ in range(120):
            try: call('frame'); return
            except (OSError, ValueError): time.sleep(0.5)
        sys.exit('FAILED: the debug server never answered')
    def ok(self, r):
        if not r.get('ok'): sys.exit(f'FAILED: {r}')
        return r
    def read(self, a, n): return bytes.fromhex(call('read_ram', addr=hex(a), len=n)['hex'])
    def level(self): return struct.unpack('<I', self.read(0x800563F0, 4))[0]
    def pos(self):
        p = struct.unpack('<I', self.read(0x80056390, 4))[0]
        return struct.unpack('<3i', self.read(p + 0x80, 12)) if 0x80000000 <= p < 0x80200000 else (0, 0, 0)
    def pad(self, keys): self.ok(call('set_input', port=1, buttons=hex(0xFFFF ^ sum(B[k] for k in keys.split('+') if k != '-')), connected=1))
    def step(self, n):
        while n > 0:
            k = min(n, 250); self.ok(call('step', frames=k, wait=True)); n -= k
    def run(self, move):
        for keys, n in move: self.pad(keys); self.step(n)
    def state(self, op, slot):
        self.ok(call('savestate', slot=slot, op=op)); limit = time.time() + 60
        while True:
            self.step(1)
            if not call('savestate_status').get('pending'): break
            if time.time() > limit: sys.exit(f'FAILED: state {op} {slot} stays pending')
        if not call('savestate_status').get('last_ok'): sys.exit(f'FAILED: state {op} {slot}')
    def save(self, slot): self.state('save', slot)
    def load(self, slot): self.state('load', slot)
    def shot(self, path): self.step(2); picture(path); self.step(2)
    def enter_level(self):
        """title, START, the map, N. Sanity Beach, 700 frames: the same way every time, counted in stepped frames"""
        call('turbo', enabled=1); limit = time.time() + 300
        while self.level() != 0x19 or call('frame')['frame'] < 2600:
            if time.time() > limit: sys.exit('FAILED: the title never came')
            time.sleep(0.2)
        self.ok(call('pause')); self.step(300)
        self.run([('cross', 8), ('-', 500), ('cross', 8)])
        for _ in range(300):
            self.run([('-', 10)])
            if self.level() == 0x9: break
        else: sys.exit('FAILED: N. Sanity Beach never came')
        self.run([('-', 700)])
