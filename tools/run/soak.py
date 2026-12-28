#!/usr/bin/env python3
"""soak.py <minutes>: a long run at normal speed as a player goes. From the title: Load Game (the card's save), the warp room, then two minutes of
random moves in each level of a list, every one asked from the warp room. Every 30 s: VBlanks a second (the European disc: 50), sound gaps, audible
sound, unknown code, interpreter instructions, memory, share of textured draws in HD. Fails on a stop, a slow half minute, a new sound gap, silence or
unknown code. CARD names the memory card. Start it on a running game (tools/run/kit.sh soak, or tools/run/run.sh build-release tools/run/soak.py 30)."""
import os, random, runpy, subprocess, sys, time
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(W, 'tools', 'run'))
from dbg import call, frames, picture
if len(sys.argv) < 2: sys.exit(__doc__)
MINUTES = float(sys.argv[1]); random.seed(1997)
LEVEL = 0x800563F0; ASK = LEVEL + 4; WARP = 0x02
ROUND = [0x1E, 0x0F, 0x17, 0x1B, 0x23, 0x0E, 0x13, 0x19, 0x0A, 0x06, 0x0C, 0x1D, 0x27, 0x29, 0x11]
B = dict(up=0x10, right=0x20, down=0x40, left=0x80, cross=0x4000, square=0x8000, circle=0x2000)
def lid(): return int.from_bytes(bytes.fromhex(call('read_ram', addr=hex(LEVEL), len=4)['hex']), 'little')
def press(names, n, after=0):
    call('set_input', port=1, buttons=hex(0xFFFF ^ sum(B[x] for x in names.split('+')))); frames(n); call('clear_input'); frames(after)
def ask(want, seconds=40):
    for _ in range(4):                                   # the game ignores a request made during a transition
        call('write_bulk', addr=hex(ASK), hex=want.to_bytes(4, 'little').hex()); end = time.time() + seconds / 4
        while lid() != want and time.time() < end: time.sleep(0.2)
        if lid() == want: return True
    return False
saved_argv = sys.argv; sys.argv = ['route.py', 'load']
try: runpy.run_path(os.path.join(W, 'tools', 'run', 'route.py'), run_name='__main__')
except SystemExit as e:
    if e.code not in (0, None): raise
sys.argv = saved_argv; call('clear_input'); call('turbo', enabled=0); frames(100)
present = [int(p, 16) for p in os.environ.get('LEVELS', '').split(',') if p] or ROUND
def sound():
    a = call('audio_stats'); t = {x['name']: x for x in a['taps']}
    return a['underruns'], t['spu_out']['audible'], t.get('host', {}).get('frames', 0) / (t.get('host', {}).get('rate') or 44100)
def hd():
    h = call('hd_textures'); return h.get('draw_queries', 0), h.get('applied_draws', 0)
pid = subprocess.check_output(['lsof', '-t', f'-iTCP:{os.environ.get("PSX_PORT") or 4474}', '-sTCP:LISTEN'], text=True).split()[0]
def memory():
    return int(subprocess.check_output(['ps', '-o', 'rss=', '-p', pid], text=True).strip()) // 1024
t0 = last = time.time(); f1 = call('frame')['frame']; s0 = s1 = sound(); h1 = hd(); bad = []; turn = -1; slowest = 99; seen = []; skipped = []
while time.time() - t0 < MINUTES * 60:
    want = int((time.time() - t0) / 120)
    if want != turn:
        turn = want; level = present[turn % len(present)]
        if lid() != WARP and not ask(WARP): bad.append('the warp room did not come back at %.0f s' % (time.time() - t0)); break
        frames(300)
        if ask(level): seen.append(level); frames(200)
        else: skipped.append(level)
    steer = random.choice(['up', 'up', 'up', 'left', 'right', 'down', None])
    if steer: press(steer, random.randint(10, 40))
    press(random.choice(['cross', 'square', 'circle', 'cross']), random.randint(6, 16), random.randint(4, 30))
    now = time.time()
    if now - last < 30: continue
    f, s, d, h = call('frame')['frame'], sound(), call('dispatch_stats'), hd(); v = (f - f1) / (now - last); slowest = min(slowest, v); q = h[0] - h1[0]
    print('SOAK %s %5.0f s level %02X %5.2f a second underruns %d audible %.1f s unknown %s interpreted %s hd %s %d MB' % (
        time.strftime('%H:%M:%S'), now - t0, lid(), v, s[0] - s1[0], (s[1] - s1[1]) / 44100, d.get('miss_total'),
        call('dirty_ram_stats').get('insns_run'), '%.1f%%' % (100 * (h[1] - h1[1]) / q) if q else '-', memory()), flush=True)
    if v < 49: bad.append('%.1f VBlanks a second at %.0f s' % (v, now - t0))
    if s[0] != s1[0]: bad.append('%d sound gaps before %.0f s' % (s[0] - s1[0], now - t0))
    if s[1] == s1[1]: bad.append('silence before %.0f s (level %02X)' % (now - t0, lid()))
    if d.get('miss_total'): bad.append('unknown code at %.0f s' % (now - t0))
    last, f1, s1, h1 = now, f, s, h
d = time.time() - t0; s = sound(); picture(os.path.join(W, 'logs', 'route', 'soak-end.png')); frames(10)
print('SOAK %.1f minutes, slowest half minute %.2f VBlanks a second, sound gaps %d, host read %.0f s of sound, %d MB at the end' % (d / 60, slowest, s[0] - s0[0], s[2] - s0[2], memory()))
print('SOAK levels', ' '.join('%02X' % x for x in seen), ' not reached:', ' '.join('%02X' % x for x in skipped) or 'none')
if s[2] - s0[2] < 0.95 * d: bad.append('the sound device did not read the sound: the gap count says nothing')
if bad: sys.exit('FAILED: ' + '; '.join(bad[:10]))
print('SOAK OK')
