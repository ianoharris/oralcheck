#!/bin/bash
# Brushing redo (Ian, 24 Dec: "its not actually brushing"): a real brush head on the teeth, moved by Kling. ozempic_brush.sh still|clip
cd "$(dirname "$0")/.." || exit 1; export PHOTOREAL_CAP=11.34; O=photoreal/out
case "$1" in
still) python3.11 photoreal/gen.py still oz_scrub gpt "Same three molars, same gum, same camera, same light. A plain white toothbrush head with soft white and pale teal nylon bristles comes in from the right edge of the frame, the handle running out of frame on the right. The brush head lies horizontally against the cheek side of the middle molar, bristle tips pressed on the enamel and slightly splayed, a little white toothpaste foam where they touch. The brush is the right size for the teeth, about two molars long. No hand, no fingers. Photoreal macro photograph, 9:16, pure black background, sharp focus, no text, no logo." $O/oz_dry.png ;;
clip) python3.11 photoreal/gen.py clip oz_scrub_k kling 3 "Locked camera. The toothbrush scrubs the teeth vigorously: the brush head moves back and forth, left and right, in short fast strokes along the molars, many strokes, bristles bending and flicking with each change of direction, foam smearing. The teeth and gum stay completely still. No hand appears." $O/oz_scrub.png ;;
esac
