#!/bin/bash
# One EEVEE process at a time, finished frames are kept: delete the folder to redo a shot. blender/bp/render.sh jaw coffin rows loose
cd "$(dirname "$0")/../.." || exit 1
for s in "$@"; do blender -b --factory-startup -P blender/bp/shots.py -- "$s" "photoreal/out/bp_$s" > "photoreal/out/bp_$s.log" 2>&1; ls "photoreal/out/bp_$s" | wc -l; done
