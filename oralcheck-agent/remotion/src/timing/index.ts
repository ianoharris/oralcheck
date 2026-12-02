/** Scene and caption timing written by voice.py from the recorded voice lines. */
export type Line = { text: string; file: string; start: number; dur: number; at: number };
export type Scene = { name: string; from: number; dur: number; lines: Line[] };
export type Timing = { fps: number; total: number; scenes: Scene[] };

export const scene = (t: Timing, name: string): Scene => {
  const s = t.scenes.find((x) => x.name === name);
  if (!s) throw new Error(`no scene ${name}`);
  return s;
};

/** Frames per word so a caption's words appear at the pace they are spoken. */
export const pace = (l: Line, words = l.text.split(" ").length) => Math.max(2, Math.round(l.dur / words));
