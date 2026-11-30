"""
Mouth Notes, math lane (29 Nov 2026), Thu 18 Feb 2027: how much spit you make, and why dry mouth matters.

Run by anim.py with the narration's timing (env MN_PLAN = plan json path):
    MN_PLAN=plan.json manim -r 1080,1000 --fps 30 manim/spit.py Spit

Sources:
  - Cleveland Clinic, Saliva: salivary glands make about 0.5 to 1.5 liters (2 to 6.3 cups) a day in most adults.
  - NIDCR, Dry Mouth: saliva washes away food, helps keep harmful germs in check, and carries calcium and
    phosphate that keep teeth strong; dry mouth makes chewing, swallowing and talking hard and raises the risk
    of tooth decay and fungal infections; it is not a normal part of aging; hundreds of medicines can cause it,
    as can radiation to the head and neck and conditions such as Sjogren's disease and diabetes; tips: sip
    water, sugarless gum, limit caffeine, avoid tobacco and alcohol; see a dentist or doctor to find out why.
Picture: a measuring jug marked in cups fills to the 2-to-6 band; the three jobs appear beside it; the level
drains and the jobs fade; a field of small pills ("hundreds of medicines"); the tips; the jug refills.
"""
import json, os
from manim import *

PAPER, INK, TEAL, TEAL_L, CORAL, MUTED = "#f5f3f0", "#15201f", "#0d7377", "#5aa8a9", "#e8634a", "#8a9796"
config.background_color = PAPER
config.frame_height = 10.0
config.frame_width = 10.0 * 1080 / 1000   # the stage band is 1080 x 1000, not 16:9
plan = json.load(open(os.environ["MN_PLAN"]))
T = {s["key"]: s["t0"] for s in plan["shots"]}
TOTAL = plan["total"]
SERIF, SANS = "DM Serif Display", "Source Sans 3"


