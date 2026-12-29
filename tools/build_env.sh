#!/bin/bash
# Rebuild the ruin kit; five Blender processes in parallel. usage: build_env.sh <preview_dir|->
BL="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; P="$1"; L="${LOGDIR:-${TMP:-/tmp}}"
E(){ "$BL" -b --factory-startup -P tools/blender/environment.py -- "$PWD/assets" "$P" "${@:2}" > "$L/elog_$1.txt" 2>&1; }
E 1 cathedral & E 2 aqueduct tower throne & E 3 wall_window wall_broken wall_low gate pillar pillar_broken pillar_fallen saint saint_broken &
E 4 grave_a grave_b grave_c tomb sword_grave fence brazier bell banner candles bones rubble_a rubble_b rock_a rock_b & E 5 tree_a tree_b roots grass_a grass_b grass_c cliff_a cliff_b & wait
grep -hE "^MODEL|Error" "$L"/elog_*.txt
