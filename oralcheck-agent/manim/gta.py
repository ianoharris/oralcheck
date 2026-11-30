"""
Timely short (30 Nov 2026, Ian: "do the gta one"), Wed 2 Dec 2026: GTA 6 took 13 years; a mouth sore gets two weeks.

Run by anim.py with the narration's timing (env MN_PLAN = plan json path):
    MN_PLAN=plan.json manim -r 1080,1000 --fps 30 manim/gta.py Gta

Facts:
  - Grand Theft Auto V released 17 September 2013 (Rockstar Games); Grand Theft Auto VI released 19 November 2026.
    Thirteen years between them. The game is named in words only: no game art, logos or footage.
  - The two-week rule: a mouth sore that does not heal within about two weeks should be checked (American Cancer
    Society, Signs and Symptoms of Oral Cavity and Oropharyngeal Cancers; the site's own two-week rule).
  - The sides of the tongue are among the most common sites of oral cancer (as in the 28 Nov short).
Picture (changes every 1 to 2 s): a loading bar and a year counter racing 2013 to 2026; a two-point timeline; the long
bar collapses into a row of 14 day squares; the days fill, day 15 turns coral; a tongue with both sides lit; a group
chat. Nothing on screen names a person.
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


class Gta(Scene):
    def at(self, t):
        dt = t - self.renderer.time
        if dt > 0.02:
            self.wait(dt)

    def construct(self):
        # ---- frame 0: a loading bar and the years racing by ----
        year = ValueTracker(2013)
        yr = always_redraw(lambda: Text(str(int(year.get_value())), font=SERIF, color=INK, font_size=190).move_to(UP * 1.4))
        frame_bar = RoundedRectangle(width=8.0, height=0.55, corner_radius=0.27, color=INK, stroke_width=4).move_to(DOWN * 1.0)
        fill_k = ValueTracker(0.03)
        def fill():
            w = max(0.05, 7.8 * fill_k.get_value())
            return RoundedRectangle(width=w, height=0.37, corner_radius=0.18, fill_color=TEAL, fill_opacity=1, stroke_width=0) \
                .move_to(frame_bar.get_left() + RIGHT * (0.1 + w / 2))
        bar = always_redraw(fill)
        loading = Text("loading", font=SANS, color=MUTED, font_size=44).next_to(frame_bar, DOWN, buff=0.35)
        self.add(yr, frame_bar, bar, loading)
        self.play(year.animate.set_value(2019), fill_k.animate.set_value(0.45), run_time=1.3, rate_func=linear)
        self.play(year.animate.set_value(2026), fill_k.animate.set_value(0.97), run_time=1.3, rate_func=rate_functions.ease_out_sine)

        # ---- wait: the two release dates, thirteen years apart ----
        self.at(T["wait"] - 0.1)
        self.play(FadeOut(VGroup(yr, frame_bar, bar, loading)), run_time=0.35)
        line = Line(LEFT * 3.9, RIGHT * 3.9, color=INK, stroke_width=4).shift(DOWN * 0.4)
        d1, d2 = Dot(line.get_left(), radius=0.16, color=TEAL), Dot(line.get_right(), radius=0.16, color=TEAL)
        l1 = VGroup(Text("GTA 5", font=SERIF, color=INK, font_size=66), Text("Sep 2013", font=SANS, color=MUTED, font_size=38)).arrange(DOWN, buff=0.12).next_to(d1, UP, buff=0.35)
        l2 = VGroup(Text("GTA 6", font=SERIF, color=INK, font_size=66), Text("Nov 19, 2026", font=SANS, color=MUTED, font_size=38)).arrange(DOWN, buff=0.12).next_to(d2, UP, buff=0.35)
        self.play(Create(line), FadeIn(d1, scale=2), FadeIn(l1, shift=UP * 0.2), run_time=0.9)
        self.play(FadeIn(d2, scale=2), FadeIn(l2, shift=UP * 0.2), run_time=0.7)
        span_ = Text("13 years", font=SERIF, color=TEAL, font_size=110).next_to(line, DOWN, buff=0.55)
        self.play(GrowFromCenter(span_), run_time=0.7)

        # ---- sore: thirteen years collapses into fourteen days ----
        self.at(T["sore"] - 0.1)
        long_bar = Rectangle(width=8.0, height=0.5, fill_color=TEAL_L, fill_opacity=0.9, stroke_width=0).move_to(line)
        self.play(FadeOut(VGroup(l1, l2, d1, d2)), ReplacementTransform(line, long_bar), span_.animate.set_opacity(0.35), run_time=0.8)
        S = 0.6
        days = VGroup(*[RoundedRectangle(width=S, height=S, corner_radius=0.08, color=INK, stroke_width=3) for _ in range(14)]).arrange(RIGHT, buff=0.08)
        days.move_to(DOWN * 0.4)
        two = Text("a mouth sore: 2 weeks", font=SERIF, color=INK, font_size=64).next_to(days, UP, buff=0.7)
        self.play(ReplacementTransform(long_bar, days), FadeOut(span_), run_time=1.0)
        self.play(FadeIn(two, shift=DOWN * 0.15), run_time=0.6)

        # ---- rule: the days fill; day 15 is the line ----
        self.at(T["rule"] - 0.1)
        nums = VGroup(*[Text(str(i + 1), font=SANS, color=MUTED, font_size=28).next_to(d, DOWN, buff=0.12) for i, d in enumerate(days)])
        self.play(FadeIn(nums), run_time=0.3)
        self.play(LaggedStart(*[d.animate.set_fill(TEAL, opacity=0.85) for d in days], lag_ratio=0.18), run_time=2.2)
        d15 = RoundedRectangle(width=S, height=S, corner_radius=0.08, color=CORAL, stroke_width=4, fill_color=CORAL, fill_opacity=0.9)
        d15.next_to(days[-1], RIGHT, buff=0.08)
        n15 = Text("15", font=SANS, color=CORAL, font_size=28).next_to(d15, DOWN, buff=0.12)
        self.play(VGroup(days, nums).animate.shift(LEFT * (S + 0.08) / 2), run_time=0.3)
        d15.shift(LEFT * (S + 0.08) / 2); n15.shift(LEFT * (S + 0.08) / 2)
        grp = VGroup(days, d15)
        self.play(FadeIn(d15, scale=1.6), FadeIn(n15), run_time=0.6)
        chk = Text("still there? get it checked", font=SANS, weight=BOLD, color=CORAL, font_size=50).next_to(grp, DOWN, buff=0.75)
        self.play(FadeIn(chk, shift=UP * 0.15), Indicate(d15, color=CORAL, scale_factor=1.25), run_time=0.9)

        # ---- load: while it loads, check both sides of the tongue ----
        self.at(T["load"] - 0.1)
        self.play(FadeOut(VGroup(grp, nums, n15, chk, two)), run_time=0.35)
        tongue = VMobject(fill_color="#e9a3a0", fill_opacity=1, stroke_color="#c9817e", stroke_width=4)
        tongue.set_points_smoothly([[-1.6, 2.0, 0], [-1.9, 0.6, 0], [-1.7, -0.8, 0], [-1.0, -1.9, 0], [0, -2.3, 0],
                                    [1.0, -1.9, 0], [1.7, -0.8, 0], [1.9, 0.6, 0], [1.6, 2.0, 0], [-1.6, 2.0, 0]])
        tongue.scale(1.25).shift(LEFT * 1.8 + UP * 0.1)
        groove = Line(tongue.get_center() + UP * 1.5, tongue.get_center() + DOWN * 1.2, color="#c9817e", stroke_width=3)
        sideL = ArcBetweenPoints([-1.75, 1.2, 0], [-1.25, -1.6, 0], angle=0.35, color=TEAL, stroke_width=16).scale(1.25, about_point=ORIGIN).shift(LEFT * 1.8 + UP * 0.1)
        sideR = ArcBetweenPoints([1.75, 1.2, 0], [1.25, -1.6, 0], angle=-0.35, color=TEAL, stroke_width=16).scale(1.25, about_point=ORIGIN).shift(LEFT * 1.8 + UP * 0.1)
        self.play(DrawBorderThenFill(tongue), Create(groove), run_time=0.9)
        self.play(Create(sideL), run_time=0.5)
        self.play(Create(sideR), run_time=0.5)
        spin = Arc(radius=0.45, start_angle=0, angle=4.2, color=TEAL, stroke_width=8).move_to(RIGHT * 3.0 + UP * 1.0)
        lab = Text("check both\nsides", font=SERIF, color=INK, font_size=64, line_spacing=0.8).next_to(spin, DOWN, buff=0.5)
        self.play(FadeIn(spin), FadeIn(lab, shift=LEFT * 0.2), run_time=0.5)
        self.play(Rotate(spin, angle=-2 * PI, about_point=spin.get_center()), Indicate(VGroup(sideL, sideR), color=TEAL, scale_factor=1.06), run_time=1.2)

        # ---- send: the group chat ----
        self.at(T["send"] - 0.1)
        self.play(FadeOut(VGroup(tongue, groove, sideL, sideR, spin, lab)), run_time=0.3)
        def bubble(txt, right, color):
            t = Text(txt, font=SANS, color=PAPER if color != "#e4e8e7" else INK, font_size=46)
            b = RoundedRectangle(width=t.width + 0.7, height=t.height + 0.5, corner_radius=0.3, fill_color=color, fill_opacity=1, stroke_width=0)
            g = VGroup(b, t)
            return g.to_edge(RIGHT if right else LEFT, buff=1.0)
        b1 = bubble("GTA tonight?", False, "#e4e8e7").shift(UP * 1.8)
        b2 = bubble("loading...", True, TEAL).shift(UP * 0.6)
        b3 = bubble("check your tongue first", True, TEAL).shift(DOWN * 0.6)
        for b in (b1, b2, b3):
            self.play(FadeIn(b, shift=UP * 0.25, scale=0.9), run_time=0.35)
        self.at(TOTAL - 0.05)
