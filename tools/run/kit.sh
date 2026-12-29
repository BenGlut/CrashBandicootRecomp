#!/bin/bash
# kit.sh first <kit.zip> <new folder>   the macOS kit as a new player gets it, by clicks in its windows: unzip, open, "Generate & rebuild",
#                                       "Confirm BIOS and Disc", PLAY, and the game runs. No file of the kit is copied by hand.
# kit.sh update <old kit.zip> <new kit.zip> <new folder>
#                                       rule C83: the old version installed, a game saved on the memory card and in a save state; the new zip
#                                       over it; "Generate & rebuild" builds again; the save loads from the card and from the state.
# kit.sh look <set up kit folder>       pictures of the launcher's Mods page: they give the place of the "HD Textures" switch.
# kit.sh hd <set up kit folder>         CLICK=x,y: the switch turned on there, the pack made, PLAY in the same launcher (C49), HD counted.
# kit.sh soak <built kit folder> <min>  open it, PLAY, New Game, and play at normal speed on the real sound device, the volume at 0 (soak.py).
# The disc is given with --disc at the first opening: the system's file window cannot be scripted. Windows hidden (SHOW=1: shown). The setup's
# clicks and the way they are sent are those of the Spyro project's kit.sh. Pictures and logs in logs/kit. The debug port is the project's, 4481.
source "$(dirname "$0")/env.sh"; MODE="$1"; L="$W/logs/kit"; CUE="$W/$(ls ISO/*.cue | head -1)"; mkdir -p "$L" logs/shots
export PSX_PORT=4481
busy() { lsof -nP -iTCP:4481 -sTCP:LISTEN >/dev/null 2>&1; }
free_port() { local n=0; while busy && [ $n -lt 150 ]; do sleep 2; n=$((n + 1)); done; busy && { echo "FAILED: port 4481 stays taken"; exit 1; }; return 0; }
R=""; stop() { [ -n "$R" ] && { kill $R 2>/dev/null; pkill -P $R 2>/dev/null; wait $R 2>/dev/null; }; R=""
  for p in $(lsof -nP -t -iTCP:4481 -sTCP:LISTEN 2>/dev/null); do kill $p 2>/dev/null; done; return 0; }; trap stop EXIT
