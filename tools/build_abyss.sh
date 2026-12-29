#!/bin/bash
# Rebuild the Ancient Abyss kit; five Blender processes in parallel. usage: build_abyss.sh <preview_dir|->
BL="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; P="$1"; L="${LOGDIR:-${TMP:-/tmp}}"
E(){ "$BL" -b --factory-startup -P tools/blender/abyss_env.py -- "$PWD/assets" "$P" "${@:2}" > "$L/alog_$1.txt" 2>&1; }
E 1 face pylon vigil column_a column_b lily_a lily_b & E 2 hand column_c fallen mono_a mono_b chips shard ring_0 & E 3 last_bell choir_a choir_b rock_a rock_b ring_1 ring_2 & E 4 isle_a isle_b stair arch crystal_a crystal_b &
E 5 orrery halo altar wedge_a wedge_b palm claw & wait
grep -hE "^MODEL|Error|line [0-9]+" "$L"/alog_*.txt
