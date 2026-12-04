import type React from "react";
import { AbsoluteFill, Easing, Sequence, Track, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { C, Card, EASE, FadeIn, SANS, SERIF, Still, Words, clamp } from "./PouchGums";
import T from "./timing/mouthful.json";
import { pace, scene, type Timing } from "./timing";

const TM = T as Timing;
const S = (n: string) => scene(TM, n);

/**
 * Mouthful launch reel: "day one starts today" (posts Thu 3 Dec 2026, 9:00am CT; Mouthful's Day 1 is 3 Dec).
 * The demo prompt is from day 4 of the bank (face-bones) so it spoils nothing on Day 1. Points are the bank's
 * hand-set values (src/lib/mouthful/bank.ts): jawbone 1, cheekbone 2, mandible 6, maxilla 7, zygomatic bone 9.
 */

/** The periodontal probe from the game: a graduated bar marked 1 to 10, dark bands at 4 to 5 and 9 to 10. */
const Probe: React.FC<{ value: number; tone?: string; height?: number; ticks?: boolean }> = ({ value, tone = C.teal, height = 22, ticks = false }) => (
  <div style={{ display: "flex", flexDirection: "column", gap: 8, width: "100%" }}>
    <div style={{ position: "relative", height, borderRadius: height, background: "rgba(20,32,31,0.08)", overflow: "hidden" }}>
      {[4, 9].map((b) => <div key={b} style={{ position: "absolute", top: 0, bottom: 0, left: `${b * 10}%`, width: "10%", background: "rgba(20,32,31,0.10)" }} />)}
      <div style={{ position: "absolute", top: 0, bottom: 0, left: 0, width: `${Math.max(0, Math.min(10, value)) * 10}%`, background: tone, borderRadius: height }} />
    </div>
    {ticks && (
      <div style={{ position: "relative", height: 40, fontFamily: "monospace", fontSize: 32, color: C.soft }}>
        {Array.from({ length: 10 }, (_, i) => <span key={i} style={{ position: "absolute", left: `${i * 10 + 5}%`, translate: "-50% 0" }}>{i + 1}</span>)}
      </div>
    )}
  </div>
);

const Hook = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Still src="tray.png" from={1.0} to={1.1} dim={0.85} />
      <AbsoluteFill style={{ padding: "170px 90px", justifyContent: "space-between" }}>
        {/* Clean open: the whole hook on screen from frame 0, over a moving picture. */}
        <div style={{ fontFamily: SERIF, fontSize: 132, lineHeight: 1.02, color: C.ink }}>Name a bone in your face. Go.</div>
        <div style={{ background: "rgba(244,241,234,0.9)", borderRadius: 16, padding: "28px 32px" }}>
          <Probe value={interpolate(frame, [0, 75], [10, 7.5], clamp)} height={26} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const ANSWERS: [string, number][] = [["Jawbone", 1], ["Cheekbone", 2], ["Mandible", 6], ["Maxilla", 7], ["Zygomatic bone", 9]];

/** The game card: prompt, a draining timer probe, then answers landing one by one with their points. */
const Answers = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const every = 30;
  return (
    <FadeIn>
      <Card>
        <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
          <Words text="Everyday answers score a little." size={88} start={S("answers").lines[0].start} perWord={pace(S("answers").lines[0])} />
          <Words text="The real term scores a lot." start={S("answers").lines[1].start} size={88} perWord={pace(S("answers").lines[1])} accent={["real", "term"]} />
        </div>
        <div style={{ background: "#fbf9f5", border: "1px solid rgba(20,32,31,0.08)", borderRadius: 24, padding: 44, display: "flex", flexDirection: "column", gap: 30 }}>
          <div style={{ fontFamily: SANS, fontSize: 32, color: C.soft }}>Anatomy · prompt 4 of 7</div>
          <div style={{ fontFamily: SERIF, fontSize: 74, lineHeight: 1.08, color: C.ink }}>Name a bone in your jaw or face.</div>
          <Probe value={interpolate(frame, [0, 7 * fps], [7.5, 2.5], clamp)} tone={C.ink} height={14} />
          <div style={{ display: "flex", flexDirection: "column", gap: 22, marginTop: 8 }}>
            {ANSWERS.map(([name, pts], i) => {
              const t = 12 + i * every;
              const fill = interpolate(frame, [t + 6, t + 24], [0, pts], { ...clamp, easing: EASE });
              return (
                <div key={name} style={{
                  display: "grid", gridTemplateColumns: "360px 1fr 80px", alignItems: "center", gap: 24,
                  opacity: interpolate(frame, [t, t + 6], [0, 1], clamp),
                  translate: interpolate(frame, [t, t + 12], ["0px 20px", "0px 0px"], { ...clamp, easing: EASE }),
                }}>
                  <span style={{ fontFamily: SANS, fontWeight: 600, fontSize: 50, color: C.ink }}>{name}</span>
                  <Probe value={fill} tone={pts >= 7 ? C.coral : C.teal} height={20} />
                  <span style={{ fontFamily: SERIF, fontSize: 66, color: pts >= 7 ? C.coral : C.ink, textAlign: "right" }}>{Math.round(fill)}</span>
                </div>
              );
            })}
          </div>
        </div>
      </Card>
    </FadeIn>
  );
};

