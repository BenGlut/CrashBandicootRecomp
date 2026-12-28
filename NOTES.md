# Crash Bandicoot (Europe (PAL)): notes

"Read" means read in the code or on the disc; nothing here was seen in a running game yet, unless it says so.

## Disc

- 1 track, no CD audio.
- Track 1: 629,623,344 bytes, MD5 c50abf968e9c2edff47ad8235d84c04a, SHA-1 e95b3dd1deebf32f33a7194535353cc8f2d7cab5, CRC-32 fd11eb1e.
- Serial SCES-00344, volume SCES-00344. Program SCES_003.44: load 0x80010000, entry 0x800407FC, size 0x46800.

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
