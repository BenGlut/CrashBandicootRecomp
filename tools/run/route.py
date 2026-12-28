#!/usr/bin/env python3
"""route.py load | save | lang <n>: drive the running game (port 4474) by the level number in memory. Pictures: logs/route. Exit 0 = seen.
DISC=2 in front: the American program (its own level address and save name).
save      the title, New Game, START until the warp room, the LOAD/SAVE screen, a save named ABC on saves-test/card1.mcd.
load      the title, Load Game, the save in saves-test/card1.mcd, the warp room, Turtle Woods, with sound and no unknown call.
          The card must hold a save of this disc (route.py save).
lang <n>  LANGUAGE moved n times to the right (1 to 4), New Game, Cortex's scene, the intro level, its pause menu (pictures lang<n>-*).
          Not through Load Game: a save brings back the language it was made with.
Start it with tools/run/run.sh build-release tools/run/route.py <mode>."""
import json, os, sys, time
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(W, 'tools', 'run'))
from dbg import call, frames, picture
if sys.argv[1:2] not in (['load'], ['save'], ['lang']): sys.exit(__doc__)
GOAL = sys.argv[1]; N = int(sys.argv[2]) if GOAL == 'lang' else 0
US = os.environ.get('DISC') == '2'; SAVE = b'BASCUS-94154' if US else b'BESCES-00967'
def t(n): return n * 6 // 5 if US else n          # the same time at 60 VBlanks a second as at 50
OUT = f'{W}/logs/route'; os.makedirs(OUT, exist_ok=True)
LEVEL = 0x8005F3EC if os.environ.get('DISC') == '2' else 0x8005F684; TITLE, WARP, INTRO = 0x3C, 0x02, 0x1C             # NOTES.md, "Memory"
B = dict(start=0x8, up=0x10, right=0x20, down=0x40, left=0x80, cross=0x4000)
def lid(): return int.from_bytes(bytes.fromhex(call('read_ram', addr=hex(LEVEL), len=4)['hex']), 'little')
def shot(n): picture(f'{OUT}/{GOAL}{N or ""}-{n}.png'); frames(10)          # the picture is written at the next frame
def fail(why): shot('failed'); sys.exit(f'FAILED: {why} (level {lid():#x}, frame {call("frame")["frame"]})')
def press(name, n=8, after=20):
    call('set_input', port=1, buttons=hex(0xFFFF ^ B[name])); frames(n); call('clear_input'); frames(after)
def turbo(on): call('turbo', enabled=int(on))
def said(what):
    a = call('audio_stats'); t = {x['name']: x for x in a['taps']}
    print(f'{what}: level {lid():#x} frame {call("frame")["frame"]}, sound audible {t["spu_out"]["audible"]} of {t["spu_out"]["frames"]} '
          f'frames, peak {t["spu_out"]["peak"]}, underruns {a["underruns"]}, unknown {call("dispatch_stats").get("miss_total")}', flush=True)
    return t['spu_out']['audible']
for _ in range(120):
    try: call('frame'); break
    except (OSError, ValueError): time.sleep(0.5)
else: sys.exit('FAILED: the debug server never answered')
CARDS = (os.environ.get('CARD') or f'{W}/saves-test/card1.mcd').split(':')   # a kit keeps its card elsewhere, in one of two places
def saved():
    return any(os.path.isfile(c) and SAVE in open(c, 'rb').read(0x2000) for c in CARDS)
if GOAL == 'load' and not saved(): sys.exit('FAILED: no save of this disc on the card')
if GOAL == 'save' and saved(): sys.exit('FAILED: the card already holds a save of this disc: this test starts without one')
turbo(1); limit = time.time() + 300
while lid() != TITLE or call('frame')['frame'] < 2600:          # the menu takes the pad from about frame 2500
    if time.time() > limit: fail('the title never came')
    time.sleep(0.2)
turbo(0); frames(200); shot('title'); said('title')
if GOAL == 'lang':
    press('down', 6); press('down', 6)
    for _ in range(N): press('right', 6, 120)
    shot('title-chosen'); press('up', 6); press('up', 6); press('cross', 8, 600); shot('scene')
    turbo(1); limit = time.time() + 300
    while lid() != INTRO:
        if time.time() > limit: fail('the intro level never came')
        time.sleep(0.2)
    for k in range(1, 5): frames(900); shot(f'scene{k}')      # 0x1C is there from Cortex's scene on; the level comes about 3000 frames later
    turbo(0); frames(300); shot('level'); said('intro level'); press('start', 8, 250); shot('pause'); frames(50)
    if call('dispatch_stats').get('miss_total') != 0: fail('code was called that nobody translated')
    print(f'ROUTE OK: lang {N}'); sys.exit(0)
if GOAL == 'save':
    press('cross', 8, t(600)); turbo(1); limit = time.time() + 420      # New Game; START passes Cortex's scene and the intro level
    while lid() != WARP:
        if time.time() > limit: fail('the warp room never came')
        press('start', 8, 120); press('cross', 8, 240)
    frames(900); turbo(0); frames(200)
    for _ in range(3): press('cross', 8, 200)                          # what is still said in the warp room
    frames(400); shot('warproom')
    press('left', 42 if US else 48, t(30)); shot('left'); press('up', t(30), t(20)); press('up', t(40), t(60))
    frames(1500); shot('loadsave')                                      # the card is read first: slow
    press('cross', 8, 700); shot('slots'); press('cross', 8, 900); shot('name')
    for k in (0, 1, 2):                                                 # A, B, C
        if k: press('right', 6, 15)
        press('cross', 8, 15)
    for _ in range(4): press('down', 6, 15)
    shot('done'); press('cross', 8, 1200); shot('saved'); time.sleep(3)
    if not saved(): fail('no save on the memory card')
    print('ROUTE OK: save'); sys.exit(0)
press('down', 6)
press('cross', 8, 700); shot('card'); frames(1500); shot('slots')      # the card is read first: slow
press('cross', 8, 700); shot('chosen'); turbo(1); limit = time.time() + 300
while lid() != WARP:
    if time.time() > limit: fail('the warp room never came')
    time.sleep(0.2)
frames(600); turbo(0); frames(100); shot('warproom'); before = said('warp room')
press('up', 150, 0); turbo(1); limit = time.time() + 120        # Turtle Woods is the door in front
while lid() == WARP:
    if time.time() > limit: fail('no level was entered')
    press('up', 30, 30)
frames(900); turbo(0); frames(100); shot('level'); level = lid(); said('level')
press('up', 150, 0); frames(100); shot('level-walk'); after = said('level, walked')
press('start', 8, 120); shot('pause'); print('perf', json.dumps(call('perf', window_ms=5000)))
print('interpreter instructions', call('dirty_ram_stats').get('insns_run'))
if after <= before: fail('no sound in the level')
if call('dispatch_stats').get('miss_total') != 0: fail('code was called that nobody translated')
print(f'ROUTE OK: load, warp room, level {level:#x}')