HIDE="LNG_TEST_HIDDEN=1 PSX_HIDDEN_WINDOW=1"; [ -n "${SHOW:-}" ] && HIDE=""
open_kit() {                       # open_kit <name> <seconds to wait for the game> <launcher script> [arguments]: what a double click does
  local name="$1" limit="$2" script="$3" t; shift 3; free_port; t=$(date +%s)
  ( cd "$K" && exec env -i HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="$TMPDIR" PSX_VSYNC=0 $HIDE ${KIT_ENV:-} PSX_DEBUG_SERVER=1 PSX_X_INPUT_INJECT_FULL=1 \
      ${SILENT:+SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy} LNG_SCRIPT="$script" \
      zsh -lc '[ -n "$1" ] && PATH="$1:$PATH"; shift; exec ./Crash_Bandicoot "$@"' kit "${KIT_PATH:-/opt/homebrew/bin:$HOME/.local/bin}" "$@" ) > "$L/$name.log" 2>&1 & R=$!
  while [ $(( $(date +%s) - t )) -lt "$limit" ]; do
    sleep 2
    busy && { echo "$name: the game runs $(( $(date +%s) - t )) s after opening"; return 0; }
    kill -0 $R 2>/dev/null || break
  done
  echo "FAILED: $name: the game did not start"; grep -v audiodiag "$L/$name.log" | tail -25 | cut -c1-200; exit 1
}
# The first start with a mod switched on prepares it in a window that takes the clicks: PLAY is clicked again and again until the game runs.
play() { local s="wait:120;shot:$L/$1-1.png;click:969,820;wait:600;shot:$L/$1-2.png" i; for i in $(seq 26); do s="$s;wait:600;click:969,820"; done; echo "$s;wait:100000000"; }
setup_script() { echo "wait:120;shot:$L/$1-1.png;click:374,783;wait:600;shot:$L/$1-2.png;click:483,759;wait:600;shot:$L/$1-3.png;click:969,820;wait:600;shot:$L/$1-4.png;wait:100000000"; }
own_port() {                        # the setup starts the game again without our arguments, on the engine's own port: the copy's game.toml names ours
  "$PY" - "$K/game.toml" <<'PY'
import re, sys
p = sys.argv[1]; s = open(p).read()
if not re.search(r'(?m)^debug_port\s*=', s):
    s, n = re.subn(r'(?m)^\[runtime\][ \t]*$', '[runtime]\ndebug_port = 4481', s, count=1)
    if not n: sys.exit('no [runtime] in ' + p)
    open(p, 'w').write(s)
PY
}
route() { local name="$1" rc; shift
  "$PY" "$@" > "$L/route-$name.log" 2>&1; rc=$?
  grep -E "^(FAILED|SOAK)" "$L/route-$name.log" | cut -c1-220 | tail -${TAIL:-14}; [ $rc = 0 ] || exit $rc
}
py() { "$PY" -c "import sys; sys.path.insert(0, 'tools/run'); from level import Game; from dbg import call, picture; $1"; }
case "$MODE" in
update)
  Z1="$2"; Z2="$3"; K="$4"; [ -e "$K" ] && { echo "$K exists"; exit 2; }; mkdir -p "$K" && unzip -q "$Z1" -d "$K" && own_port || exit 1; K="$(cd "$K" && pwd)"
  echo "old version $(cat "$K/VERSION")"
  SILENT=1 KIT_ENV="PSX_X_DEBUG_PAUSE=1" open_kit old 1800 "$(setup_script old)" --disc "$CUE"
  CARD="$K/saves/card1.mcd" route old-save tools/run/save_proof.py save
  py "g = Game(); g.save(1); print('state saved on level', hex(g.level()))" || exit 1; stop; sleep 3
  sum1="$(shasum "$K/saves/card1.mcd")"
  unzip -q -o "$Z2" -d "$K" && own_port || exit 1; NEW="$(tr -d '[:space:]' < "$K/VERSION")"
  [ "$(shasum "$K/saves/card1.mcd")" = "$sum1" ] || { echo "FAILED: the unzip changed the memory card"; exit 1; }
  # the setup window of an update has a line more: the button is some 20 points lower, the second click catches it there
  SILENT=1 KIT_ENV="PSX_X_DEBUG_PAUSE=1" open_kit upd 3600 "wait:120;shot:$L/upd-1.png;click:374,783;wait:60;click:374,803;wait:600;shot:$L/upd-2.png;click:483,759;wait:600;shot:$L/upd-3.png;click:969,820;wait:100000000" --disc "$CUE"
  grep -h -m1 "codegen_setup:" "$L/upd.log"
  [ "$(tr -d '[:space:]' < "$K/build-release/psx_game_version.txt")" = "$NEW" ] || { echo "FAILED: the build is not $NEW"; exit 1; }
  route upd-load tools/run/save_proof.py load
  py "g = Game(); g.load(1); print('state of the old version loaded, level', hex(g.level()), 'frame', call('frame')['frame']); g.step(100); picture('$W/$L/upd-state.png')" || echo "NOTE: the old save state did not load"
  stop; sleep 3
  # a new install of the same zip, and the same program in both (rule C53)
  bash tools/run/kit.sh first "$Z2" "$K-new" || exit 1
  one() { nm -j "$1/build-release/Crash_Bandicoot" | LC_ALL=C sort | shasum | cut -c1-16; size -m "$1/build-release/Crash_Bandicoot" | grep -m1 'Section __text'; }
  a="$(one "$K" | tr '\n' ' ')"; b="$(one "$K-new" | tr '\n' ' ')"; echo "updated: $a"; echo "new:     $b"
  [ "$a" = "$b" ] || { echo "FAILED: the updated program is not the one of a new install"; exit 1; }
  echo "KIT UPDATE OK: $NEW built over the old folder, the same program as a new install" ;;
