"""Polished overall atom-tracking visual for Fischer esterification.

Important: this illustrates net atom accounting, NOT the stepwise mechanism.
Render:
./venv/bin/manim -ql chemistry/esterification_transformation.py EsterificationTransformation
"""
from manim import *

config.pixel_width = 720
config.pixel_height = 1280
config.frame_width = 7.5
config.frame_height = 13.333
config.frame_rate = 30

BG = "#07111F"
PANEL = "#102235"
PANEL_EDGE = "#29465F"
GOLD = "#F2C66D"
CYAN = "#55D6E8"
GREEN = "#91D6A0"
WHITE = "#F7F4EC"
MUTED = "#B8C7D5"


def validate_esterification_structures():
    from rdkit import Chem
    structures = {
        "ethanoic acid": "CC(=O)O",
        "ethanol": "CCO",
        "ethyl ethanoate": "CC(=O)OCC",
        "water": "O",
    }
    for name, smiles in structures.items():
        if Chem.MolFromSmiles(smiles) is None:
            raise ValueError(f"Invalid {name} structure: {smiles}")


def txt(s, size=26, color=WHITE, weight=NORMAL):
    return Text(s, font_size=size, color=color, weight=weight)


def panel(width=6.25, height=1.8):
    return RoundedRectangle(
        width=width, height=height, corner_radius=0.18,
        stroke_color=PANEL_EDGE, stroke_width=2,
        fill_color=PANEL, fill_opacity=1,
    )


