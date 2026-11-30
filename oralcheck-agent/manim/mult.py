"""
Mouth Notes, math lane (29 Nov 2026), Mon 22 Feb 2027: smoking and drinking together, more than adding up.

Run by anim.py with the narration's timing (env MN_PLAN = plan json path):
    MN_PLAN=plan.json manim -r 1080,1000 --fps 30 manim/mult.py Mult

Source: Hashibe M, et al. Interaction between tobacco and alcohol use and the risk of head and neck cancer:
pooled analysis in the INHANCE consortium. Cancer Epidemiol Biomarkers Prev 2009;18(2):541-550 (PMC3051410),
Table 3, head and neck cancer (oral cavity, pharynx, larynx), odds ratios vs never-never:
  >20 cigarettes/day, never drinker: 4.15 (2.44-7.07)
  never smoker, >=3 drinks/day:      1.91 (1.27-2.87)
  >20 cigarettes/day and >=3 drinks/day: 14.23 (8.30-24.40)
Arithmetic shown: if the extra risks added, 1 + 3.15 + 0.91 = 5.06, "about 5"; if they multiplied,
4.15 x 1.91 = 7.93, "about 8"; observed 14.23, "about 14" (the paper: a greater than multiplicative joint effect).
(The site's "about 15 times" is the oral cavity row of the same table, 15.49.)
"""
import json, os
from manim import *

PAPER, INK, TEAL, TEAL_L, CORAL, MUTED = "#f5f3f0", "#15201f", "#0d7377", "#5aa8a9", "#e8634a", "#8a9796"
config.background_color = PAPER
config.frame_height = 10.0
config.frame_width = 10.0 * 1080 / 1000
plan = json.load(open(os.environ["MN_PLAN"]))
T = {s["key"]: s["t0"] for s in plan["shots"]}
TOTAL = plan["total"]
SERIF, SANS = "DM Serif Display", "Source Sans 3"


class Mult(Scene):
    def at(self, t):
        dt = t - self.renderer.time
        if dt > 0.02:
            self.wait(dt)

    def construct(self):
        base_y = -3.6
        unit = 0.5                     # height of "1x"
        W = 0.95
        xs = [-3.9, -2.55, -1.2, 0.15, 1.5, 3.1]
        def bar(x, v, color, dashed=False):
            h = v * unit
            if dashed:
                r = DashedVMobject(Rectangle(width=W, height=h, stroke_color=color, stroke_width=4), num_dashes=int(12 + h * 4))
            else:
                r = Rectangle(width=W, height=h, fill_color=color, fill_opacity=0.9, stroke_width=0)
            return r.move_to([x, base_y + h / 2, 0])
        def val(x, v, txt, color):
            return Text(txt, font=SERIF, color=color, font_size=44).move_to([x, base_y + v * unit + 0.42, 0])
        def cap(x, txt):
            return Text(txt, font=SANS, color=MUTED, font_size=25, line_spacing=0.8).move_to([x, base_y - 0.55, 0])
        axis = Line([-4.6, base_y, 0], [4.0, base_y, 0], color=MUTED, stroke_width=3)

        # frame 0: the two habits, side by side, already rising
        title = Text("smoking + drinking", font=SERIF, color=INK, font_size=46).to_edge(UP, buff=0.6)
        b_s0, b_d0 = bar(-0.9, 4.15, TEAL), bar(0.9, 1.91, TEAL_L)
        plus = Text("+", font=SERIF, color=INK, font_size=80).move_to([0, base_y + 1.4, 0])
        self.add(axis, title)
        self.play(GrowFromEdge(b_s0, DOWN), GrowFromEdge(b_d0, DOWN), FadeIn(plus), run_time=1.4, rate_func=rate_functions.ease_out_cubic)
        q = Text("= ?", font=SERIF, color=CORAL, font_size=80).next_to(b_d0, RIGHT, buff=0.5).shift(DOWN * 0.6)
        self.play(FadeIn(q), run_time=0.5)

        # base: neither, the 1x bar
        self.at(T["base"] - 0.1)
        self.play(FadeOut(VGroup(b_s0, b_d0, plus, q, title)), run_time=0.4)
        b1 = bar(xs[0], 1, MUTED); v1 = val(xs[0], 1, "1", MUTED); c1 = cap(xs[0], "neither")
        self.play(GrowFromEdge(b1, DOWN), FadeIn(v1), FadeIn(c1), run_time=0.8)

        self.at(T["smoke"] - 0.1)
        b2 = bar(xs[1], 4.15, TEAL); v2 = val(xs[1], 4.15, "4", TEAL); c2 = cap(xs[1], "1+ pack\na day")
        self.play(GrowFromEdge(b2, DOWN), FadeIn(c2), run_time=1.0); self.play(FadeIn(v2), run_time=0.3)

        self.at(T["drink"] - 0.1)
        b3 = bar(xs[2], 1.91, TEAL_L); v3 = val(xs[2], 1.91, "2", TEAL); c3 = cap(xs[2], "3+ drinks\na day")
        self.play(GrowFromEdge(b3, DOWN), FadeIn(c3), run_time=0.9); self.play(FadeIn(v3), run_time=0.3)

        # if they added: stack the two extra pieces on the 1 (1 + 3.15 + 0.91)
        self.at(T["add"] - 0.1)
        b4 = bar(xs[3], 5.06, INK, dashed=True); v4 = val(xs[3], 5.06, "5", INK); c4 = cap(xs[3], "if they\nadded")
        self.play(Create(b4), FadeIn(c4), run_time=1.1); self.play(FadeIn(v4), run_time=0.3)

        self.at(T["mult"] - 0.1)
        b5 = bar(xs[4], 7.93, INK, dashed=True); v5 = val(xs[4], 7.93, "8", INK); c5 = cap(xs[4], "if they\nmultiplied")
        self.play(Create(b5), FadeIn(c5), run_time=1.2); self.play(FadeIn(v5), run_time=0.3)

        self.at(T["actual"] - 0.1)
        b6 = bar(xs[5], 14.23, CORAL); v6 = val(xs[5], 14.23, "14", CORAL); c6 = cap(xs[5], "both,\nmeasured")
        self.play(GrowFromEdge(b6, DOWN), FadeIn(c6), run_time=1.6, rate_func=rate_functions.ease_out_cubic)
        self.play(FadeIn(v6, scale=1.3), run_time=0.4)

        self.at(T["close"] - 0.1)
        note = Text("odds vs. neither · 17 studies, 11,221 cases", font=SANS, color=MUTED, font_size=22).to_edge(UP, buff=0.35)
        self.play(FadeIn(note), Indicate(b6, color=CORAL, scale_factor=1.04), run_time=1.0)
        self.at(TOTAL - 0.05)
