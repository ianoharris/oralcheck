#!/bin/bash
# Second half of the paid pictures for the Ozempic reel: ozempic_make2.sh one|two
cd "$(dirname "$0")/.." || exit 1; export PHOTOREAL_CAP=11.34; O=photoreal/out; G="python3.11 photoreal/gen.py"
L="Photoreal medical macro photograph, 9:16, pure black background, soft studio light, sharp focus, no text, no logo, no hands, no face."
case "$1" in
one)
  $G clip oz_dry_k kling 3 "Locked camera. The wet saliva film on the teeth thins, breaks apart and dries until the enamel is dull and matte. Nothing else moves." $O/oz_wet.png $O/oz_dry.png > $2/d.log 2>&1 &
  $G still oz_etched gpt "Same enamel landscape, same camera and light, after acid: the surface is dull, frosted and covered in tiny shallow pits and honeycomb-like roughness. $L" $O/oz_smooth.png > $2/e.log 2>&1 &
  $G still oz_pens2 gpt "Replace the four markers with four identical unbranded medical auto-injector pens for weekly injections: thick matte white body, a clear window in the middle showing a glass cartridge of clear liquid, a grey dose dial knob on the top end, a grey cap at the bottom, no pocket clip. Same positions, spacing, black glass floor and reflections. No label, no writing. $L" $O/oz_pens.png > $2/p.log 2>&1 & wait ;;
two)
  $G clip oz_acid_k kling 3 "Locked camera. The smooth enamel surface slowly roughens and dissolves into frosted tiny pits as a thin acidic liquid film passes over it." $O/oz_smooth.png $O/oz_etched.png > $2/a.log 2>&1 &
  $G still oz_brush gpt "Same frosted pitted enamel landscape, same camera, with a few large translucent toothbrush bristles pressing and dragging across it from above. $L" $O/oz_etched.png > $2/b.log 2>&1 &
  $G still oz_rinse gpt "Same enamel landscape, same camera, a sheet of clean clear water washing over it from left to right with droplets and bright highlights. $L" $O/oz_etched.png > $2/r.log 2>&1 & wait ;;
esac
