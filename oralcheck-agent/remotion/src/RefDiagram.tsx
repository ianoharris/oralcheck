import { AbsoluteFill } from "remotion";

/**
 * Layout reference for the AI renders: a midsagittal section through the lower front teeth, lip on the left.
 * Drawn from standard anatomy (lower central incisor, labial vestibule, alveolar bone of the mandibular symphysis,
 * tongue tip behind). No face: the section is cropped to the tissue. `pouch` places a pouch in the vestibule.
 */
export const RefDiagram: React.FC<{ pouch?: boolean }> = ({ pouch = true }) => (
  <AbsoluteFill style={{ background: "#f4f1ea" }}>
    <svg viewBox="0 0 1080 1920" style={{ width: 1080, height: 1920 }}>
      {/* mandible: symphysis in section, cancellous bone with a cortical rim */}
      <path d="M470 1010 C430 1150 400 1330 430 1480 C460 1610 560 1700 700 1700 C840 1700 900 1600 900 1460 C900 1290 860 1110 800 990 Z" fill="#efe3c6" stroke="#d8c59a" strokeWidth={14} />
      {/* tongue tip resting behind the teeth, floor of the mouth below it */}
      <path d="M1080 760 C960 770 860 830 810 900 C790 940 800 990 830 1020 C900 1080 1000 1090 1080 1080 Z" fill="#d9817a" />
      <path d="M840 1040 C900 1120 1000 1160 1080 1160 L1080 1240 C980 1230 880 1180 830 1100 Z" fill="#e59a98" />
      {/* lining over the bone: front side runs down to the fold, back side down to the floor of the mouth */}
      <path d="M520 900 C495 960 478 1040 470 1120 C462 1200 452 1270 440 1330 L410 1330 C420 1240 432 1150 440 1060 C448 990 470 930 500 880 Z" fill="#e59a98" />
      <path d="M738 890 C780 920 810 960 830 1010 C838 1050 838 1090 830 1100 C812 1060 790 1000 760 960 Z" fill="#e59a98" />
      {/* incisor root in the bone, with pulp canal */}
      <path d="M520 900 L600 1380 C608 1418 646 1418 652 1380 L740 900 Z" fill="#f3ead4" stroke="#8a7a5c" strokeWidth={5} />
      <path d="M628 930 L626 1350" stroke="#c2615a" strokeWidth={9} strokeLinecap="round" />
      {/* incisor crown: a wedge, thin biting edge on top, about as thick at the gumline as it is two thirds tall */}
      <path d="M606 560 C578 640 540 780 520 900 L740 900 C724 800 690 660 650 566 C640 548 614 546 606 560 Z" fill="#fbf9f5" stroke="#8a7a5c" strokeWidth={5} />
      {/* gum collar around the neck of the tooth */}
      <path d="M500 880 C512 840 528 812 548 800 C548 840 538 880 528 910 Z" fill="#e59a98" />
      <path d="M738 890 C726 850 714 820 700 806 C706 850 718 880 730 910 Z" fill="#e59a98" />
      {/* lower lip in section: skin outside, muscle, red lip, lining inside, folding into the vestibule */}
      <path d="M120 600 C260 560 400 580 470 650 C510 700 500 800 470 900 C440 1000 420 1180 440 1330 C330 1360 220 1400 120 1460 Z" fill="#c9786f" />
      <path d="M120 600 C260 560 400 580 470 650 C510 700 500 800 470 900 C440 1000 420 1180 440 1330" fill="none" stroke="#e7a3a0" strokeWidth={26} />
      <path d="M0 640 C60 620 100 605 120 600 L120 1460 C80 1490 40 1520 0 1540 Z" fill="#e8c4a8" />
      <path d="M120 600 C180 585 240 578 300 580" fill="none" stroke="#c4544e" strokeWidth={34} strokeLinecap="round" />
      {pouch && <rect x={446} y={1010} width={86} height={230} rx={36} fill="#ffffff" stroke="#9fa7a6" strokeWidth={4} transform="rotate(-8 489 1125)" />}
    </svg>
  </AbsoluteFill>
);
