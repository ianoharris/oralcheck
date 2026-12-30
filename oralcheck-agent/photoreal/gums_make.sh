#!/bin/bash
# Paid pictures for the gum germ reel, a step at a time: gums_make.sh hook|rest|clips
cd "$(dirname "$0")/.." || exit 1; export PHOTOREAL_REEL=3.25; O=photoreal/out; G="python3.11 photoreal/gen.py"
L="Photoreal macro photograph, 9:16, pure black background, soft studio light, sharp focus, no people, no hands, no face, no writing. Leave the top third empty and black."
case "$1" in
hook) $G still gums_hook gpt "Turn this 3D blueprint into a real photograph. Keep the camera and the brain's exact shape, folds, size and position. The brain is a solid sculpture of crystal-clear polished glass, lit from behind and the side so every fold catches a crisp white and faint teal edge light. Deep inside the clear glass float a few dozen tiny rod-shaped specks glowing coral orange, clustered toward the middle, soft light spreading from each into the glass around it. It floats on pure black. $L" $O/gums_brain_clay.png ;;
rest)
  $G still gums_line gpt "Extreme macro of the place where a tooth meets the gum, using this photograph for the look of the enamel and gum. The pale tooth surface rises on the left, the wet pink gum edge folds away from it on the right, leaving a dark narrow gap between them. Packed inside the gap and climbing the root is a dense colony of short, stubby rod-shaped bacteria, thousands of them, matte dark plum and coral with softly lit rims, as in a colored electron micrograph. Shallow depth of field. No blood. $L" $O/oz_wet.png &
  $G still gums_vessel gpt "Inside a small blood vessel, looking straight along it, same light and mood as this picture: smooth deep red glistening walls curve away into the dark, many soft disc-shaped red blood cells drift through, some large and out of focus near the camera. Among them a handful of tiny short rod-shaped bacteria glow coral orange, much smaller than the red cells. Far ahead the vessel opens toward a faint teal glow. Fills the frame, darker toward the top. Photoreal, 9:16, no writing, no people." $O/gums_hook.png & wait ;;
clips)
  $G clip gums_hook_k kling 3 "Very slow orbit around the clear glass brain. The tiny coral specks inside pulse and more of them light up, spreading slowly through the glass. The glass brain keeps its exact shape." $O/gums_hook.png &
  $G clip gums_line_k kling 3 "Slow push in toward the dark gap between tooth and gum. The rod-shaped bacteria crawl, jostle and multiply, and a faint coral haze drifts off them. The tooth and gum stay still." $O/gums_line.png &
  $G clip gums_vessel_k kling 3 "Smooth glide forward along the inside of the vessel. Red blood cells tumble and stream past the camera, and the glowing coral rods are carried along with them toward the teal light ahead." $O/gums_vessel.png & wait ;;
esac
