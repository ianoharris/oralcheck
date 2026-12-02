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
 * Side view of the front of the mouth: lip on the left, a lower front tooth, the gum over its root,
 * and the pouch tucked between lip and gum. `sores` 0..1 brings in the irritation where the pouch sits;
 * `recede` 0..1 pulls the gum line down the tooth.
 */
const Mouth: React.FC<{ pouch?: number; sores?: number; recede?: number; ring?: number }> = ({ pouch = 1, sores = 0, recede = 0, ring = 0 }) => {
  const g = 540 + recede * 110; // gum line on the tooth
  const label = { fontFamily: SANS, fontSize: 36, fill: C.soft } as const;
  return (
    <svg viewBox="0 0 900 1000" style={{ width: 900, height: 1000 }}>
      {/* lower front tooth, side view: thin biting edge at the top, root below the gum */}
      <path d="M560 230 C548 300 530 420 512 540 L540 900 C548 935 598 935 606 900 L642 540 C620 420 588 300 574 230 C570 218 564 218 560 230 Z" fill={C.root} stroke={C.soft} strokeWidth={4} />
      <path d="M560 230 C548 300 530 420 512 540 L642 540 C620 420 588 300 574 230 C570 218 564 218 560 230 Z" fill={C.tooth} stroke={C.soft} strokeWidth={4} />
      {/* gum; its edge slides down the tooth as it recedes */}
      <path d={`M415 1000 L415 900 C432 780 470 ${g + 70} 512 ${g} C530 ${g - 12} 560 ${g + 16} 642 ${g} C700 ${g + 6} 800 ${g + 20} 900 ${g + 30} L900 1000 Z`} fill={C.teal} opacity={0.9} />
      {/* irritation on the gum where the pouch sits */}
      {[[482, 690, 24], [470, 770, 20], [494, 630, 15], [458, 840, 14]].map(([x, y, r], i) => (
        <circle key={i} cx={x} cy={y} r={r * Math.min(1, Math.max(0, sores * 4 - i))} fill={C.coral} stroke={C.paper} strokeWidth={3} />
      ))}
      {/* the pouch, tucked between lip and gum */}
      <rect x={378} y={640} width={78} height={200} rx={34} fill="#ffffff" stroke={C.soft} strokeWidth={3} opacity={pouch} transform="rotate(-6 417 740)" />
      {/* lower lip, curling down into the fold where it meets the gum */}
      <path d="M80 380 C200 360 330 380 380 470 C400 520 380 640 372 760 C366 860 390 930 415 1000 L0 1000 L0 390 Z" fill={C.tealLight} opacity={0.3} />
      <path d="M80 380 C200 360 330 380 380 470 C400 520 380 640 372 760 C366 860 390 930 415 1000" fill="none" stroke={C.teal} strokeWidth={5} />
      {ring > 0 && <circle cx={440} cy={740} r={130} fill="none" stroke={C.coral} strokeWidth={8} strokeDasharray="20 16" opacity={ring} />}
      <text x={170} y={600} {...label}>lip</text>
      <text x={730} y={g + 150} {...label} fill={C.paper}>gum</text>
      <text x={660} y={330} {...label}>tooth</text>
      {pouch > 0.5 && ring === 0 && <text x={300} y={610} {...label}>pouch</text>}
    </svg>
  );
};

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
      <Card>
        <Words text="It sits in one spot, right against your gum." accent={["gum"]} />
        <div style={{ alignSelf: "center", translate: interpolate(frame, [0, 40], ["0px 40px", "0px 0px"], { ...clamp, easing: EASE }) }}>
          <Mouth pouch={interpolate(frame, [10, 30], [0, 1], clamp)} />
        </div>
      </Card>
    </FadeIn>
  );
};

const Sores = () => {
  const frame = useCurrentFrame();
  return (
    <FadeIn>
      <Card>
        <div style={{ display: "flex", flexDirection: "column", gap: 24 }}>
          <Words text="The problem studies report most:" size={56} font={SANS} color={C.soft} perWord={3} />
          <Words text="Sores right where it sits." start={24} accent={["Sores"]} size={110} />
        </div>
        <div style={{ alignSelf: "center" }}><Mouth sores={interpolate(frame, [40, 100], [0, 1], clamp)} /></div>
      </Card>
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
      <Card>
        <div style={{ display: "flex", flexDirection: "column", gap: 24 }}>
          <Words text="Rarer, in case reports:" size={56} font={SANS} color={C.soft} perWord={3} />
          <Words text="gums pulling back from the teeth." start={18} accent={["pulling", "back"]} size={104} />
        </div>
        <div style={{ alignSelf: "center" }}><Mouth recede={interpolate(frame, [40, 110], [0, 1], { ...clamp, easing: EASE })} /></div>
      </Card>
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
      <Card>
        <div style={{ display: "flex", flexDirection: "column", gap: 28 }}>
          <Words text="Check the spot where it sits." size={100} />
          <Words text="A sore that lasts two weeks? Get it looked at." start={36} size={64} font={SANS} weight={600} color={C.teal} perWord={3} accent={["two", "weeks"]} />
        </div>
        <div style={{ alignSelf: "center" }}>
          <Mouth pouch={interpolate(frame, [0, 20], [1, 0], clamp)} sores={0.5} ring={interpolate(frame, [20, 34], [0, 1], clamp)} />
        </div>
      </Card>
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
