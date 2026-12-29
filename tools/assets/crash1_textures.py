"""crash1_textures.py: the textures of Crash Bandicoot (Europe, SCES-00344), read from the player's own disc. Python 3, standard library only.

The level archives (*.NSF) hold chunks of 64 KiB, some of them packed (magic 0x1235). A texture page is a chunk (256 x 128 video memory
words) that the game uploads whole. Its textures are described in three kinds of entries:
  2 models    each textured polygon points to 12 bytes: colour and flags, the page's id, the place in the page
  3 scenery   each textured polygon points to 8 bytes (colour and flags, the place) and takes its page from the 8 ids in the entry's head;
              an animated one has one place word a frame after its colour word (waterfalls, fire, belts)
  11 scripts  animations of sprites, letters and screen pieces: the page's id, then 8 bytes a picture
The flags byte: bit 7 textured, bits 6-5 blending (3 = none), bits 3-0 the palette's x. The place word: bits 0-4 y, 6-12 the palette's row,
13-17 x, 18-19 part of the page, 20-21 colour depth, 22-31 the size (4 << (n % 5) wide, 4 << (n // 5 % 5) high) and the corners' order.
The title and map screens are not made of pages but of tiles, see screens().
Structures read in the public sources of CrashEdit (cbhacks) and of the c1 reimplementation (wurlyfox), then checked against the game."""
import collections, os, re, struct
from xxh3 import xxh3

