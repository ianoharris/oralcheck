import type React from "react";
import {
  AbsoluteFill, Easing, Img, Sequence, Track, interpolate, staticFile, useCurrentFrame, useVideoConfig,
} from "remotion";
import { loadFont as loadSerif } from "@remotion/google-fonts/DMSerifDisplay";
import { loadFont as loadSans } from "@remotion/google-fonts/SourceSans3";

/**
 * Mouth Notes: nicotine pouches and your gums. Silent, captioned.
 * Source: "What is the impact of nicotine pouches on oral health: a systematic review",
 * BMC Oral Health 2024 (PMC11297755). Most reported side effects: oral lesions and sore mouth;
 * gum recession appears in case reports; long-term effects unknown.
 */

const { fontFamily: SERIF } = loadSerif();
const { fontFamily: SANS } = loadSans("normal", { weights: ["400", "600"] });

const C = { paper: "#f4f1ea", ink: "#14201f", soft: "#3f5453", teal: "#0d7377", tealLight: "#14a8ae", coral: "#e8634a", tooth: "#fbf9f5", root: "#ece3cf" };
const EASE = Easing.bezier(0.16, 1, 0.3, 1);
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Captions: the words appear one at a time, in reading order, starting at `start` frames into the scene. */
const Words: React.FC<{ text: string; start?: number; perWord?: number; size?: number; color?: string; font?: string; weight?: number; accent?: string[] }> = ({
  text, start = 0, perWord = 4, size = 92, color = C.ink, font = SERIF, weight = 400, accent = [],
}) => {
  const frame = useCurrentFrame();
  const words = text.split(" ");
  return (
    <div style={{ fontFamily: font, fontSize: size, fontWeight: weight, color, lineHeight: 1.08, display: "flex", flexWrap: "wrap", columnGap: size * 0.26, rowGap: size * 0.08 }}>
      {words.map((w, i) => {
        const t = start + i * perWord;
        return (
          <span key={i} style={{
            opacity: interpolate(frame, [t, t + 6], [0, 1], clamp),
            translate: interpolate(frame, [t, t + 10], ["0px 18px", "0px 0px"], { ...clamp, easing: EASE }),
            color: accent.includes(w.replace(/[.,?:]/g, "")) ? C.coral : undefined,
          }}>{w}</span>
        );
      })}
    </div>
  );
};

