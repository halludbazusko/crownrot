#!/bin/bash
# Rebuild the Cursed Forest kit; five Blender processes in parallel. usage: build_forest.sh <preview_dir|->
BL="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; P="$1"; L="${LOGDIR:-${TMP:-/tmp}}"
E(){ "$BL" -b --factory-startup -P tools/blender/forest_env.py -- "$PWD/assets" "$P" "${@:2}" > "$L/flog_$1.txt" 2>&1; }
E 1 giant_a giant_c lantern_oak & E 2 giant_b chapel arch & E 3 twisted_a twisted_b twisted_c fallen_giant briar_wall & E 4 bank_a bank_b briar_a briar_b root_spike rose pod stump log roots_big &
E 5 lantern_post menhir_a menhir_b altar shroom_a shroom_b shroom_c fern_a fern_b tuft_a tuft_b flowers rock_a rock_b & wait
grep -hE "^MODEL|Error|line [0-9]+" "$L"/flog_*.txt
