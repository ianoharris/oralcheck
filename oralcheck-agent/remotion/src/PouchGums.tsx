import type React from "react";
import {
  AbsoluteFill, Easing, Img, Sequence, Track, interpolate, staticFile, useCurrentFrame, useVideoConfig,
} from "remotion";
import { loadFont as loadSerif } from "@remotion/google-fonts/DMSerifDisplay";
import { loadFont as loadSans } from "@remotion/google-fonts/SourceSans3";
import PT from "./timing/pouch.json";
import { pace, scene, type Timing } from "./timing";

const PTM = PT as Timing;
const PS = (n: string) => scene(PTM, n);
const SEGS = ["sits", "sores", "also", "unknown", "check"];

/**
 * Mouth Notes: nicotine pouches and your gums. Silent, captioned.
 * Source: "What is the impact of nicotine pouches on oral health: a systematic review",
 * BMC Oral Health 2024 (PMC11297755). Lesions at the placement site were common; most reported: mouth lesions (48%) and
 * sore mouth (37%); dry mouth and gingival blisters also reported; long-term effects and malignant potential unknown.
 * (The review excluded case reports and found no change in gum recession, so the reel makes no recession claim.)
 */

export const { fontFamily: SERIF } = loadSerif();
export const { fontFamily: SANS } = loadSans("normal", { weights: ["400", "600"] });

