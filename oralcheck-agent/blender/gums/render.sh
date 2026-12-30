#!/bin/bash
# One EEVEE process at a time, finished frames are kept: delete the folder to redo a shot. blender/gums/render.sh jaw coffin rows loose
cd "$(dirname "$0")/../.." || exit 1
for s in "$@"; do blender -b --factory-startup -P blender/gums/shots.py -- "$s" "photoreal/out/gums_$s" > "photoreal/out/gums_$s.log" 2>&1; ls "photoreal/out/gums_$s" | wc -l; done
