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

## The save screen (seen, 2026-12-29)
The save is offered at the end of Tawna's bonus round (level 0x24 for N. Sanity Beach, side view, forward = x goes up). Test shortcut: from the
map, ask for 0x24 by a memory write, then carry Crash along x by writing his position (+0x80) every two pictures, 262 steps of 12000. The screen
"SAVE POINT, 0% COMPLETE!" comes up with Tawna and a stone platform. No button opened a menu there, no password was shown, and every place
tried to drop Crash either kept that screen or lost him (back to the map). So nothing was saved. To try next: find the platform object in
memory and land Crash on it from above, or play the round's own end with the pad.

## Music (measured, 2026-12-29, measure program, Mac mini)
Sound output over 20 s: title -25.6 dBFS (peak 24006 of 32767), N. Sanity Beach with Crash standing still -21.1 dBFS (peak 29677). Seconds of
complete silence come while the game loads. Not compared with the level of the original console.