class EsterificationTransformation(Scene):
    """A cinematic, student-friendly explanation of net atom accounting."""

    def construct(self):
        validate_esterification_structures()
        self.camera.background_color = BG

        # Persistent visual identity.
        top_line = Line(LEFT * 3.0 + UP * 5.65, RIGHT * 3.0 + UP * 5.65,
                        color=GOLD, stroke_width=2, stroke_opacity=0.8)
        kicker = txt("ESTERIFICATION  /  ATOM TRACKING", 19, CYAN, BOLD)
        kicker.move_to(UP * 5.15)
        self.play(Create(top_line), FadeIn(kicker, shift=UP * 0.15), run_time=0.8)

        # Scene 1 — large, readable reactants.
        heading = txt("Where do the atoms go?", 38, WHITE, BOLD).move_to(UP * 4.25)
        acid_card = panel().move_to(UP * 2.15)
        alcohol_card = panel().move_to(DOWN * 0.15)

        acid_label = txt("1  ETHANOIC ACID", 20, GOLD, BOLD).move_to(UP * 2.72)
        acid = MathTex(r"\mathrm{CH_3-C(=O)-}", r"\mathrm{OH}", font_size=43)
        acid[0].set_color(WHITE)
        acid[1].set_color(GOLD)
        acid.move_to(UP * 1.92)

        alcohol_label = txt("2  ETHANOL", 20, GREEN, BOLD).move_to(UP * 0.42)
        alcohol = MathTex(r"\mathrm{CH_3-CH_2-O-}", r"\mathrm{H}", font_size=43)
        alcohol[0].set_color(WHITE)
        alcohol[1].set_color(CYAN)
        alcohol.move_to(DOWN * 0.35)

        self.play(FadeIn(heading, shift=UP * 0.2), run_time=0.5)
        self.play(FadeIn(acid_card), FadeIn(acid_label),
                  Write(acid), run_time=1.1)
        self.play(FadeIn(alcohol_card), FadeIn(alcohol_label),
                  Write(alcohol), run_time=1.1)

        # Focus on the net pieces that make water.
        acid_box = SurroundingRectangle(acid[1], color=GOLD, buff=0.12,
                                        corner_radius=0.08, stroke_width=4)
        h_box = SurroundingRectangle(alcohol[1], color=CYAN, buff=0.12,
                                     corner_radius=0.08, stroke_width=4)
        focus = txt("Watch these highlighted parts", 23, WHITE, BOLD)
        focus.move_to(DOWN * 1.72)
        self.play(Create(acid_box), Create(h_box), FadeIn(focus), run_time=0.8)
        self.play(Indicate(acid[1], color=GOLD, scale_factor=1.12),
                  Indicate(alcohol[1], color=CYAN, scale_factor=1.18),
                  run_time=1.0)
        self.wait(0.6)

        # Scene 2 — show water as net atom accounting, without claiming a mechanism.
        note = txt("OVERALL ATOM ACCOUNTING  •  NOT THE STEPWISE MECHANISM",
                   16, MUTED, BOLD).move_to(DOWN * 3.05)
        self.play(FadeIn(note), run_time=0.4)
        acid_piece = acid[1].copy().scale(0.9)
        alcohol_piece = alcohol[1].copy().scale(0.9)
        acid_piece.move_to(LEFT * 1.35 + DOWN * 0.15)
        alcohol_piece.move_to(RIGHT * 1.35 + DOWN * 0.15)
        self.play(
            FadeOut(VGroup(heading, acid_card, alcohol_card, acid_label,
                           alcohol_label, acid, alcohol, acid_box, h_box, focus)),
            FadeIn(acid_piece, shift=DOWN * 0.2),
            FadeIn(alcohol_piece, shift=DOWN * 0.2),
            run_time=0.9,
        )
        plus = txt("+", 38, WHITE, BOLD).move_to(DOWN * 0.15)
        acid_piece_label = txt("acid –OH", 18, GOLD, BOLD).move_to(LEFT * 1.35 + DOWN * 0.8)
        alcohol_piece_label = txt("ethanol H", 18, CYAN, BOLD).move_to(RIGHT * 1.35 + DOWN * 0.8)
        self.play(FadeIn(plus, scale=0.7), FadeIn(acid_piece_label),
                  FadeIn(alcohol_piece_label), run_time=0.45)
        water_card = panel(5.6, 2.2).move_to(UP * 1.65)
        water_heading = txt("THESE NET ATOMS FORM WATER", 20, CYAN, BOLD)
        water_heading.move_to(UP * 2.25)
        water = MathTex(r"\mathrm{H_2O}", font_size=76, color=CYAN)
        water.move_to(UP * 1.35)
        explanation = txt("Acid's –OH  +  one H from ethanol", 23, WHITE)
        explanation.move_to(UP * 0.25)
        self.play(FadeIn(water_card), FadeIn(water_heading),
                  FadeIn(water, scale=0.65), run_time=1.0)
        self.play(FadeIn(explanation), run_time=0.6)
        self.play(Flash(water, color=CYAN, flash_radius=0.8), run_time=0.8)
        self.wait(1.0)

        # Scene 3 — make the ester product prominent; alcohol oxygen is retained.
        self.play(FadeOut(VGroup(
            acid_piece, alcohol_piece, acid_piece_label, alcohol_piece_label,
            plus, note, water_card, water_heading, water, explanation
        )), run_time=0.7)

        product_card = panel(6.3, 2.8).move_to(UP * 1.25)
        product_heading = txt("THE ESTER PRODUCT", 21, GREEN, BOLD)
        product_heading.move_to(UP * 2.15)
        product = MathTex(
            r"\mathrm{CH_3-C(=O)-O-}",
            r"\mathrm{CH_2-CH_3}",
            font_size=39,
        )
        product[0].set_color(WHITE)
        product[1].set_color(GREEN)
        product.move_to(UP * 1.15)
        product_name = txt("ETHYL ETHANOATE", 25, GREEN, BOLD)
        product_name.move_to(UP * 0.15)
        oxygen_note = txt("The oxygen from ethanol stays in the ester.", 21, WHITE)
        oxygen_note.move_to(DOWN * 0.15)

        self.play(FadeIn(product_card), FadeIn(product_heading),
                  Write(product), run_time=1.2)
        self.play(FadeIn(product_name), FadeIn(oxygen_note), run_time=0.7)
        self.play(Indicate(product[0], color=GOLD),
                  Indicate(product[1], color=GREEN), run_time=0.9)

        # Scene 4 — clean exam-ready equation and takeaway.
        self.play(FadeOut(VGroup(
            product_card, product_heading, product, product_name, oxygen_note
        )), run_time=0.7)
        final_title = txt("THE OVERALL REACTION", 22, GOLD, BOLD)
        final_title.move_to(UP * 3.1)
        equation = MathTex(
            r"\mathrm{CH_3COOH + C_2H_5OH}",
            r"\rightleftharpoons",
            r"\mathrm{CH_3COOC_2H_5 + H_2O}",
            font_size=29,
        )
        equation[0].set_color(WHITE)
        equation[1].set_color(GOLD)
        equation[2].set_color(GREEN)
        equation.move_to(UP * 1.85)
        conditions = txt("Conc. H₂SO₄  •  Heat", 24, CYAN, BOLD)
        conditions.move_to(UP * 0.85)
        exam_card = panel(6.1, 2.35).move_to(DOWN * 1.25)
        exam_label = txt("NEB EXAM TAKEAWAY", 20, GOLD, BOLD)
        exam_label.move_to(DOWN * 0.55)
        exam_line1 = txt("Acid –OH + alcohol H → H₂O", 23, WHITE)
        exam_line1.move_to(DOWN * 1.2)
        exam_line2 = txt("Alcohol oxygen remains in the ester.", 21, WHITE)
        exam_line2.move_to(DOWN * 1.85)
        footer = txt("This is atom tracking, not the detailed mechanism.", 17, MUTED)
        footer.move_to(DOWN * 3.05)

        self.play(FadeIn(final_title), Write(equation), run_time=1.2)
        self.play(FadeIn(conditions), run_time=0.5)
        self.play(FadeIn(exam_card), FadeIn(exam_label),
                  FadeIn(exam_line1), FadeIn(exam_line2), run_time=0.9)
        self.play(FadeIn(footer), run_time=0.5)
        self.wait(2.5)
        self.play(FadeOut(VGroup(
            top_line, kicker, final_title, equation, conditions,
            exam_card, exam_label, exam_line1, exam_line2, footer
        )), run_time=0.8)


if __name__ == "__main__":
    pass
