#!/bin/bash
# Paid pictures for the blood pressure reel, a $1 Thursday: bp_make.sh dry|wet|clip
cd "$(dirname "$0")/.." || exit 1; export PHOTOREAL_REEL=1.00; O=photoreal/out; G="python3.11 photoreal/gen.py"
L="Photoreal macro photograph, 9:16, pure black background, soft studio light, sharp focus, no people, no hands, no writing. Leave the top third empty and black."
case "$1" in
dry) $G still bp_dry gpt "Turn this 3D blueprint into a real photograph. Keep the camera, the tablet's position and size, and the pattern of cracks. One plain white round medicine tablet with a slightly chalky, faintly speckled matte surface and no score line, letters or logo, lying tilted on a bone-dry cracked clay lake bed. The clay plates are pale, dusty and curled at the edges with deep dark cracks between them, fading into darkness behind. Warm key light from the left, faint teal rim light from behind. $L" $O/bp_hook_clay.png ;;
wet) $G still bp_wet gpt "The same photograph before the drought: same camera, same light, and the same white tablet in exactly the same place, tilt and size. Now the ground is fully covered by a shallow sheet of clear, still, glossy water with soft teal reflections and tiny ripples around the tablet, and the clay under the water is smooth, dark, wet and uncracked. $L" $O/bp_dry.png ;;
clip) $G clip bp_dry_k kling 3 "Locked camera. The water around the tablet drains and shrinks away toward the back, the wet ground turns pale, and cracks race outward from the tablet as the clay dries and curls. The white tablet stays perfectly still." $O/bp_wet.png $O/bp_dry.png ;;
esac
