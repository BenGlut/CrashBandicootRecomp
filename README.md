<h1 align="center">Crash Bandicoot Recompiled</h1>

<p align="center">
  <b>The 1996 PlayStation platform game, running as a native program on your computer.</b><br>
  High resolution, HD textures made from your disc, no BIOS to find. Built from <i>your own</i> disc.
</p>

<p align="center">
  <img src="docs/logo.svg" width="460" alt="Crash Bandicoot, recompiled">
</p>

<p align="center">
  <img src="docs/readme/hero.webp" alt="Crash runs along a sandy path between crates on N. Sanity Beach" width="640">
</p>

<p align="center"><sub>Recorded from this port at four times the console's resolution. A script held the controller.</sub></p>

<div align="center">

**Languages in the game:** 🇬🇧 English

**The disc you need:** European (SCES-00344). The reference is printed on the disc and on its box.

</div>

> [!IMPORTANT]
> **You need your own copy of the game.** This project contains no game code or data from the disc. The game is built on your computer
> from your disc image.

## Contents

- [What it looks like](#what-it-looks-like)
- [What works](#what-works)
- [HD textures](#hd-textures)
- [Play in four steps](#play-in-four-steps)
- [Controls](#controls)
- [Troubleshooting](#troubleshooting)
- For developers: [build from source](#build-from-source), [repository layout](#repository-layout)
- [Credits](#credits), [license](#license) and [legal](#legal)

## What it looks like

Captured from this port, at four times the console's resolution. Scripts played these scenes; the last three levels were opened from the map by a memory write.

| | |
|:---:|:---:|
| <img src="docs/screenshots/title.jpg" alt="The title menu with Start, Load Game, Password and Options" width="380"><br>Title menu | <img src="docs/screenshots/map.jpg" alt="The island map with N. Sanity Beach" width="380"><br>The map |
| <img src="docs/screenshots/beach.jpg" alt="Crash on the sand among crates" width="380"><br>N. Sanity Beach | <img src="docs/screenshots/path.jpg" alt="Crash runs along a log over a river" width="380"><br>A river level |
| <img src="docs/screenshots/boss.jpg" alt="Crash faces the first boss, Papu Papu, in a round hut" width="380"><br>A boss | <img src="docs/screenshots/hog.jpg" alt="Crash rides a boar past spiked barriers" width="380"><br>A ride on the boar |

## What works

| Area | State |
|---|---|
| Title menu, New Game, island map | Seen, run by scripts on macOS |
| N. Sanity Beach | On the game the macOS kit builds, a script played it from a new game to its end screen with the controller only (62 moves): no unknown code |
| Every level file of the disc, bosses included | All 43 load from the map and show; no code was left untranslated. They were not played through |
| Sound and speed | 20 minutes from the macOS kit with HD Textures at 4x on a Mac mini (M4), 10 levels: 0 sound gaps, never under 49.7 screen refreshes a second (a European console has 50; the game draws a new picture every second one, 25 a second), about 800 MB of memory at the end |
| Updating from 0.1.0 | The new kit unzipped over the old folder asks to rebuild; the memory card and a save state made with 0.1.0 load; the program is the same as in a new install |
| Saving and loading | A game saved on the memory card, closed, started again and loaded: 1 level of 32, the map open on level 2. The save is offered at the end of a bonus round; the script opened that round with one memory write (it had not collected the three Tawna tokens), then played it with the controller. The password screen was not tested |

On Windows: the kit's start check passes on a clean machine without a disc. On a Windows 11 PC (Core i5-6500, Intel HD Graphics 530) a
script built the 0.1.0 kit and played the first steps of N. Sanity Beach (speed and sound were not measured there).
On Linux: on Ubuntu 24.04 (x86-64) with the packages below, the kit built the game through its setup window and ran it with a software
picture. Speed, sound, HD textures and a graphics card were not tested there.

This is an **early version**. Scripts played it; no person has played it yet. No higher frame rate: the game runs as on the console,
drawn at a higher resolution. [HD textures](#hd-textures) are a switch, off until you turn it on. Tell us how far you get: [open an issue](https://github.com/BenGlut/CrashBandicootRecomp/issues)
with your system and the place in the game.

## HD textures

**HD Textures (from your disc).** The game's textures, made 4 times larger on your computer from your own disc. No artwork is downloaded
and no picture of the game is in this project.

1. In the launcher, open **Mods** and turn **HD Textures (from your disc)** on.
2. Press **Play**. The first time, the pack is made from your disc (about 250 MB): under 2 minutes on a Mac mini (M6).

Every picture goes through two passes ([DualPass HD](tools/assets/dualpass.py)): a sharp enlargement, then an AI upscaler
(Real-ESRGAN) running on your graphics card. The second pass needs Vulkan or Metal; the textures need OpenGL.

A save state keeps the picture in HD when it is loaded. The loading pictures, one per level, stay as on the console: the game writes them straight to the screen, not as textures.

**How much shows in HD.** Counted by script on a Mac mini (M6) at 4x, with 0.2.0: 99.5 to 100 % of what is drawn with a texture uses the
new one, over the title and the map, N. Sanity Beach played to its end, the Ripper Roo boss and the start of seven other levels
(numbers in [docs/hd-coverage.json](docs/hd-coverage.json)). The other levels were not counted.

## Play in four steps

### 1. Download the game for your system

| macOS | Windows | Linux |
|:---:|:---:|:---:|
| Apple Silicon (M1 or newer) | Windows 10 / 11, 64-bit | x64 |
| `…-macos-arm64.zip` | `…-windows-x64.zip` | `…-linux-x64.zip` |

All three are on the **[latest release page](https://github.com/BenGlut/CrashBandicootRecomp/releases/latest)**. Unzip yours into a
folder of its own, for example `Documents/Crash`.

### 2. Have your disc image ready

You need the disc as a `.cue` file with its `.bin` file beside it. To make an image from your own disc, use
[redumper](https://github.com/superg/redumper) with a CD drive.

### 3. Install the build tools (once)

The game is compiled on your computer, so it needs a C compiler and a few tools.

| System | What to do |
|---|---|
| **macOS** | Open **Terminal** and run the two lines below. The first one opens an Apple installer: click *Install*. The second needs [Homebrew](https://brew.sh). |
| **Windows** | Nothing: the kit fetches its own tools. |
| **Linux** | A compiler, CMake, Ninja, Python 3.11 or newer, and the development files of zlib, OpenGL, X11, Wayland and the sound system. On Ubuntu 24.04: `sudo apt install build-essential cmake ninja-build pkg-config python3 zlib1g-dev libgl1-mesa-dev libopengl0 libx11-dev libxext-dev libxrandr-dev libxcursor-dev libxfixes-dev libxi-dev libxss-dev libxtst-dev libxkbcommon-dev libwayland-dev wayland-protocols libdecor-0-dev libasound2-dev libpulse-dev libudev-dev` |

```bash
xcode-select --install
```

```bash
brew install cmake ninja python
```

On macOS, if you use a Python from python.org instead, open its `Install Certificates.command` (Applications, Python folder) once
**before** the setup.

**Ubuntu 24.04:**

```bash
sudo apt install build-essential cmake ninja-build pkg-config python3 zlib1g-dev \
  libgl1-mesa-dev libopengl0 libx11-dev libxext-dev libxrandr-dev libxcursor-dev \
  libxfixes-dev libxi-dev libxss-dev libxtst-dev libxkbcommon-dev libwayland-dev \
  wayland-protocols libdecor-0-dev libasound2-dev libpulse-dev libudev-dev
```

### 4. Start the game and let it build itself

1. In the folder you unzipped, open **`Crash_Bandicoot`** (`Crash_Bandicoot.exe` on Windows).
2. In the setup window, click **Browse Disc** and choose your `.cue` file. Leave the BIOS as it is.
3. Click **Generate & rebuild** and wait. The first build needs an internet connection: it fetches the sources of two small libraries
   (libwebp and lz4).
4. The launcher opens by itself and asks you to **confirm the BIOS and the disc** once more: click **Confirm BIOS and Disc**, then
   **Play**.

Your saves are the memory card files in the folder you unzipped: in **`saves`**, or in **`build-release/saves`** if you changed
settings in the setup window. Keep a copy of them before you change version.

> [!TIP]
> **macOS says the app "cannot be opened" or "is damaged"?** The download is not signed by Apple. In Terminal, run this once on the
> folder you unzipped (adjust the path), then open the game again:
> ```bash
> xattr -dr com.apple.quarantine ~/Documents/Crash
> ```

## Controls

A gamepad, or the keyboard:

| Pad | Key | In the game |
|:---:|:---:|---|
| D-pad | Arrow keys | Move; choose in the menus |
| Cross | `X` | Jump; confirm |
| Square | `Z` | Spin |
| Start | `Enter` | Pause |

Every key can be changed in the launcher.

## Troubleshooting

<details>
<summary><b>The build does not accept my disc</b></summary>

Only the European disc (SCES-00344) is supported. Choose the `.cue` file, not the `.bin`, and keep both in the same folder with their
names unchanged.
</details>

<details>
<summary><b>"No module named 'tomllib'", or the setup stops at once</b></summary>

The setup needs Python 3.11 or newer. The Python 3.9 that comes with macOS is not enough. Install a newer one (`brew install python`
on macOS), then start the setup again.
</details>

<details>
<summary><b>Still stuck?</b></summary>

[Open an issue](https://github.com/BenGlut/CrashBandicootRecomp/issues) with your system, the step where it stops and the last lines
shown in the terminal.
</details>

## Build from source

```bash
git clone --recursive https://github.com/BenGlut/CrashBandicootRecomp
```

```bash
cd CrashBandicootRecomp
```

```bash
python3 psxrecomp/psxrecomp_cli.py generate --config game.toml --project-root . --disc "path/to/your disc.cue"
```

```bash
python3 psxrecomp/psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --exe-basename Crash_Bandicoot
```

## Repository layout

| Path | Contents |
|---|---|
| `game.toml`, `seeds/` | Configuration of the program and the list of its functions |
| `tools/` | Checks, and the scripts that play the game and measure it |
| `packaging/`, `scripts/` | How the kits are made |
| `docs/` | The pictures of this page |
| `site/` | The facts shown on the players' site |
| `psxrecomp/`, `recomp-ui/` | Framework submodules |
| [`NOTES.md`](NOTES.md), [`CHANGELOG.md`](CHANGELOG.md) | How the game works; what each version brought |

## Credits

- **[psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp)**, the translator and runtime (PolyForm Noncommercial), and its launcher
  **[recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui)** (MIT, Matthew Stanley).
- **[OpenBIOS](https://github.com/grumpycoders/pcsx-redux)** by the PCSX-Redux authors (MIT): the free PlayStation BIOS.
- Other public recompilation projects of this game, seen by name, no code or data taken:
  [omegakatana92](https://github.com/omegakatana92/CrashBandicootRecomp),
  [CoderShah212](https://github.com/CoderShah212/Crash-Bandicoot-Recomp).
- The level files of this studio's games were studied by the authors of [CrashEdit](https://github.com/cbhacks/CrashEdit); no code or
  data of theirs is in this project.
## License

[PolyForm Noncommercial](LICENSE) for this project's own work. The submodules keep their own licenses. Required Notice: Copyright BenGlut
(https://github.com/BenGlut/CrashBandicootRecomp)

## Legal

Unofficial fan project. Crash Bandicoot belongs to its owners; this project is not affiliated with them.
No game data is distributed here: use a disc you own, and keep the built game for yourself.