const Rarer = () => {
  const frame = useCurrentFrame();
  return (
    <FadeIn>
      <Card>
        <Words text="The rarer your answer, the deeper it goes." size={100} start={S("rarer").lines[0].start} perWord={pace(S("rarer").lines[0])} accent={["rarer", "deeper"]} />
        <div style={{ display: "flex", flexDirection: "column", gap: 34 }}>
          <Probe value={interpolate(frame, [20, 70], [0, 10], { ...clamp, easing: EASE })} tone={C.coral} height={34} ticks />
          <Words text="Points come from what everyone answers." start={S("rarer").lines[1].start} size={52} font={SANS} color={C.soft} perWord={pace(S("rarer").lines[1])} />
        </div>
      </Card>
    </FadeIn>
  );
};

/** Seven prompts as a gum chart of vertical probes, like the end of a game. */
const Seven = () => {
  const frame = useCurrentFrame();
  const scores = [2, 7, 4, 9, 1, 6, 10];
  return (
    <FadeIn>
      <Card>
        <Words text="Seven prompts a day. Thirty seconds each." size={96} start={S("seven").lines[0].start} perWord={pace(S("seven").lines[0])} />
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end", height: 640, padding: "0 30px" }}>
          {scores.map((v, i) => {
            const k = interpolate(frame, [14 + i * 6, 40 + i * 6], [0, v / 10], { ...clamp, easing: EASE });
            return (
              <div key={i} style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 18, height: "100%" }}>
                <div style={{ position: "relative", flex: 1, width: 40, borderRadius: 40, background: "rgba(20,32,31,0.08)", overflow: "hidden" }}>
                  {[4, 9].map((b) => <div key={b} style={{ position: "absolute", left: 0, right: 0, bottom: `${b * 10}%`, height: "10%", background: "rgba(20,32,31,0.10)" }} />)}
                  <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: `${k * 100}%`, background: v >= 7 ? C.coral : C.teal, borderRadius: 40 }} />
                </div>
                <span style={{ fontFamily: SERIF, fontSize: 48, color: C.ink }}>{Math.round(k * 10)}</span>
              </div>
            );
          })}
        </div>
      </Card>
    </FadeIn>
  );
};

const DayOne = () => {
  const frame = useCurrentFrame();
  const l = S("dayone").lines[0];
  const DAY1 = l.start + Math.round(l.dur * 0.42); // "Mouthful is live." is about 42% of the line
  return (
    <FadeIn>
      <AbsoluteFill style={{ background: C.teal, padding: "170px 90px", justifyContent: "center", gap: 36 }}>
        <div style={{ fontFamily: SANS, fontSize: 50, color: "#cfe6e5", opacity: interpolate(frame, [0, 10], [0, 1], clamp) }}>Mouthful is live</div>
        <div style={{ fontFamily: SERIF, fontSize: 140, lineHeight: 1.0, color: C.paper,
          scale: interpolate(frame, [DAY1, DAY1 + 22], [0.92, 1], { ...clamp, easing: Easing.out(Easing.cubic) }),
          opacity: interpolate(frame, [DAY1, DAY1 + 10], [0, 1], clamp) }}>A new seven every day.</div>
      </AbsoluteFill>
    </FadeIn>
  );
};

const End = () => (
  <FadeIn>
    <Card>
      <Words text="Send this to the friend who thinks they know teeth." size={96} start={S("end").lines[0].start} accent={["know", "teeth"]} perWord={pace(S("end").lines[0])} />
      <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
        <div style={{ fontFamily: SERIF, fontSize: 76, color: C.teal, lineHeight: 1.1 }}>oralcheck.org/<wbr />interactive/mouthful</div>
        <div style={{ fontFamily: SANS, fontSize: 38, color: C.soft }}>Free, no sign-up. English, Español, Português.</div>
      </div>
    </Card>
  </FadeIn>
);

export const MOUTHFUL_FRAMES = TM.total;

export const MouthfulLaunch: React.FC = () => {
  return (
    <AbsoluteFill style={{ background: C.paper }}>
      <Track name="Scenes">
        <Sequence name="Hook" durationInFrames={S("hook").dur}><Hook /></Sequence>
        <Sequence name="Answers" from={S("answers").from} durationInFrames={S("answers").dur}><Answers /></Sequence>
        <Sequence name="Rarer" from={S("rarer").from} durationInFrames={S("rarer").dur}><Rarer /></Sequence>
        <Sequence name="Seven" from={S("seven").from} durationInFrames={S("seven").dur}><Seven /></Sequence>
        <Sequence name="Day one" from={S("dayone").from} durationInFrames={S("dayone").dur}><DayOne /></Sequence>
        <Sequence name="End" from={S("end").from} durationInFrames={S("end").dur}><End /></Sequence>
      </Track>
    </AbsoluteFill>
  );
};
