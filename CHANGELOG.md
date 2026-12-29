# Changelog

Newest first. Versions follow `0.MINOR.PATCH`: MINOR for something new for the player, PATCH for corrections only.

## 0.2.0 (2026-12-29)

- HD textures, made on your computer from your own disc: turn on "HD Textures (from your disc)" on the Mods page of the launcher. Every
  texture the disc describes (levels, bosses, menus, the title and map screens) is enlarged 4 times in two passes, DualPass HD. The loading pictures stay as on the console.
- The console's dithering is drawn one screen dot wide ("fine"): no visible pattern at high resolution.
- Engine: with HD textures, the picture stays in HD after a save state is loaded.
- A new kit unzipped over an older folder asks to rebuild (0.1.0 did not have the check: without it the old game kept starting).
- Engine: HD is no longer lost on texture pages at the right edge of video memory (a fifth of what level 05 draws).

## 0.1.0 (2026-12-29)

- First version: the European disc (SCES-00344) as native code for macOS, Windows and Linux, built on your computer from your own disc.
- No PlayStation BIOS needed: OpenBIOS comes with the kit.
- Tested by scripts on macOS: N. Sanity Beach played to its end, a game saved on the memory card and loaded after a restart. See the README.
