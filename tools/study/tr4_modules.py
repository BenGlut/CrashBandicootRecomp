#!/usr/bin/env python3
"""tr4_modules.py <GAMEWAD.OBJ> [out folder]: the relocatable code of Tomb Raider IV and Chronicles on PlayStation.
GAMEWAD.OBJ starts with (offset, size) pairs; each level block holds two pieces of code:
  head      [u32 image size][u32 reloc bytes][image][reloc words, ending 0xFFFFFFFF]   at the start of the block
  code wad  the last 0x4A080 bytes (Chronicles: head at 0x42000 of the block, wad the last 0x6901C): records of 5 words (image offset, size, reloc offset, size, id), offsets from the wad's start
Reloc word = offset in the image | kind: 0 ABS32, 1 HI16 (a second word holds the addend), 2 LO16, 3 J26.
Prints each distinct module (size, hash, levels that hold it) and whether its reloc list is well formed; with a folder, writes the images
(game data: an ignored folder only). A disc with another wad length gets "no code wad": add it to WADS."""
import os, sys, struct, hashlib, collections
WADS = (0x4A080, 0x6901C)      # the code wad's length: The Last Revelation, Chronicles (French disc)
def reloc_ok(rel, size):
    w = struct.unpack('<%dI' % (len(rel) // 4), rel); q = 0
    if not w or w[-1] != 0xFFFFFFFF: return False
    while q < len(w) - 1:
        e = w[q]; q += 1
        if (e & ~3) > size - 4: return False
        q += (e & 3) == 1
    return q == len(w) - 1
def modules(d):
    for p in (0, 0x42000):                      # the head module: at the block's start (IV), at 0x42000 (Chronicles)
        if p + 8 > len(d): break
        s, l = struct.unpack_from('<II', d, p)
        if s % 4 or l % 4 or not 0 < s or p + 8 + s + l > len(d): continue
        if p and not (s > 0x100 and l >= 4 and reloc_ok(d[p + 8 + s:p + 8 + s + l], s)): continue
        yield 'head', d[p + 8:p + 8 + s], d[p + 8 + s:p + 8 + s + l]; break
    for WAD in WADS:
        base, i = len(d) - WAD, 0
        while base >= 0 and i < 0x100:
            io, isz, ro, rsz, ident = struct.unpack_from('<5I', d, base + i * 20)
            if not (0x800 <= io < WAD and io % 0x800 == 0 and 0 < isz and io < ro < WAD and 0 < rsz and io + isz <= WAD and ro + rsz <= WAD): break
            yield 'id%d' % ident, d[base + io:base + io + isz], d[base + ro:base + ro + rsz]; i += 1
        if i: break
if __name__ == '__main__':
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    b = open(sys.argv[1], 'rb').read(); out = sys.argv[2] if len(sys.argv) > 2 else None; seen = collections.OrderedDict(); levels = wads = 0
    for k in range(1, 256):
        o, l = struct.unpack_from('<II', b, k * 8)
        if l < 8 or o + l > len(b): continue
        m = list(modules(b[o:o + l]))
        if not m: continue
        levels += 1; wads += len(m) > 1
        for name, img, rel in m:
            h = hashlib.sha256(img + rel).hexdigest()[:12]
            seen.setdefault(h, [name, img, rel, []])[3].append(k)
    bad = 0
    for h, (name, img, rel, ks) in seen.items():
        ok = reloc_ok(rel, len(img)); bad += not ok
        print(f'{name:6s} {h} image {len(img):#7x} reloc {len(rel):#6x} in {len(ks):2d} level blocks {"ok" if ok else "BAD"}')
        if out: os.makedirs(out, exist_ok=True); open(os.path.join(out, f'{name}-{h}.bin'), 'wb').write(img)
    print(f'{levels} level blocks, {wads} with a code wad; {len(seen)} distinct modules, {sum(len(v[1]) for v in seen.values())} bytes of images, {bad} badly formed')
    if not wads: print('no code wad of the expected length')
    raise SystemExit(1 if bad or not seen else 0)
