#!/usr/bin/env python3
"""crash1_hdpack.py <disc.cue> --out <pack folder> [--ai [folder]] [--gpu N] [--every N]: the HD texture pack of Crash Bandicoot (Europe), made on
the player's computer from the player's disc with DualPass HD (dualpass.py). Contains no game data. The launcher runs it (crash1.hd-textures).
  disc    crash1_textures.py: every texture that the level archives describe, one picture a texture
  pack    replacements/texupload-*.png, the engine's names for what the game uploads; config.yaml lets the textures that stay on a page
          rewritten in part keep their names"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crash1_textures as t
import dualpass as d

VERSION = 1
CONFIG = 'MaxVRAMWriteSplits: 1024\n'

def read(source, only, say):
    found = sorted(t.textures(t.Disc(source), lambda i, n: say(.1 + .02 * i / n, 'Reading the disc: %d of %d archives' % (i, n))).items())
    arts = []; names = []
    for name, (w, h, semi, colours, around) in found[::int(only or 1)]:
        pal = sorted(set(colours)); at = {c: i for i, c in enumerate(pal)}; px = [at[c] for c in colours]; names.append((name, len(arts), None, semi))
        if around is None: arts.append(d.texture(w, h, px, pal)); continue
        side = w + 2 * d.PAD                            # a screen tile: both passes see its neighbours instead of its own border
        arts.append(d.Art(w, h, tuple(px), pal, [v or 0x8000 for v in d.filled(around, side, h + 2 * d.PAD)], d.PAD, line=d.solid, more=(False, False)))
    return arts, names

if __name__ == '__main__':
    d.run(d.Tool('Crash Bandicoot', 'crash1_hdpack.py', VERSION, 'replacements', read, __doc__, only=('--every', 'one texture in N, for a test'),
                 few=1000, config=CONFIG))