class Spit(Scene):
    def at(self, t):
        dt = t - self.renderer.time
        if dt > 0.02:
            self.wait(dt)

    def construct(self):
        # ---- the jug: an outline, cup marks, and a liquid level driven by a tracker ----
        JW, JH = 2.6, 5.2
        jug = RoundedRectangle(width=JW, height=JH, corner_radius=0.35, color=INK, stroke_width=5).shift(LEFT * 3.2 + DOWN * 0.1)
        bottom = jug.get_bottom()[1] + 0.12
        top = jug.get_top()[1] - 0.25
        CUPS = 7.0
        yof = lambda c: bottom + (top - bottom) * c / CUPS
        marks = VGroup(); nums = VGroup()
        for c in range(1, 7):
            y = yof(c)
            marks.add(Line([jug.get_left()[0] + 0.05, y, 0], [jug.get_left()[0] + 0.45, y, 0], color=MUTED, stroke_width=3))
            nums.add(Text(str(c), font=SANS, color=MUTED, font_size=26).move_to([jug.get_left()[0] - 0.3, y, 0]))
        unit = Text("cups", font=SANS, color=MUTED, font_size=24).next_to(nums, UP, buff=0.25)
        level = ValueTracker(1.2)
        def liquid():
            h = max(0.02, yof(level.get_value()) - bottom)
            r = Rectangle(width=JW - 0.24, height=h, fill_color=TEAL_L, fill_opacity=0.85, stroke_width=0)
            r.move_to([jug.get_center()[0], bottom + h / 2, 0])
            return r
        liq = always_redraw(liquid)
        band = Rectangle(width=JW + 0.5, height=yof(6) - yof(2), fill_color=TEAL, fill_opacity=0.10, stroke_width=0).move_to([jug.get_center()[0], (yof(6) + yof(2)) / 2, 0])
        band_lab = Text("2 to 6 cups\na day", font=SERIF, color=TEAL, font_size=56, line_spacing=0.8).next_to(band, RIGHT, buff=0.35)

        # frame 0: the jug is already filling
        self.add(liq, jug, marks, nums, unit)
        self.play(level.animate.set_value(4.2), run_time=1.6, rate_func=rate_functions.ease_out_cubic)
        self.play(FadeIn(band), level.animate.set_value(6.0), run_time=1.4)

        # ---- the answer (held from the hook, 30 Nov 2026), then the three jobs ----
        self.at(T["jobs"] - 0.1)
        self.play(FadeIn(band_lab, shift=LEFT * 0.2), run_time=0.6)
        self.wait(1.4)
        def job(txt, color=TEAL):
            d = Dot(radius=0.13, color=color)
            t = Text(txt, font=SANS, color=INK, font_size=30)
            return VGroup(d, t).arrange(RIGHT, buff=0.25)
        jobs = VGroup(job("washes food away"), job("keeps germs in check"), job("minerals for your teeth")).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        jobs.next_to(jug, RIGHT, buff=0.5).shift(DOWN * 0.3)
        self.play(FadeOut(band_lab), band.animate.set_opacity(0.05), run_time=0.4)
        for j in jobs:
            self.play(FadeIn(j, shift=RIGHT * 0.2), run_time=0.55)

        # ---- running low: the level drains, the jobs fade, the problems appear ----
        self.at(T["low"] - 0.1)
        self.play(level.animate.set_value(0.7), jobs.animate.set_opacity(0.25), run_time=1.8, rate_func=rate_functions.ease_in_out_sine)
        probs = VGroup(job("harder to chew, swallow, talk", CORAL), job("more decay", CORAL), job("more mouth infections", CORAL)).arrange(DOWN, aligned_edge=LEFT, buff=0.45)
        probs.move_to(jobs, aligned_edge=LEFT)
        self.play(FadeOut(jobs), run_time=0.3)
        for p in probs:
            self.play(FadeIn(p, shift=RIGHT * 0.2), run_time=0.5)

        # ---- the usual cause: medicines, hundreds of them ----
        self.at(T["cause"] - 0.1)
        self.play(FadeOut(probs), run_time=0.4)
        age = Text("not a normal part of aging", font=SERIF, color=INK, font_size=40).to_edge(UP, buff=0.45).shift(RIGHT * 1.3)
        self.play(FadeIn(age, shift=DOWN * 0.15), run_time=0.6)
        pills = VGroup()
        for r in range(8):
            for c in range(10):
                p = RoundedRectangle(width=0.36, height=0.17, corner_radius=0.085, fill_color=CORAL if (r * 10 + c) % 3 else TEAL,
                                     fill_opacity=0.9, stroke_width=0).rotate(0.4 * ((r + c) % 3 - 1))
                p.move_to([-1.0 + c * 0.52, 1.4 - r * 0.42, 0])
                pills.add(p)
        self.play(LaggedStart(*[GrowFromCenter(p) for p in pills], lag_ratio=0.02), run_time=1.8)
        hundreds = Text("hundreds of medicines", font=SANS, weight=BOLD, color=CORAL, font_size=36).next_to(pills, DOWN, buff=0.35)
        self.play(FadeIn(hundreds), run_time=0.5)

        # ---- also: radiation, some conditions ----
        self.at(T["also"] - 0.1)
        also = VGroup(job("radiation to the head and neck", INK), job("Sjögren's disease", INK), job("diabetes", INK)).arrange(DOWN, aligned_edge=LEFT, buff=0.4)
        also.next_to(jug, RIGHT, buff=0.5).shift(DOWN * 0.3)
        self.play(FadeOut(pills), FadeOut(hundreds), run_time=0.4)
        for a in also:
            self.play(FadeIn(a, shift=RIGHT * 0.2), run_time=0.45)

        # ---- the tips; the jug refills ----
        self.at(T["tips"] - 0.1)
        self.play(FadeOut(also), FadeOut(age), run_time=0.4)
        tips = VGroup(job("sip water"), job("sugar-free gum"), job("less caffeine"), job("skip tobacco and alcohol")).arrange(DOWN, aligned_edge=LEFT, buff=0.4)
        tips.next_to(jug, RIGHT, buff=0.5).shift(DOWN * 0.3)
        self.play(LaggedStart(*[FadeIn(t, shift=RIGHT * 0.2) for t in tips], lag_ratio=0.35), level.animate.set_value(3.6), run_time=2.6)

        # ---- close: stays dry, ask why ----
        self.at(T["close"] - 0.1)
        ask = Text("Stays dry? Ask why.", font=SERIF, color=TEAL, font_size=48).next_to(tips, UP, buff=0.6, aligned_edge=LEFT)
        self.play(FadeIn(ask, shift=DOWN * 0.15), run_time=0.6)
        self.play(level.animate.set_value(4.4), run_time=1.6, rate_func=there_and_back)
        self.at(TOTAL - 0.05)
