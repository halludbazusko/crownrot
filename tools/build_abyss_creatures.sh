#!/bin/bash
# Rebuild the abyss creatures and the God Beneath, four Blender processes in parallel. usage: build_abyss_creatures.sh <preview_dir|->
BL="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; P="$1"; L="${LOGDIR:-${TMP:-/tmp}}"
C(){ "$BL" -b --factory-startup -P tools/blender/abyss_creatures.py -- "$PWD/assets" "$P" "${@:2}" > "$L/clog_$1.txt" 2>&1; }
C 1 nulling saint cantor & C 2 starwheel ocule & C 3 folded warden & C 4 god & C 5 face & wait
grep -hE "^MODEL|Error|abyss_(creatures|env).py\", line" "$L"/clog_*.txt