class Disc:
    """the files of a disc image: a .cue, a raw .bin (2352 bytes a sector) or a 2048-byte image"""
    def __init__(self, path):
        if path.lower().endswith('.cue'):
            with open(path, encoding='utf-8', errors='replace') as f: name = re.search(r'^\s*FILE\s+"?(.+?)"?\s+BINARY', f.read(), re.M | re.I)
            if not name: raise ValueError('no data file in ' + path)
            path = os.path.join(os.path.dirname(os.path.abspath(path)), name[1])
        self.f = open(path, 'rb'); head = self.f.read(16)
        self.size, self.skip = (2352, 24 if head[15:16] == b'\x02' else 16) if head[:12] == b'\x00' + b'\xff' * 10 + b'\x00' else (2048, 0)
        top = self.sector(16)
        if top[1:6] != b'CD001': raise ValueError('not a disc image this tool can read: ' + path)
        self.files = {}; self.walk(struct.unpack_from('<I', top, 158)[0], struct.unpack_from('<I', top, 166)[0], '', 0)
    def sector(self, n):
        self.f.seek(n * self.size + self.skip); return self.f.read(2048)
    def walk(self, lba, size, folder, depth):
        for n in range((size + 2047) // 2048):
            s = self.sector(lba + n); o = 0
            while o + 33 < len(s) and s[o]:
                length, flags = s[o + 32], s[o + 25]; name = s[o + 33:o + 33 + length]
                at, big = struct.unpack_from('<I', s, o + 2)[0], struct.unpack_from('<I', s, o + 10)[0]
                if name not in (b'\x00', b'\x01'):
                    path = folder + name.decode('ascii', 'replace').split(';')[0]
                    if flags & 2:
                        if depth < 8: self.walk(at, big, path + '/', depth + 1)
                    else: self.files[path] = at, big
                o += s[o]
    def read(self, path):
        lba, size = self.files[path]
        return b''.join(self.sector(lba + n) for n in range((size + 2047) // 2048))[:size]

def u32(b, o): return struct.unpack_from('<I', b, o)[0]

def unpack(data, p):
    """the packed chunk at p -> (its 64 KiB, the place after it)"""
    length, skip = u32(data, p + 4), u32(data, p + 8); s = p + 12; out = bytearray()
    while len(out) < length:
        c = data[s]; s += 1
        if c & 0x80:
            v = (c & 0x7f) << 8 | data[s]; s += 1
            back, span = v >> 3, v & 7; span = 64 if span == 7 else span + 3
            if not back or back > len(out): raise ValueError('a packed chunk points before its start')
            if back >= span: out += out[-back:len(out) - back + span]
            else:
                for _ in range(span): out.append(out[-back])
        else: out += data[s:s + c]; s += c
    if len(out) != length or length > 0x10000: raise ValueError('a packed chunk has the wrong size')
    s += skip; tail = 0x10000 - length; out += data[s:s + tail]
    return bytes(out), s + tail

def chunks(data):
    """the 64 KiB chunks of one archive, the packed ones opened"""
    p = 0
    while p + 4 <= len(data):
        magic = struct.unpack_from('<H', data, p)[0]
        if magic == 0x1235: c, p = unpack(data, p)
        else: c = data[p:p + 0x10000]; p += 0x10000
        if len(c) == 0x10000: yield c

def entries(data):
    """-> ({page id: 64 KiB}, [(entry id, entry type, items)]) of one archive"""
    pages = {}; out = []
    for c in chunks(data):
        magic, kind = struct.unpack_from('<HH', c)
        if magic != 0x1234: continue
        if kind == 1: pages[u32(c, 4)] = c; continue
        n = u32(c, 8)
        if n >= 4000: continue
        off = [u32(c, 16 + 4 * i) for i in range(n + 1)]
        for a, b in zip(off, off[1:]):
            e = c[a:b]
            if len(e) < 20 or u32(e, 0) != 0x0100ffff or u32(e, 12) > 512: continue
            it = [u32(e, 16 + 4 * i) for i in range(u32(e, 12) + 1)]
            out.append((u32(e, 4), u32(e, 8), [e[x:y] for x, y in zip(it, it[1:])]))
    return pages, out

def records(pages, found, seen=None):
    """(page id, flags byte, place word) for every description in one archive's entries"""
    for eid, kind, items in found:
        if kind == 2 and len(items) >= 2:
            h, polys = items[0], items[1]
            for o in range(0, len(polys) - 7, 8):
                s = 0x14 + 4 * (struct.unpack_from('<H', polys, o + 6)[0] & 0x7fff)
                if s + 12 <= len(h) and h[s + 3] & 0x80: yield u32(h, s + 4), h[s + 3], u32(h, s + 8)
        elif kind == 3 and len(items) >= 2 and len(items[0]) >= 0x40:
            h, polys = items[0], items[1]; ids = [u32(h, 0x20 + 4 * i) for i in range(8)]
            for o in range(0, len(polys) - 7, 8):
                a, b = struct.unpack_from('<II', polys, o); s = 0x40 + 4 * (a >> 8 & 0xfff)
                if s + 8 > len(h) or not h[s + 3] & 0x80: continue
                # an animated face: one colour word, then one place word a frame, twice as many frames as its mask counts
                for at in range(s + 4, s + 4 + 4 * (2 * (1 + (b >> 1 & 15)) if b & 255 else 1), 4):
                    if at + 4 <= len(h): yield ids[a >> 5 & 7], h[s + 3], u32(h, at)
        elif kind == 11 and len(items) > 5:
            R = items[5]
            for o in range(4, len(R) - 3, 4):
                page = u32(R, o)
                if page not in pages: continue
                what = R[o - 4]
                if what == 2: at = [o + 4 + 8 * i for i in range(R[o - 2])]
                elif what == 3: at = [o + 4 + 12 * i for i in range(63)] + [o - 4 + 764]
                elif what == 5: at = [o + 8 + 16 * i for i in range(u32(R, o + 4) if u32(R, o + 4) < 4000 else 0)]
                else: continue
                if seen is not None: seen[what] += 1
                for s in at:
                    if s + 8 <= len(R) and R[s + 3] & 0x80: yield page, R[s + 3], u32(R, s + 4)

def place(flags, word):
    """-> (depth 0/1/2, blended, palette row, palette x, x, y, width, height) in texels of the page"""
    depth = word >> 20 & 3; code = word >> 22
    w, h = 4 << code % 5, 4 << code // 5 % 5
    x = (64 << 2 - depth) * (word >> 18 & 3) + (2 << 2 - depth) * (word >> 13 & 31) if depth < 3 else 0
    return depth, flags >> 5 & 3 != 3, word >> 6 & 127, (flags & 15) * 16, x, 4 * (word & 31), w, h

def archives(disc): return sorted(p for p in disc.files if p.upper().endswith('.NSF'))

PILE = 32        # pictures on one spot from which a pile becomes one picture; the engine gives up on a draw that more than 64 of them touch

def whole(rects):
    """-> the crops to make for one page and palette, rects being (x, y, width, height). A scrolling texture is described once for each position
    of its window: up to 205 crops on top of each other (Crash 3: the water of level 0x18, which then stayed original). Such a pile becomes the one crop
    that holds them all; any other crop is left as described."""
    piles = []                                              # [(box, members)]: crops that touch, directly or through others
    for x, y, w, h in sorted(rects):
        box = x, y, x + w, y + h; members = [(x, y, w, h)]; rest = []
        for other, more in piles:
            if box[0] < other[2] and other[0] < box[2] and box[1] < other[3] and other[1] < box[3]:
                box = min(box[0], other[0]), min(box[1], other[1]), max(box[2], other[2]), max(box[3], other[3]); members += more
            else: rest.append((other, more))
        piles = rest + [(box, members)]
    out = []
    for (left, top, right, bottom), members in piles:
        high = collections.Counter((i, j) for x, y, w, h in members for i in range(x // 4, (x + w + 3) // 4) for j in range(y // 4, (y + h + 3) // 4))
        out += [(left, top, right - left, bottom - top)] if max(high.values()) > PILE else members
    return sorted(out)

PAD = 8

def colour(p, semi=False): return 0 if p == 0 else (p & 0x7fff | (p & 0x8000 if semi else 0)) or 0x8000

def screens(found):
    """the pictures of the title and map screens, from one archive: a map data entry (17) lists palettes (18, 256 colours each) and 32 columns of
    16x16 tiles (15): in each tile the number of its palette, then 256 bytes. -> [(width, height, {(column, row): (bytes, 256 words of palette)})]"""
    E = {e: (kind, items) for e, kind, items in found}; out = []
    for kind, items in E.values():
        if kind != 17 or len(items[0]) != 560: continue
        w = struct.unpack('<140I', items[0]); pals = [x for i in w[30:76] if i in E and E[i][0] == 18 for x in E[i][1] if len(x) == 512]
        tiles = {}
        for column, i in enumerate(w[108:140]):
            if i not in E or E[i][0] != 15: continue
            for row, x in enumerate(E[i][1]):
                if len(x) != 260: continue
                n = struct.unpack_from('<i', x)[0]
                if 0 <= n < len(pals): tiles[column, row] = x[4:], pals[n]
        if tiles: out.append((16 * (1 + max(c for c, r in tiles)), 16 * (1 + max(r for c, r in tiles)), tiles))
    return out

def tiles(found, out):
    """adds the tiles of one archive's screens to out. The game uploads each tile by itself (8 words x 16 lines): the name holds the hash of its
    bytes and that of its palette up to the last colour it uses. around: the colours of the screen around the tile, PAD texels wide, holes as 0"""
    for W, H, cells in screens(found):
        picture = [0] * (W * H)
        for (c, r), (px, pal) in cells.items():
            look = struct.unpack('<256H', pal)
            for j in range(16): picture[(16 * r + j) * W + 16 * c:(16 * r + j) * W + 16 * c + 16] = [colour(look[i]) for i in px[16 * j:16 * j + 16]]
        for (c, r), (px, pal) in sorted(cells.items()):
            high = max(px); name = 'texupload-P8-%016X-%016X-8x16-0-0-16x16-P0-%d.png' % (xxh3(px), xxh3(pal[:2 * high + 2]), high)
            if name in out: continue
            look = struct.unpack('<256H', pal); colours = [colour(look[i]) for i in px]
            around = [picture[min(max(16 * r + y, 0), H - 1) * W + min(max(16 * c + x, 0), W - 1)] for y in range(-PAD, 16 + PAD) for x in range(-PAD, 16 + PAD)]
            out[name] = 16, 16, False, colours, around                   # an empty tile too: the game draws it, it then counts as replaced

def textures(disc, progress=lambda done, total: None):
    """-> {name under which the engine asks for it: (width, height, semi-transparent, 15-bit colours, around)}; a colour of 0 is a hole, bit 15
    marks a colour of a see-through texture that is blended; around: None, or what lies around a screen tile (see tiles())"""
    every = {}; groups = {}; loaded = []; out = {}
    paths = archives(disc)
    for i, path in enumerate(paths):
        progress(i, len(paths)); pages, found = entries(disc.read(path)); every.update(pages); loaded.append(found); tiles(found, out)
    for found in loaded:
        for page, flags, word in records(every, found):
            if page not in every: continue
            depth, semi, cy, cx, X, Y, W, H = place(flags, word)
            if depth > 1 or X + W > 256 * (4 >> depth) or Y + H > 128 or cx + (16 if depth == 0 else 256) > 256: continue
            groups.setdefault((page, depth, semi, cy, cx), set()).add((X, Y, W, H))
    hashes = {k: '%016X' % xxh3(v) for k, v in every.items()}; words = {k: struct.unpack('<32768H', v) for k, v in every.items()}
    palettes = {}; cut = {}
    for (page, depth, semi, cy, cx), rects in sorted(groups.items()):
        ppw = 4 >> depth; size = 16 if depth == 0 else 256; m = words[page]
        for X, top, W, H in whole(rects):
            at = page, depth, X, top, W, H
            if at not in cut:
                index = [m[(top + j) * 256 + (X + i) // ppw] >> ((X + i) % ppw * (16 // ppw)) & (size - 1) for j in range(H) for i in range(W)]
                cut[at] = index, max(index)
            index, high = cut[at]; key = page, cy, cx, high
            if key not in palettes: palettes[key] = '%016X' % xxh3(struct.pack('<%dH' % (high + 1), *m[cy * 256 + cx:cy * 256 + cx + high + 1]))
            name = 'texupload-%sP%d-%s-%s-256x128-%d-%d-%dx%d-P0-%d.png' % ('ST' if semi else '', 4 if depth == 0 else 8, hashes[page],
                                                                          palettes[key], X, top, W, H, high)
            if name in out: continue
            colours = [colour(m[cy * 256 + cx + i], semi) for i in index]
            if any(colours): out[name] = W, H, semi, colours, None
    return out