look)
  K="$(cd "$2" && pwd)" && own_port || exit 1
  ( cd "$K" && exec env -i HOME="$HOME" USER="$USER" TERM=xterm TMPDIR="$TMPDIR" $HIDE SDL_AUDIO_DRIVER=dummy SDL_AUDIODRIVER=dummy LNG_SCRIPT="wait:120;view:mods;wait:60;shot:$L/look1.png;mod-select:1;wait:60;shot:$L/look2.png;quit" ./Crash_Bandicoot --disc "$CUE" ) > "$L/look.log" 2>&1
  ls "$L"/look* ;;
hd)
  K="$(cd "$2" && pwd)" && own_port || exit 1; : "${CLICK:?the place of the switch, from 'look'}"; P="$K/build-release/mods/texture-packs/SCES-00344-dualpass"
  SILENT=1 KIT_ENV="PSX_X_DEBUG_PAUSE=1 PSX_INTERNAL_RESOLUTION=4x" open_kit hd 2400 "wait:120;view:mods;wait:60;mod-select:${MOD:-1};wait:60;click:$CLICK;wait:900;shot:$L/hd-1.png;wait-ready;wait:60;shot:$L/hd-2.png;play;wait:100000000" --disc "$CUE"
  head -3 "$P/made.txt"; echo "pictures: $(ls "$P/replacements" | wc -l | tr -d ' '), pack $(du -sk "$P" | cut -f1) KB, files under mods/: $(find "$K/build-release/mods" | wc -l | tr -d ' ')"
  grep -i "changed after loading" "$L/hd.log" | head -2
  py "g = Game(); g.new_game(); a = call('hd_textures'); g.step(100); b = call('hd_textures'); print('HD drawn', b['applied_draws'] - a['applied_draws'], 'of', b['draw_queries'] - a['draw_queries']); picture('$W/$L/hd-map.png')" || exit 1
  stop; echo "KIT HD OK" ;;
first)
  Z="$2"; K="$3"; [ -e "$K" ] && { echo "$K exists"; exit 2; }
  mkdir -p "$K" && unzip -q "$Z" -d "$K" && own_port || exit 1
  SILENT=1 open_kit open 1800 "$(setup_script open)" --disc "$CUE"
  sleep 20; busy || { echo "FAILED: the game did not stay"; exit 1; }
  "$PY" -c 'import sys; sys.path.insert(0, "tools/run"); from dbg import call, picture; picture(sys.argv[1]); print("frame", call("frame")["frame"], "unknown", call("dispatch_stats").get("miss_total"))' "$W/$L/open-game.png"
  stop; echo "KIT FIRST OK" ;;
soak)
  K="$2"; MIN="$3"
  for f in "$K/build-release/settings.toml" "$K/settings.toml"; do [ -f "$f" ] || [ "$f" = "$K/build-release/settings.toml" ] || continue; "$PY" - "$f" <<'PY'
import os, re, sys
p = sys.argv[1]; s = open(p).read() if os.path.exists(p) else ''
if re.search(r'(?m)^volume\s*=', s): s = re.sub(r'(?m)^volume\s*=.*$', 'volume = 0', s)
elif '[audio]' in s: s = s.replace('[audio]', '[audio]\nvolume = 0')
else: s += '\n[audio]\nvolume = 0\n'
open(p, 'w').write(s)
PY
  done
  open_kit soak 300 "$(play soak)"
  TAIL=80 route soak tools/run/soak.py "$MIN"; stop
  echo "underrun lines in the game log: $(grep -ci 'underrun BEGIN' "$L/soak.log")"; echo "KIT SOAK OK" ;;
*) sed -n 2,7p "$0"; exit 2 ;;
esac
