#!/bin/bash
# Rebuild the Ashen Wasteland kit; five Blender processes in parallel. usage: build_waste.sh <preview_dir|->
BL="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; P="$1"; L="${LOGDIR:-${TMP:-/tmp}}"
E(){ "$BL" -b --factory-startup -P tools/blender/waste_env.py -- "$PWD/assets" "$P" "${@:2}" > "$L/wlog_$1.txt" 2>&1; }
E 1 cone crag_a great_bell stake_a stake_b stake_c & E 2 crag_b chimney spire_a obsidian_a obsidian_b urns gallows & E 3 kiln spire_c spire_b stump_col rock_a rock_b lamp &
E 4 ladle ribs bell_cold bomb jag & E 5 runner shorewall slag_a slag_b cart stubble_a stubble_b clinker & wait
grep -hE "^MODEL|Error|line [0-9]+" "$L"/wlog_*.txt
