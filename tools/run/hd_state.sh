#!/bin/bash
# hd_state.sh disc | off | <pack folder> [dump] (BUILD=build-measure for that build): what the build's Mods page says before the next start: "HD Textures (from your disc)",
# nothing, or "HD Texture Packs" with that folder. For the coverage
# counts and for collecting the names the game asks for ("dump"). The folder is kept in the state: nothing is chosen by hand.
source "$(dirname "$0")/env.sh"; B="${BUILD:-build-release}"; mkdir -p $B/mods; S=$B/mods/state.toml
if [ "$1" = off ]; then rm -f "$S"; exit 0; fi
if [ "$1" = disc ]; then printf 'format_version = 2\n\n[[package]]\nid = "crash1.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "crash1.hd-textures"\nid = "hd-textures"\nenabled = true\n' > "$S"; exit 0; fi
P="$(mkdir -p "$1" && cd "$1" && pwd)"; D=false; [ "${2:-}" = dump ] && D=true
printf 'format_version = 2\n\n[[package]]\nid = "psx.enhancement.hd-textures"\nversion = "1.0.0"\n\n[[feature]]\npackage_id = "psx.enhancement.hd-textures"\nid = "hd-textures"\nenabled = true\n[feature.values]\nreplacements = "true"\ndump = "%s"\n[feature.resources]\npack = "%s"\n' "$D" "$P" > "$S"
