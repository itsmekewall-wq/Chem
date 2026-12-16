"""First teaching scene: introduce the two esterification reactants.

Render from the repository root:
./venv/bin/manim -ql chemistry/esterification_reactants.py EsterificationReactants
"""
from manim import *

# Match the approved portrait opening.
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
RED = "#F06B6B"
BLUE = "#55C8E8"
GREEN = "#8CCB91"


def bond(start, end, color=CREAM, width=4):
    return Line(start, end, color=color, stroke_width=width)


def ethanoic_acid():
    """CH₃—C(=O)—OH; carbonyl double bond is vertical."""
    methyl = Text("CH₃", font_size=39, color=CREAM)
    carbon = Text("C", font_size=39, color=CREAM)
    oxygen = Text("O", font_size=39, color=RED)
    hydroxyl = Text("OH", font_size=39, color=BLUE)

    methyl.move_to(LEFT * 1.65)
    carbon.move_to(ORIGIN)
    oxygen.move_to(UP * 1.05)
    hydroxyl.move_to(RIGHT * 1.65)

    parts = VGroup(
        methyl, carbon, oxygen, hydroxyl,
        bond(methyl.get_right(), carbon.get_left()),
        bond(carbon.get_right(), hydroxyl.get_left()),
        bond(carbon.get_top() + LEFT * 0.065, oxygen.get_bottom() + LEFT * 0.065),
        bond(carbon.get_top() + RIGHT * 0.065, oxygen.get_bottom() + RIGHT * 0.065),
    )
    return parts


def ethanol():
    """CH₃—CH₂—OH; condensed groups with selected explicit bonds."""
    methyl = Text("CH₃", font_size=39, color=CREAM)
    methylene = Text("CH₂", font_size=39, color=CREAM)
    hydroxyl = Text("OH", font_size=39, color=BLUE)

    methyl.move_to(LEFT * 1.55)
    methylene.move_to(ORIGIN)
    hydroxyl.move_to(RIGHT * 1.55)

    return VGroup(
        methyl, methylene, hydroxyl,
        bond(methyl.get_right(), methylene.get_left()),
        bond(methylene.get_right(), hydroxyl.get_left()),
    )


class EsterificationReactants(Scene):
    """Introduce ethanoic acid and ethanol with opposite-direction entrances."""

    def construct(self):
        self.camera.background_color = BG

        eyebrow = Text(
            "FIRST, MEET THE REACTANTS",
            font_size=23, color=CYAN, weight=BOLD,
        ).move_to(UP * 4.55)
        heading = Text(
            "Two molecules take part",
            font_size=34, color=CREAM, weight=BOLD,
        ).move_to(UP * 3.85)
        accent = Line(LEFT * 1.4 + UP * 3.35, RIGHT * 1.4 + UP * 3.35,
                      color=GOLD, stroke_width=4)

        self.play(FadeIn(eyebrow, shift=UP * 0.2), run_time=0.6)
        self.play(Write(heading), GrowFromCenter(accent), run_time=1.0)

        acid_panel = RoundedRectangle(
            width=6.15, height=2.55, corner_radius=0.18,
            stroke_color="#31516A", stroke_width=2,
            fill_color="#102235", fill_opacity=0.92,
        ).move_to(UP * 1.55)
        alcohol_panel = RoundedRectangle(
            width=6.15, height=2.15, corner_radius=0.18,
            stroke_color="#31516A", stroke_width=2,
            fill_color="#102235", fill_opacity=0.92,
        ).move_to(DOWN * 1.75)

        acid_label = Text("ETHANOIC ACID", font_size=22, color=GOLD, weight=BOLD)
        acid_label.move_to(acid_panel.get_top() + DOWN * 0.38)
        acid_formula = ethanoic_acid().move_to(acid_panel.get_center() + DOWN * 0.28)

        alcohol_label = Text("ETHANOL", font_size=22, color=GREEN, weight=BOLD)
        alcohol_label.move_to(alcohol_panel.get_top() + DOWN * 0.38)
        alcohol_formula = ethanol().move_to(alcohol_panel.get_center() + DOWN * 0.35)

        acid_group = VGroup(acid_panel, acid_label, acid_formula)
        alcohol_group = VGroup(alcohol_panel, alcohol_label, alcohol_formula)

        # The reactants enter from opposite sides, then settle into separate panels.
        acid_group.shift(LEFT * 7.5)
        alcohol_group.shift(RIGHT * 7.5)
        self.play(
            FadeIn(acid_panel, shift=RIGHT * 0.25),
            FadeIn(alcohol_panel, shift=LEFT * 0.25),
            run_time=0.55,
        )
        self.play(
            acid_group.animate.shift(RIGHT * 7.5),
            alcohol_group.animate.shift(LEFT * 7.5),
            run_time=1.65,
            rate_func=smooth,
        )

        plus = Text("+", font_size=44, color=GOLD, weight=BOLD).move_to(ORIGIN)
        self.play(
            FadeIn(acid_label, shift=UP * 0.15),
            FadeIn(acid_formula, shift=UP * 0.2),
            FadeIn(alcohol_label, shift=UP * 0.15),
            FadeIn(alcohol_formula, shift=UP * 0.2),
            FadeIn(plus, scale=0.7),
            run_time=0.9,
        )

        note = Text(
            "Carboxylic acid  +  Alcohol",
            font_size=25, color=MUTED,
        ).move_to(DOWN * 3.65)
        self.play(FadeIn(note, shift=UP * 0.15), run_time=0.7)
        self.wait(1.8)
        self.play(
            FadeOut(VGroup(
                eyebrow, heading, accent, acid_group, alcohol_group, plus, note
            )),
            run_time=0.9,
        )


if __name__ == "__main__":
    pass
