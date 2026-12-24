#!/bin/bash
# Paid pictures for the Ozempic reel. Run a step at a time and look before the next: ozempic_make.sh teeth|rest|clips
# Hard cap: $4 for this reel, on top of the $7.34 already in spend.log.
cd "$(dirname "$0")/.." || exit 1; export PHOTOREAL_CAP=11.34; O=photoreal/out; G="python3.11 photoreal/gen.py"
L="Photoreal medical macro photograph, 9:16, pure black background, soft studio light, sharp focus, no text, no logo, no hands, no face."
case "$1" in
teeth) $G still oz_wet gpt "Turn this clay model into real human lower molars in healthy pink gum. Keep the exact shapes, positions and camera. Natural ivory enamel, coated in a glossy wet film of clear saliva with bright highlights. Gum fades into black at the bottom. $L" $O/teeth_clay.png ;;
rest)
  $G still oz_dry gpt "Same teeth, same camera, same light. The saliva is gone: enamel is dull, matte and chalky dry, gum looks dry and slightly sticky, with only a few thin broken strands of thick saliva. $L" $O/oz_wet.png &
  $G still oz_drop gpt "Extreme macro of the tip of a very thin medical needle pointing down from the top, a single clear round drop hanging from it, these teeth seen small and upside down inside the drop by refraction, teeth softly out of focus below. $L" $O/oz_wet.png &
  $G still oz_pens gpt "Four identical plain unbranded white and grey injection pens with caps on, standing upright in a row on black glass, soft reflections, evenly spaced, whole pens in frame in the lower two thirds. No label, no writing. $L" $O/oz_wet.png &
  $G still oz_smooth gpt "Extreme close view of this tooth's enamel surface seen at a low angle like a landscape, smooth, pearly, glassy and intact, black above the horizon. $L" $O/oz_wet.png & wait
  $G still oz_etched gpt "Same enamel landscape, same camera and light, after acid: the surface is dull, frosted and covered in tiny shallow pits and honeycomb-like roughness. $L" $O/oz_smooth.png
  $G still oz_brush gpt "Same frosted pitted enamel landscape, same camera, with a few large translucent toothbrush bristles pressing and dragging across it from above. $L" $O/oz_etched.png & 
  $G still oz_rinse gpt "Same enamel landscape, same camera, a sheet of clean clear water washing over it from left to right with droplets and bright highlights. $L" $O/oz_etched.png & wait ;;
clips)
  $G clip oz_dry_k kling 3 "Locked camera. The wet saliva film on the teeth thins, breaks apart and dries until the enamel is dull and matte. Nothing else moves." $O/oz_wet.png $O/oz_dry.png &
  $G clip oz_acid_k kling 3 "Locked camera. The smooth enamel surface slowly roughens and dissolves into frosted tiny pits as a thin acidic liquid film passes over it." $O/oz_smooth.png $O/oz_etched.png & wait ;;
esac
