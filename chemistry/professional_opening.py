"""Reusable vertical opening scene for NEB Chemistry videos.

Render from the repository root:
./venv/bin/manim -ql chemistry/professional_opening.py EsterificationOpening
"""
from manim import *

# Portrait video composition: 9:16.
config.pixel_width = 720
config.pixel_height = 1280
config.frame_width = 7.5
config.frame_height = 13.333
config.frame_rate = 30


class EsterificationOpening(Scene):
    """Professional dark-theme opening prototype for the Esterification video."""

    def construct(self):
        self.camera.background_color = "#07111F"

        # Subtle background chemistry motif: abstract connected atoms, not a molecule.
        nodes = [
            [-2.65, 3.55, 0], [-1.55, 4.25, 0], [-0.25, 3.55, 0],
            [1.15, 4.25, 0], [2.55, 3.45, 0],
            [-2.25, -3.85, 0], [-0.85, -4.45, 0], [0.65, -3.7, 0],
            [2.25, -4.35, 0],
        ]
        links = VGroup()
        dots = VGroup()
        for i, point in enumerate(nodes):
            dots.add(Dot(point, radius=0.055, color="#39C6D6"))
            if i in (0, 1, 2, 3, 5, 6, 7):
                links.add(Line(point, nodes[i + 1], color="#24445A", stroke_width=2))
        self.play(
            LaggedStart(*[Create(line) for line in links], lag_ratio=0.08),
            LaggedStart(*[FadeIn(dot, scale=0.6) for dot in dots], lag_ratio=0.06),
            run_time=1.8,
        )

        eyebrow = Text(
            "NEB CLASS 12  •  CHEMISTRY",
            font_size=24,
            color="#43C7D5",
            weight=BOLD,
        )
        eyebrow.move_to(UP * 1.35)
        self.play(FadeIn(eyebrow, shift=UP * 0.2), run_time=0.8)

        title = Text(
            "ESTERIFICATION",
            font_size=48,
            color="#F4F1E8",
            weight=BOLD,
        )
        title.move_to(UP * 0.15)
        underline = Line(LEFT * 2.25 + DOWN * 0.62, RIGHT * 2.25 + DOWN * 0.62,
                         color="#E5B95C", stroke_width=5)
        self.play(Write(title), run_time=1.4)
        self.play(GrowFromCenter(underline), run_time=0.55)

        subtitle = Text(
            "How carboxylic acids form esters",
            font_size=25,
            color="#B8C7D5",
        )
        subtitle.move_to(DOWN * 1.15)
        self.play(FadeIn(subtitle, shift=UP * 0.15), run_time=0.9)

        tag = Text(
            "REACTION  •  STRUCTURE  •  EXAM REVISION",
            font_size=17,
            color="#E5B95C",
        )
        tag.move_to(DOWN * 2.0)
        self.play(FadeIn(tag), run_time=0.7)
        self.wait(1.5)

        # Clean transition out, ready for the first teaching scene.
        self.play(
            FadeOut(VGroup(eyebrow, title, underline, subtitle, tag, links, dots)),
            run_time=1.0,
        )
