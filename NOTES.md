# Crash Bandicoot (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 1 track, no CD audio.
- Track 1: 629,623,344 bytes, MD5 c50abf968e9c2edff47ad8235d84c04a, SHA-1 e95b3dd1deebf32f33a7194535353cc8f2d7cab5, CRC-32 fd11eb1e.
- Serial SCES-00344, volume SCES-00344. Program SCES_003.44: load 0x80010000, entry 0x800407FC, size 0x46800.

## Files (read, 2026-12-28)

`SYSTEM.CNF`, the program, `ZBSPTREE.WAD` (320 MB) and pairs `.NSD` / `.NSF` in `S0` to `S3`. No XA, no STR, no CD audio, no other code file.
The level archives mix plain pages (magic 0x1234) and compressed ones (0x1235), unlike Crash 2 and 3.

## Level number (read, 2026-12-28)

0x800563F0 = number of the loaded level (the number of its file; 0x19 is the title). 0x800563F4 = level asked for (-1 = none, -2 = special).
Used by test scripts only.
0x80056390 = pointer to Crash's object; his position x, y, z is at +0x80 of it (seen in N. Sanity Beach, level 0x9; forward = z goes down).

## Code

To be studied: other code files (`tools/study/scan_code.py`), overlays and their load addresses, frame step, pads.

- Overlays known ahead go in `aot/overlays.json` (psxrecomp docs/AOT_SHARDING.md); the build takes it when it is there.
- When one loads below 0x80056800, the end of the program, `[runtime] overlay_region_floor` in `game.toml` has to be lowered to its address.

## Commands

Heavy jobs go one at a time through `tools/heavy_lock.sh`. Debug port 4481. The disc is read from `ISO/`, which git ignores.
Start one only if the one before ended with 0.

```bash
tools/heavy_lock.sh crash1-gen tools/run/generate.sh
tools/heavy_lock.sh crash1-build tools/run/build.sh
tools/heavy_lock.sh crash1-first tools/run/run.sh build-release tools/run/first_run.py
```

## Replaying a route found with save states
On the paused, stepped game every `savestate` save or load takes one stepped frame, so the moves a search kept are not the same play when
they are replayed one after the other: Crash drifts and dies within a few moves. Three neutral frames after each move give the same play
(measured on 14 moves: same position after every move). `tools/run/level.py` (`TAIL`) does it for `search.py` and `film.py`.

## The save (proven, 2026-12-29)
The save is offered at the end of Tawna's bonus round (level 0x24 for N. Sanity Beach, side view, forward = x goes up). The round has depth:
its save platform stands behind the line Crash walks on (platform at x 2.45 million, z about -280000). Walk to it, then up and jump; "SAVE
POINT" shows, and about 20 seconds later the memory card menu opens. Earlier attempts only jumped along x and never landed on it.
`tools/run/save_proof.py` does it: N. Sanity Beach to its end, level 2 entered from the map, the round asked by one memory write to
0x800563F4 (the three tokens were not collected), played with the pad, saved in block 1; a second start loads it. A save made in a round
counts the levels finished before the one it was asked from: asked from level 1 it holds 0 of 32, from level 2 it holds 1 of 32.

## N. Sanity Beach to its end (proven, 2026-12-29)
`tools/run/play_n_sanity.py`: 62 moves from a new game, pad only, to the end screen (level 0x2D). The moves were found in short pieces, each
tried from a save state, then replayed from a new game. A new game is the same play every time when the game starts paused and is stepped
(`Game.new_game`).

## Music (measured, 2026-12-29, measure program, Mac mini)
Sound output over 20 s: title -25.6 dBFS (peak 24006 of 32767), N. Sanity Beach with Crash standing still -21.1 dBFS (peak 29677). Seconds of
complete silence come while the game loads. Not compared with the level of the original console.

## HD textures: what the disc holds (2026-12-29)

20-minute test with HD 4x from the 0.2.0 kit on a Mac mini (M4), levels 09 0A 03 05 0E 11 16 1D 22 26: slowest half minute 49.71
VBlanks a second, 0 sound gaps, 802 MB at the end, 7,598 pictures preloaded (342 MiB, 648 ms).

`tools/assets/crash1_textures.py` reads every texture from the disc; `crash1_hdpack.py` makes the pack with the common DualPass HD tool
(`dualpass.py`, `dualpass_dml.py`: copies of the framework's, not edited here). Structures read in the public sources of CrashEdit and of the
c1 reimplementation, then checked against the names the running game asked for.

- **Disc:** 44 level archives (`*.NSF`) of 64 KiB chunks; chunks with magic 0x1235 are packed. 151 texture pages (chunk type 1, uploaded whole,
  256 x 128 words). `ZBSPTREE.WAD` (320 MB) is no texture source: no chunk headers in it (one sector in 16 sampled).
- **Page textures:** described by model entries (type 2), scenery (type 3) and animations in script entries (type 11: sprites, fonts, screen
  pieces). About 6,400 pictures. An animated scenery face (flag: low byte of its word) has one colour word, then one place word a frame,
  twice as many frames as its mask counts (waterfalls, water, fire).
- **Title and map screens:** not pages but 16 x 16 tiles of 8 bits (entry type 15, 32 columns), palettes in type 18, the screen described by
  type 17. Each tile is uploaded alone (8 words x 16 lines): 1,200 pictures. The AI pass sees the neighbouring tiles.
- **Engine names:** the palette hash covers the palette from its first entry, over as many entries as the used range is long (not from the
  lowest used entry). `xxh3.py` matches the engine's copy (`tools/assets/test_xxh3.py`).
- **Loading screens:** 39 of the 44 `*.NSD` end with a 432 x 144 picture of 8 bits and its palette of 256 colours. The game turns it into
  16 bits and writes it straight into the frame buffer (rows of 8 lines, `LoadImage` to x 552): not a texture, so no pack replaces it.
- **Empty tiles** of the screens are in the pack too: they show nothing, but without them they count as misses.
- **Pack:** 7,598 pictures, all with both passes, about 250 MB on disk, 88 s on a Mac mini (M6). From the kit (0.1.0 updated): switch on, pack made, game running 81 s after
  opening, 7,640 files under mods/, 79,784 of 79,784 draws in HD on the map. `tools/run/kit.sh update|look|hd`.

### The engine and pages past the right edge

8-bit pages at VRAM x 960 reach past x 1024. The engine refused them whole (`query_rect` of `hashed_texture_pack.cpp`), even when the draw
read nothing past the edge: level 05 stayed at 81 % with every picture in the pack. Fixed in our engine branch (only the texels read must
stay inside). Found by printing each draw left original in a diagnostic build.

### Save states

A state loaded restages video memory, and a `texupload` pack then forgot every upload (original textures until the next level). Engine fix
of Crash 3 0.4.0 taken (`.hdres` sidecar). Level 16: 1354 of 1354 draws in HD before a save, 1364 of 1364 after loading it.
Switching the pack off and on in a running level (debug command only) still leaves the pages already loaded in the original textures.

### Dithering

Compared in five levels with HD on (rule C92): "on" (the console's grid) leaves a visible pattern on pale skies and dark rocks at 4x;
"fine" and "off" look clean, with no bands in "off" either. `game.toml` says "fine": it keeps the console's smoothing of gradients.

### Counting

`tools/run/coverage.py` (rule C29): a stepped run from power on; levels are opened by writing 0x800563F4. `tools/run/hd_state.sh` chooses
the pack. A headless game counts nothing (software renderer): use the hidden window.
