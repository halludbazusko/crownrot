#!/bin/bash
# Rebuild the forest creatures and the Mother of Thorns, four Blender processes in parallel. usage: build_forest_creatures.sh <preview_dir|->
BL="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; P="$1"; L="${LOGDIR:-${TMP:-/tmp}}"
C(){ "$BL" -b --factory-startup -P tools/blender/forest_creatures.py -- "$PWD/assets" "$P" "${@:2}" > "$L/clog_$1.txt" 2>&1; }
C 1 briarling moth & C 2 woodsman hexen & C 3 sporecap stag oldgrowth & C 4 mother & wait
grep -hE "^MODEL|Error|forest_creatures.py\", line" "$L"/clog_*.txt
