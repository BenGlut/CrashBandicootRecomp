#!/bin/bash
# take.sh <take folder>: the matched HD / original take, one heavy job: the recording program, the pack made from the disc, the HD side
# (dithering off, with the sound), then the original side (dithering on) from the same save state and inputs (take.py).
set -eo pipefail
source "$(dirname "$0")/env.sh"; OUT="$1"; mkdir -p "$OUT"
CUE="$(ls ISO/*.cue | head -1)"
bash tools/run/build.sh measure
P=work/pack-film
[ -d $P/replacements ] || "$PY" tools/assets/crash1_hdpack.py "$CUE" --out $P --ai
rm -rf saves-test-film; export BUILD=build-measure SAVES=-film IR=4x PSX_X_DEBUG_PAUSE=1
bash tools/run/hd_state.sh $P
PSX_DITHERING=0 bash tools/run/run.sh build-measure tools/run/take.py hd "$OUT"; grep -m1 "texture pack '" logs/game.log
bash tools/run/hd_state.sh off
PSX_DITHERING=1 bash tools/run/run.sh build-measure tools/run/take.py original "$OUT"
echo "TAKE BOTH OK: $(ls "$OUT"/hd | wc -l) + $(ls "$OUT"/original | wc -l) pictures"
