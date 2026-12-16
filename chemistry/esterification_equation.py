"""Animated overall esterification equation for the NEB Class 12 video.

Render from the repository root:
./venv/bin/manim -ql chemistry/esterification_equation.py EsterificationEquation
"""
from manim import *

# Match the approved vertical visual identity.
config.pixel_width = 720
config.pixel_height = 1280
config.frame_width = 7.5
config.frame_height = 13.333
config.frame_rate = 30

BG = "#07111F"
GOLD = "#E5B95C"
CYAN = "#43C7D5"
CREAM = "#F4F1E8"
MUTED = "#B8C7D5"
GREEN = "#8CCB91"
RED = "#F06B6B"


class EsterificationEquation(Scene):
    """Show reactants converting to ester and water under acidic conditions."""

    def construct(self):
        self.camera.background_color = BG

        eyebrow = Text("THE OVERALL REACTION", font_size=23, color=CYAN, weight=BOLD)
        eyebrow.move_to(UP * 4.55)
        title = Text("Esterification", font_size=42, color=CREAM, weight=BOLD)
        title.move_to(UP * 3.75)
        underline = Line(LEFT * 1.1 + UP * 3.2, RIGHT * 1.1 + UP * 3.2,
                         color=GOLD, stroke_width=4)
        self.play(FadeIn(eyebrow, shift=UP * 0.2), run_time=0.6)
        self.play(Write(title), GrowFromCenter(underline), run_time=1.0)

        # Reactants approach from opposite sides and settle on one equation line.
        acid = Text("CH₃COOH", font_size=37, color=CREAM, weight=BOLD)
        alcohol = Text("C₂H₅OH", font_size=37, color=CREAM, weight=BOLD)
        plus = Text("+", font_size=38, color=GOLD)
        reactants = VGroup(acid, plus, alcohol).arrange(RIGHT, buff=0.28)
        reactants.move_to(UP * 1.55)

        acid.move_to(LEFT * 1.0 + UP * 1.55 + LEFT * 4.8)
        alcohol.move_to(RIGHT * 1.0 + UP * 1.55 + RIGHT * 4.8)
        plus.move_to(UP * 1.55)

        self.play(
            FadeIn(acid, shift=RIGHT * 0.7),
            FadeIn(alcohol, shift=LEFT * 0.7),
            run_time=1.25,
        )
        self.play(
            acid.animate.move_to(reactants[0].get_center()),
            alcohol.animate.move_to(reactants[2].get_center()),
            FadeIn(plus, scale=0.7),
            run_time=0.9,
            rate_func=smooth,
        )

        # A reversible reaction arrow with conditions above it.
        arrow = DoubleArrow(
            LEFT * 1.0, RIGHT * 1.0,
            color=GOLD, stroke_width=4, tip_length=0.18,
            buff=0,
        ).move_to(ORIGIN + DOWN * 0.05)
        conditions = Text("Conc. H₂SO₄  •  Heat", font_size=23, color=GOLD)
        conditions.move_to(UP * 0.55)
        self.play(FadeIn(conditions, shift=UP * 0.15), GrowArrow(arrow), run_time=0.9)

        # Products are shown as a clear, separate product line.
        ester = Text("CH₃COOC₂H₅", font_size=35, color=GREEN, weight=BOLD)
        product_plus = Text("+", font_size=38, color=GOLD)
        water = Text("H₂O", font_size=37, color=CYAN, weight=BOLD)
        products = VGroup(ester, product_plus, water).arrange(RIGHT, buff=0.22)
        products.move_to(DOWN * 1.45)

        self.play(
            FadeIn(ester, shift=UP * 0.35),
            FadeIn(product_plus, scale=0.7),
            FadeIn(water, shift=UP * 0.35),
            run_time=1.1,
        )

        product_label = Text("ETHYL ETHANOATE", font_size=19, color=GREEN, weight=BOLD)
        product_label.next_to(ester, DOWN, buff=0.22)
        water_label = Text("WATER", font_size=19, color=CYAN, weight=BOLD)
        water_label.next_to(water, DOWN, buff=0.22)
        self.play(FadeIn(product_label), FadeIn(water_label), run_time=0.6)

        note = Text("The reaction is reversible", font_size=25, color=MUTED)
        note.move_to(DOWN * 3.45)
        self.play(FadeIn(note, shift=UP * 0.15), run_time=0.7)
        self.wait(2)

        self.play(
            FadeOut(VGroup(
                eyebrow, title, underline, acid, alcohol, plus, conditions,
                arrow, ester, product_plus, water, product_label, water_label, note
            )),
            run_time=0.9,
        )


if __name__ == "__main__":
    pass
