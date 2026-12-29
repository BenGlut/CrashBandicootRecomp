Crash Bandicoot Recompiled 0.1.0: the first public version. For the European disc (SCES-00344).

**Install:** unpack your system's kit, start `Crash_Bandicoot`, choose your own `.cue`, then "Generate & rebuild". No game data included;
no PlayStation BIOS needed (OpenBIOS is bundled).

**What it has:** the game as native code, drawn at a higher resolution than the console's.

**Tested on macOS (Apple Silicon) by scripts, not by a person:** set-up from the kit, title menu, New Game, map; N. Sanity Beach from a new
game to its end screen; a game saved on the memory card, loaded again after a restart (the bonus round that offers the save was opened by one
memory write); 20 minutes on ten level files (nine of them asked from the map by a memory write), no sound gap, never under 49.7 screen
refreshes a second (a European console has 50; the game draws 25 pictures a second), no untranslated code. All 43 level files load from the map and show.

**Not tested:** the password screen; the other levels were not played through; the Windows and Linux kits were not played.

**Good to know:** the set-up needs Python 3.11 or newer on macOS and Linux. Save states may
not load in a later version.

Changes: CHANGELOG.md.