/** Slow push-in on a still, so the picture keeps moving. */
const Still: React.FC<{ src: string; from?: number; to?: number; dim?: number }> = ({ src, from = 1.04, to = 1.16, dim = 0 }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  return (
    <AbsoluteFill>
      <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover", scale: interpolate(frame, [0, durationInFrames], [from, to], clamp) }} />
      {dim > 0 && <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(244,241,234,${dim}) 0%, rgba(244,241,234,0) 55%)` }} />}
    </AbsoluteFill>
  );
};

const FadeIn: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const frame = useCurrentFrame();
  return <AbsoluteFill style={{ opacity: interpolate(frame, [0, 8], [0, 1], clamp) }}>{children}</AbsoluteFill>;
};

/**
 * The realistic section (fal nano-banana render of RefDiagram, checked against anatomy), with deterministic layers on top:
 * - the incisor crown redrawn as a chisel-shaped wedge (the model kept drawing a cone),
 * - sores where the pouch presses on the gum lining (`sores` 0..1),
 * - the gum edge on the lip side sliding down the tooth (`recede` 0..1),
 * - a dashed ring on the contact spot (`ring` 0..1).
 * A camera (`zoom`, focus point in image pixels) moves over all layers together. Image space is 1080 x 1920.
 */
const RealSection: React.FC<{ sores?: number; recede?: number; ring?: number; zoom?: number; fx?: number; fy?: number }> = ({
  sores = 0, recede = 0, ring = 0, zoom = 1, fx = 540, fy = 1000,
}) => {
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <AbsoluteFill style={{ scale: String(zoom), transformOrigin: `${fx}px ${fy}px` }}>
        <Img src={staticFile("xs_real2.png")} style={{ width: 1080, height: 1920 }} />
        {recede > 0 && <Img src={staticFile("xs_recede.png")} style={{ position: "absolute", inset: 0, width: 1080, height: 1920, opacity: recede }} />}
        <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0, width: 1080, height: 1920 }}>
          <defs>
            <linearGradient id="enamel" x1="0" x2="1">
              <stop offset="0" stopColor="#dfe3e3" /><stop offset=".3" stopColor="#ffffff" /><stop offset=".7" stopColor="#f6f6f3" /><stop offset="1" stopColor="#d6dad9" />
            </linearGradient>
            <linearGradient id="edge" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor="#d5e3e6" stopOpacity={0.9} /><stop offset=".25" stopColor="#ffffff" stopOpacity={0} />
            </linearGradient>
            <filter id="soft"><feGaussianBlur stdDeviation="3" /></filter>
            <filter id="softer"><feGaussianBlur stdDeviation="6" /></filter>
          </defs>
          {/* recession: the lip-side gum collar gives way, leaving the root surface open to the mouth */}

          {/* incisor crown: chisel-shaped wedge, nearly straight lip side, gently concave tongue side with a cingulum */}
          <path d="M598 546 L644 550 C660 640 688 740 708 800 C732 826 750 860 742 900 C690 912 600 912 522 900 C540 800 566 660 598 546 Z" fill="url(#enamel)" stroke="#c9cdcb" strokeWidth={3} />
          <path d="M598 546 L644 550 C650 570 654 590 656 610 L590 600 Z" fill="url(#edge)" />
          <path d="M600 600 C590 680 575 780 560 880" stroke="#ffffff" strokeWidth={10} strokeLinecap="round" opacity={0.7} filter="url(#soft)" />
          {/* the gum collar redrawn over the crown's neck so the crown sits behind it */}
          <path opacity={1 - recede} d="M510 905 C530 880 560 878 600 890 C640 900 690 894 744 900 L744 915 L510 915 Z" fill="#f7cfc9" filter="url(#soft)" />
          {/* sores where the pouch presses */}
          {[[552, 1060, 13], [558, 1135, 15], [550, 1205, 11], [560, 1180, 8]].map(([x, y, rr], i) => {
            const k = Math.min(1, Math.max(0, sores * 4 - i));
            return <ellipse key={i} cx={x} cy={y} rx={rr * 0.8 * k} ry={rr * 1.3 * k} fill="#c83c35" opacity={0.85} filter="url(#soft)" />;
          })}
          <ellipse cx={553} cy={1100} rx={9 * sores} ry={34 * sores} fill="#ffffff" opacity={0.75 * sores} filter="url(#softer)" />
          {ring > 0 && <ellipse cx={530} cy={1130} rx={120} ry={170} fill="none" stroke={C.coral} strokeWidth={8} strokeDasharray="22 16" opacity={ring} />}
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** Labels with leader lines, drawn above the caption backdrop. */
const Labels: React.FC<{ labels: number }> = ({ labels }) => {
  const lab = (x: number, y: number, tx: number, ty: number, text: string, i: number) => {
    const k = Math.min(1, Math.max(0, labels * 5 - i));
    return (
      <g key={text} opacity={k}>
        <line x1={x} y1={y} x2={x + (tx - x) * k} y2={y + (ty - y) * k} stroke={C.ink} strokeWidth={2.5} />
        <circle cx={x} cy={y} r={7} fill={C.ink} />
        <text x={tx + (tx < x ? -12 : 12)} y={ty + 12} textAnchor={tx < x ? "end" : "start"} fontFamily={SANS} fontWeight={600} fontSize={42} fill={C.ink} stroke={C.paper} strokeWidth={10} paintOrder="stroke">{text}</text>
      </g>
    );
  };
  return (
    <AbsoluteFill>
        <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0, width: 1080, height: 1920 }}>
          {lab(260, 760, 330, 520, "lip", 0)}
          {lab(470, 1180, 230, 1420, "pouch", 1)}
          {lab(800, 1000, 900, 1110, "gum", 2)}
          {lab(640, 700, 860, 600, "tooth", 3)}
          {lab(700, 1500, 820, 1660, "jawbone", 4)}
        </svg>
    </AbsoluteFill>
  );
};

/** Paper fade at the top so captions read over the picture. */
const TopFade = () => <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(244,241,234,0.96) 0%, rgba(244,241,234,0.9) 24%, rgba(244,241,234,0) 40%)" }} />;

const Card: React.FC<{ children: React.ReactNode; bg?: string }> = ({ children, bg = C.paper }) => (
  <AbsoluteFill style={{ background: bg, padding: "150px 90px 120px", gap: 40, justifyContent: "space-between" }}>{children}</AbsoluteFill>
);

/* ---------------- scenes ---------------- */

const Hook = () => (
  <AbsoluteFill>
    <Still src="pouch_tin.jpg" from={1.0} to={1.12} dim={0.75} />
    <AbsoluteFill style={{ padding: "170px 90px" }}>
      {/* Clean open: the whole hook is on screen from frame 0. */}
      <div style={{ fontFamily: SERIF, fontSize: 124, lineHeight: 1.02, color: C.ink }}>Pouch under your lip right now?</div>
    </AbsoluteFill>
  </AbsoluteFill>
);

const SitsThere = () => {
  const frame = useCurrentFrame();
  return (
    <FadeIn>
      <RealSection zoom={interpolate(frame, [0, 90], [1.0, 1.06], clamp)} />
      <TopFade />
      <Labels labels={interpolate(frame, [12, 60], [0, 1], clamp)} />
      <AbsoluteFill style={{ padding: "150px 90px" }}><Words text="It sits in one spot, right against your gum." accent={["gum"]} size={88} /></AbsoluteFill>
    </FadeIn>
  );
};

const Sores = () => {
  const frame = useCurrentFrame();
  return (
    <FadeIn>
      <RealSection sores={interpolate(frame, [45, 105], [0, 1], clamp)} zoom={interpolate(frame, [0, 50], [1, 2.1], { ...clamp, easing: EASE })} fx={545} fy={1130} />
      <TopFade />
      <AbsoluteFill style={{ padding: "150px 90px", gap: 20 }}>
        <Words text="The problem studies report most:" size={52} font={SANS} color={C.soft} perWord={3} />
        <Words text="Sores right where it sits." start={24} accent={["Sores"]} size={104} />
      </AbsoluteFill>
    </FadeIn>
  );
};

const SoreMouth = () => (
  <FadeIn>
    <Still src="pouch_single.jpg" from={1.1} to={1.2} dim={0.8} />
    <AbsoluteFill style={{ padding: "170px 90px" }}>
      <Words text="Next most common: a sore mouth." accent={["sore", "mouth"]} size={104} />
    </AbsoluteFill>
  </FadeIn>
);

const Recede = () => {
  const frame = useCurrentFrame();
  return (
    <FadeIn>
      <RealSection recede={interpolate(frame, [40, 85], [0, 1], { ...clamp, easing: EASE })} zoom={interpolate(frame, [0, 120], [1.2, 1.7], { ...clamp, easing: EASE })} fx={600} fy={950} />
      <TopFade />
      <AbsoluteFill style={{ padding: "150px 90px", gap: 20 }}>
        <Words text="Rarer, in case reports:" size={52} font={SANS} color={C.soft} perWord={3} />
        <Words text="gums pulling back from the teeth." start={18} accent={["pulling", "back"]} size={100} />
      </AbsoluteFill>
    </FadeIn>
  );
};

const Unknown = () => (
  <FadeIn>
    <Card bg={C.teal}>
      <Words text="And cancer?" size={124} color={C.paper} />
      <div style={{ display: "flex", flexDirection: "column", gap: 28 }}>
        <Words text="Nobody knows yet." start={30} size={124} color={C.paper} />
        <Words text="Pouches are too new for long-term studies." start={52} size={60} font={SANS} color="#cfe6e5" perWord={3} />
      </div>
    </Card>
  </FadeIn>
);

const Check = () => {
  const frame = useCurrentFrame();
  return (
    <FadeIn>
      <RealSection sores={0.6} ring={interpolate(frame, [18, 32], [0, 1], clamp)} zoom={interpolate(frame, [0, 100], [1.5, 1.6], clamp)} fx={540} fy={1130} />
      <TopFade />
      <AbsoluteFill style={{ padding: "150px 90px", gap: 24 }}>
        <Words text="Check the spot where it sits." size={96} />
        <Words text="A sore that lasts two weeks? Get it looked at." start={36} size={60} font={SANS} weight={600} color={C.teal} perWord={3} accent={["two", "weeks"]} />
      </AbsoluteFill>
    </FadeIn>
  );
};

const End = () => (
  <FadeIn>
    <Card>
      <Words text="Send this to the friend who pouches." size={104} accent={["pouches"]} />
      <div style={{ display: "flex", flexDirection: "column", gap: 18, fontFamily: SANS, color: C.soft }}>
        <div style={{ fontFamily: SERIF, fontSize: 84, color: C.teal }}>oralcheck.org</div>
        <div style={{ fontSize: 34, lineHeight: 1.35 }}>Source: What is the impact of nicotine pouches on oral health, a systematic review. BMC Oral Health, 2024.</div>
      </div>
    </Card>
  </FadeIn>
);

export const PouchGums: React.FC = () => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: C.paper }}>
      <Track name="Scenes">
        <Sequence name="Hook" from={0} durationInFrames={2.5 * fps}><Hook /></Sequence>
        <Sequence name="Sits there" from={2.5 * fps} durationInFrames={3 * fps}><SitsThere /></Sequence>
        <Sequence name="Sores" from={5.5 * fps} durationInFrames={4 * fps}><Sores /></Sequence>
        <Sequence name="Sore mouth" from={9.5 * fps} durationInFrames={3 * fps}><SoreMouth /></Sequence>
        <Sequence name="Recession" from={12.5 * fps} durationInFrames={4 * fps}><Recede /></Sequence>
        <Sequence name="Unknown" from={16.5 * fps} durationInFrames={4 * fps}><Unknown /></Sequence>
        <Sequence name="Check" from={20.5 * fps} durationInFrames={3.5 * fps}><Check /></Sequence>
        <Sequence name="End" from={24 * fps} durationInFrames={3.5 * fps}><End /></Sequence>
      </Track>
    </AbsoluteFill>
  );
};
