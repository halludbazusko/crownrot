#!/bin/bash
# Rebuild the playable heroes, one Blender process each. usage: build_heroes.sh <preview_dir|-> [names...]
BL="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; P="$1"; L="${LOGDIR:-${TMP:-/tmp}}"; shift
for n in ${@:-oathless lamplighter magpie}; do "$BL" -b --factory-startup -P tools/blender/heroes.py -- "$PWD/assets" "$P" $n > "$L/hero_$n.txt" 2>&1 & done; wait
cat "$L"/hero_*.txt | grep -E "^MODEL|Error|(heroes|characters|charlib).py\", line"