export const C = { paper: "#f4f1ea", ink: "#14201f", soft: "#3f5453", teal: "#0d7377", tealLight: "#14a8ae", coral: "#e8634a", tooth: "#fbf9f5", root: "#ece3cf" };
export const EASE = Easing.bezier(0.16, 1, 0.3, 1);
export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Captions: the words appear one at a time, in reading order, starting at `start` frames into the scene. */
export const Words: React.FC<{ text: string; start?: number; perWord?: number; size?: number; color?: string; font?: string; weight?: number; accent?: string[] }> = ({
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
export const Still: React.FC<{ src: string; from?: number; to?: number; dim?: number }> = ({ src, from = 1.04, to = 1.16, dim = 0 }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  return (
    <AbsoluteFill>
      <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover", scale: interpolate(frame, [0, durationInFrames], [from, to], clamp) }} />
      {dim > 0 && <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(244,241,234,${dim}) 0%, rgba(244,241,234,0) 55%)` }} />}
    </AbsoluteFill>
  );
};

export const FadeIn: React.FC<{ children: React.ReactNode }> = ({ children }) => {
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
const RealSection: React.FC<{ sores?: number; recede?: number; blisters?: number; ring?: number; zoom?: number; fx?: number; fy?: number }> = ({
  sores = 0, recede = 0, blisters = 0, ring = 0, zoom = 1, fx = 540, fy = 1000,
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
          {/* small blisters on the gum above the pouch */}
          {[[521, 958, 11], [536, 990, 9], [512, 1000, 8], [530, 1022, 7]].map(([x, y, rr], i) => {
            const k = Math.min(1, Math.max(0, blisters * 4 - i));
            return <circle key={`b${i}`} cx={x} cy={y} r={rr * k} fill="#fff6f2" fillOpacity={0.85} stroke="#e98f88" strokeWidth={2} />;
          })}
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

export const Card: React.FC<{ children: React.ReactNode; bg?: string }> = ({ children, bg = C.paper }) => (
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

/** A caption block that fades out over its last 8 frames, so captions hand over while the camera keeps moving. */
const Caption: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  return (
    <AbsoluteFill style={{ padding: "150px 90px", gap: 22, opacity: interpolate(frame, [durationInFrames - 8, durationInFrames], [1, 0], clamp) }}>
      {children}
    </AbsoluteFill>
  );
};

const SoreMouth = () => (
  <FadeIn>
    <Still src="pouch_single.jpg" from={1.1} to={1.2} dim={0.8} />
    <AbsoluteFill style={{ padding: "170px 90px" }}>
      <Words text="Ever had a sore mouth from one?" accent={["sore", "mouth"]} size={104} start={PS("photo").lines[0].start} perWord={pace(PS("photo").lines[0])} />
    </AbsoluteFill>
  </FadeIn>
);

/**
 * One continuous camera move through the section: wide with labels, down to where the pouch presses as the sores
 * appear, up to the gumline as it recedes, back out wide for "and cancer?", then in to the spot to check.
 * Keyframes are in frames from the start of this scene; the camera never cuts.
 */
const Journey = () => {
  const frame = useCurrentFrame();
  // The camera path was designed on segments of 112, 130, 150, 110 and 98 frames; the voice sets the real lengths,
  // so time is remapped segment by segment and the camera stays in step with what is being said.
  const lens = SEGS.map((n) => PS(n).dur);
  const B = lens.reduce<number[]>((acc, d) => [...acc, acc[acc.length - 1] + d], [0]);
  const f = interpolate(frame, B, [0, 112, 242, 392, 502, 600], clamp);
  const keys = [0, 75, 120, 230, 275, 380, 425, 500, 545, 600];
  const cam = (v: number[]) => interpolate(f, keys, v, { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const L = (n: string, j = 0) => PS(n).lines[j];
  const sub = (n: string, j: number, before: number) => L(n, j).start + before * pace(L(n, j));
  return (
    <FadeIn>
      <RealSection
        zoom={cam([1.0, 1.06, 2.0, 2.05, 2.3, 2.35, 1.05, 1.07, 1.55, 1.6])}
        fx={cam([540, 540, 545, 545, 528, 528, 540, 540, 540, 540])}
        fy={cam([1000, 1000, 1130, 1130, 990, 990, 1050, 1050, 1130, 1130])}
        sores={interpolate(f, [140, 200], [0, 1], clamp)}
        blisters={interpolate(f, [285, 330], [0, 1], clamp)}
        ring={interpolate(f, [520, 540], [0, 1], clamp)}
      />
      <TopFade />
      <AbsoluteFill style={{ opacity: interpolate(f, [95, 115], [1, 0], clamp) }}>
        <Labels labels={interpolate(f, [10, 60], [0, 1], clamp)} />
      </AbsoluteFill>
      <Sequence name="It sits there" from={B[0]} durationInFrames={lens[0]}>
        <Caption><Words text="It sits in one spot, right against your gum." accent={["gum"]} size={88} start={L("sits").start} perWord={pace(L("sits"))} /></Caption>
      </Sequence>
      <Sequence name="Sores" from={B[1]} durationInFrames={lens[1]}>
        <Caption>
          <Words text="Reported most in studies:" size={52} font={SANS} color={C.soft} start={L("sores").start} perWord={pace(L("sores"))} />
          <Words text="Sores right where it sits." start={sub("sores", 0, 4)} accent={["Sores"]} size={104} perWord={pace(L("sores"))} />
        </Caption>
      </Sequence>
      <Sequence name="Also reported" from={B[2]} durationInFrames={lens[2]}>
        <Caption>
          <Words text="Also reported:" size={52} font={SANS} color={C.soft} start={L("also").start} perWord={pace(L("also"))} />
          <Words text="dry mouth and blisters on the gums." start={sub("also", 0, 2)} accent={["blisters"]} size={100} perWord={pace(L("also"))} />
        </Caption>
      </Sequence>
      <Sequence name="Unknown" from={B[3]} durationInFrames={lens[3]}>
        <Caption>
          <Words text="And cancer?" size={110} start={L("unknown").start} perWord={pace(L("unknown"))} />
          <Words text="Nobody knows yet." start={sub("unknown", 0, 2)} size={110} accent={["Nobody", "knows", "yet"]} perWord={pace(L("unknown"))} />
          <Words text="Pouches are too new for long-term studies." start={L("unknown", 1).start} size={54} font={SANS} color={C.soft} perWord={pace(L("unknown", 1))} />
        </Caption>
      </Sequence>
      <Sequence name="Check" from={B[4]} durationInFrames={lens[4]}>
        <Caption>
          <Words text="Check the spot where it sits." size={96} start={L("check").start} perWord={pace(L("check"))} />
          <Words text="A sore that lasts two weeks? Get it looked at." start={L("check", 1).start} size={60} font={SANS} weight={600} color={C.teal} perWord={pace(L("check", 1))} accent={["two", "weeks"]} />
        </Caption>
      </Sequence>
    </FadeIn>
  );
};

const End = () => (
  <FadeIn>
    <Card>
      <Words text="Send this to the friend who pouches." size={104} accent={["pouches"]} start={PS("end").lines[0].start} perWord={pace(PS("end").lines[0])} />
      <div style={{ display: "flex", flexDirection: "column", gap: 18, fontFamily: SANS, color: C.soft }}>
        <div style={{ fontFamily: SERIF, fontSize: 84, color: C.teal }}>oralcheck.org</div>
        <div style={{ fontSize: 34, lineHeight: 1.35 }}>Source: What is the impact of nicotine pouches on oral health, a systematic review. BMC Oral Health, 2024.</div>
      </div>
    </Card>
  </FadeIn>
);

export const POUCH_FRAMES = PTM.total;

export const PouchGums: React.FC = () => {
  const j0 = PS("sits").from, jl = SEGS.reduce((n, x) => n + PS(x).dur, 0);
  return (
    <AbsoluteFill style={{ background: C.paper }}>
      <Track name="Scenes">
        <Sequence name="Hook" durationInFrames={PS("hook").dur}><Hook /></Sequence>
        <Sequence name="Sore mouth" from={PS("photo").from} durationInFrames={PS("photo").dur}><SoreMouth /></Sequence>
        <Sequence name="Journey" from={j0} durationInFrames={jl}><Journey /></Sequence>
        <Sequence name="End" from={PS("end").from} durationInFrames={PS("end").dur}><End /></Sequence>
      </Track>
    </AbsoluteFill>
  );
};
