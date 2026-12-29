#!/bin/bash
# Rebuild the wasteland creatures and the Ashen Colossus, four Blender processes in parallel. usage: build_waste_creatures.sh <preview_dir|->
BL="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; P="$1"; L="${LOGDIR:-${TMP:-/tmp}}"
C(){ "$BL" -b --factory-startup -P tools/blender/waste_creatures.py -- "$PWD/assets" "$P" "${@:2}" > "$L/xlog_$1.txt" 2>&1; }
C 1 cinderling stakebound & C 2 ashkite lamprey stoker & C 3 ladler crucible & C 4 colossus & wait
grep -hE "^MODEL|Error|waste_creatures.py\", line" "$L"/xlog_*.txt
