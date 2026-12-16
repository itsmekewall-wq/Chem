"""Cinematic atom-tracking scene for Fischer esterification.

This scene explains NET atom accounting only. It is not the stepwise
acid-catalysed esterification mechanism.

Render:
./venv/bin/manim -ql chemistry/esterification_transformation.py EsterificationTransformation
"""
from manim import *

# Vertical video composition.
config.pixel_width = 720
config.pixel_height = 1280
config.frame_width = 7.5
config.frame_height = 13.333
config.frame_rate = 30

BLACK = "#050505"
GOLD = "#E7C477"
WHITE = "#F4F0E8"
CYAN = "#76D7E8"
RED = "#D87979"
MUTED = "#B9B2A5"
GREEN = "#A8D6A0"


def serif(text, size=30, color=WHITE, weight=NORMAL):
    return Text(text, font="DejaVu Serif", font_size=size,
                color=color, weight=weight)


def title_rule(title, y=5.15, size=31):
    heading = serif(title, size=size, color=GOLD)
    heading.move_to(UP * y)
    rule = Line(heading.get_left() + DOWN * 0.16,
                heading.get_right() + DOWN * 0.16,
                color=GOLD, stroke_width=1.5)
    return VGroup(heading, rule)


def small_label(text, point, color=MUTED, size=19):
    label = serif(text, size=size, color=color)
    label.move_to(point)
    return label


def vertical_carbonyl(left_text, right_text, tail_text="", font_size=43):
    """Build R-C(=O)-X with oxygen vertically above carbon."""
    left = MathTex(r"\\mathrm{" + left_text + "}", font_size=font_size, color=WHITE)
    carbon = MathTex(r"\\mathrm{C}", font_size=font_size, color=WHITE)
    oxygen = MathTex(r"\\mathrm{O}", font_size=font_size, color=WHITE)
    right = MathTex(r"\\mathrm{" + right_text + "}", font_size=font_size, color=WHITE)
    left.move_to(LEFT * 1.65)
    carbon.move_to(LEFT * 0.25)
    oxygen.move_to(LEFT * 0.25 + UP * 0.72)
    right.move_to(RIGHT * 0.95)
    bond_a = Line(carbon.get_top() + LEFT * 0.075,
                  oxygen.get_bottom() + LEFT * 0.075,
                  color=WHITE, stroke_width=2.2)
    bond_b = Line(carbon.get_top() + RIGHT * 0.075,
                  oxygen.get_bottom() + RIGHT * 0.075,
                  color=WHITE, stroke_width=2.2)
    bond_left = Line(left.get_right(), carbon.get_left(), color=WHITE, stroke_width=2.2)
    bond_right = Line(carbon.get_right(), right.get_left(), color=WHITE, stroke_width=2.2)
    parts = [left, carbon, oxygen, right, bond_a, bond_b, bond_left, bond_right]
    if tail_text:
        tail = MathTex(r"\\mathrm{" + tail_text + "}", font_size=font_size, color=WHITE)
        tail.next_to(right, RIGHT, buff=0.12)
        bond_tail = Line(right.get_right(), tail.get_left(), color=WHITE, stroke_width=2.2)
        parts.extend([tail, bond_tail])
    group = VGroup(*parts)
    return group


def validate_structures():
    from rdkit import Chem
    structures = {
        "ethanoic acid": "CC(=O)O",
        "ethanol": "CCO",
        "ethyl ethanoate": "CC(=O)OCC",
        "water": "O",
    }
    for name, smiles in structures.items():
        if Chem.MolFromSmiles(smiles) is None:
            raise ValueError(f"RDKit rejected {name}: {smiles}")


class EsterificationTransformation(Scene):
    """Minimal, cinematic molecular teaching visual; no information cards."""

    def construct(self):
        validate_structures()
        self.camera.background_color = BLACK

        top_rule = Line(LEFT * 3.15 + UP * 5.85,
                        RIGHT * 3.15 + UP * 5.85,
                        color=GOLD, stroke_width=1.2)
        brand = serif("ORGANIC CHEMISTRY  •  ESTERIFICATION",
                      size=16, color=MUTED)
        brand.move_to(UP * 6.12)
        self.play(Create(top_rule), FadeIn(brand), run_time=0.7)

        heading = title_rule("FOLLOW THE ATOMS", y=4.85, size=30)
        acid_name = small_label("ETHANOIC ACID", UP * 3.65, GOLD, 18)
        acid = vertical_carbonyl("CH_3-", "-OH", font_size=43)
        acid.move_to(UP * 2.65)
        acid_oh = acid[3]
        acid_oh.set_color(GOLD)

        plus = serif("+", size=38, color=MUTED).move_to(UP * 1.65)
        alcohol_name = small_label("ETHANOL", UP * 1.05, CYAN, 18)
        alcohol = MathTex(r"\\mathrm{CH_3-CH_2-O-}", r"\\mathrm{H}",
                          font_size=48)
        alcohol[0].set_color(WHITE)
        alcohol[1].set_color(CYAN)
        alcohol.move_to(UP * 0.25)

        hint = serif("Which parts leave as water?", size=22, color=WHITE)
        hint.move_to(DOWN * 0.95)
        self.play(FadeIn(heading), run_time=0.5)
        self.play(FadeIn(acid_name), Write(acid), run_time=1.0)
        self.play(FadeIn(plus), run_time=0.35)
        self.play(FadeIn(alcohol_name), Write(alcohol), run_time=1.0)
        self.play(FadeIn(hint, shift=UP * 0.12), run_time=0.5)

        acid_mark = Line(acid_oh.get_left() + DOWN * 0.22,
                         acid_oh.get_right() + DOWN * 0.22,
                         color=GOLD, stroke_width=4)
        h_mark = Line(alcohol[1].get_left() + DOWN * 0.22,
                      alcohol[1].get_right() + DOWN * 0.22,
                      color=CYAN, stroke_width=4)
        self.play(Create(acid_mark), Create(h_mark), run_time=0.55)
        self.play(Indicate(acid_oh, color=GOLD, scale_factor=1.12),
                  Indicate(alcohol[1], color=CYAN, scale_factor=1.18),
                  run_time=0.9)
        self.wait(0.5)

        self.play(FadeOut(VGroup(heading, acid_name, acid, plus,
                                 alcohol_name, alcohol, hint,
                                 acid_mark, h_mark)), run_time=0.6)
        net_title = title_rule("OVERALL ATOM ACCOUNTING", y=4.8, size=25)
        disclaimer = serif("NOT THE STEPWISE MECHANISM",
                           size=16, color=RED)
        disclaimer.move_to(UP * 3.95)

        left_piece = MathTex(r"\\mathrm{-OH}", font_size=66, color=GOLD)
        left_piece.move_to(LEFT * 1.45 + UP * 1.65)
        right_piece = MathTex(r"\\mathrm{H}", font_size=66, color=CYAN)
        right_piece.move_to(RIGHT * 1.45 + UP * 1.65)
        plus2 = serif("+", size=40, color=MUTED).move_to(UP * 1.65)
        acid_piece_label = serif("from the acid", size=18, color=GOLD)
        acid_piece_label.move_to(LEFT * 1.45 + UP * 0.85)
        h_piece_label = serif("from ethanol", size=18, color=CYAN)
        h_piece_label.move_to(RIGHT * 1.45 + UP * 0.85)

        arrow = Arrow(UP * 0.15, DOWN * 0.75, color=GOLD,
                      stroke_width=3, max_tip_length_to_length_ratio=0.18)
        water = MathTex(r"\\mathrm{H_2O}", font_size=82, color=CYAN)
        water.move_to(DOWN * 1.65)
        water_caption = serif("WATER", size=20, color=GOLD)
        water_caption.move_to(DOWN * 2.55)

        self.play(FadeIn(net_title), FadeIn(disclaimer), run_time=0.6)
        self.play(FadeIn(left_piece, shift=UP * 0.2),
                  FadeIn(right_piece, shift=UP * 0.2),
                  FadeIn(plus2), run_time=0.7)
        self.play(FadeIn(acid_piece_label), FadeIn(h_piece_label), run_time=0.5)
        self.play(GrowArrow(arrow), run_time=0.5)
        self.play(TransformFromCopy(VGroup(left_piece, right_piece), water),
                  FadeIn(water_caption), run_time=1.0)
        self.play(Indicate(water, color=CYAN, scale_factor=1.1), run_time=0.7)
        self.wait(0.6)

        self.play(FadeOut(VGroup(net_title, disclaimer, left_piece,
                                 right_piece, plus2, acid_piece_label,
                                 h_piece_label, arrow, water, water_caption)),
                  run_time=0.6)

        product_title = title_rule("THE ESTER PRODUCT", y=4.65, size=30)
        product = vertical_carbonyl("CH_3-", "-O", tail_text="-CH_2-CH_3",
                                    font_size=38)
        product.move_to(UP * 2.25)
        product_oxygen = product[3]
        product_oxygen.set_color(CYAN)

        product_name = serif("ETHYL ETHANOATE", size=24, color=GOLD)
        product_name.move_to(UP * 1.2)
        oxygen_note = serif("The oxygen from ethanol stays in the ester.",
                            size=20, color=CYAN)
        oxygen_note.move_to(DOWN * 1.15)
        self.play(FadeIn(product_title), Write(product), run_time=1.0)
        self.play(FadeIn(product_name), run_time=0.45)
        self.play(Indicate(product_oxygen, color=CYAN, scale_factor=1.35),
                  run_time=0.75)
        self.play(FadeIn(oxygen_note, shift=UP * 0.12), run_time=0.5)
        self.wait(0.7)

        self.play(FadeOut(VGroup(product_title, product, product_name,
                                 oxygen_note)), run_time=0.55)
        final_title = title_rule("OVERALL REACTION", y=4.25, size=30)
        equation = MathTex(
            r"\\mathrm{CH_3COOH}", r"+", r"\\mathrm{C_2H_5OH}",
            r"\\rightleftharpoons", r"\\mathrm{CH_3COOC_2H_5}",
            r"+", r"\\mathrm{H_2O}", font_size=32,
        )
        equation[0].set_color(WHITE)
        equation[1].set_color(MUTED)
        equation[2].set_color(WHITE)
        equation[3].set_color(GOLD)
        equation[4].set_color(GREEN)
        equation[5].set_color(MUTED)
        equation[6].set_color(CYAN)
        equation.move_to(UP * 2.2)

        conditions = serif("CONC. H₂SO₄  •  HEAT", size=22, color=GOLD)
        conditions.move_to(UP * 1.15)
        takeaway_line = Line(LEFT * 2.65 + DOWN * 0.05,
                             RIGHT * 2.65 + DOWN * 0.05,
                             color=GOLD, stroke_width=1.3)
        exam_label = serif("NEB EXAM POINT", size=19, color=GOLD)
        exam_label.move_to(DOWN * 0.65)
        exam_text = serif("Acid –OH + ethanol H  →  H₂O",
                          size=22, color=WHITE)
        exam_text.move_to(DOWN * 1.45)
        note = serif("Ethanol oxygen remains in the ester.",
                     size=19, color=CYAN)
        note.move_to(DOWN * 2.2)
        caveat = serif("Atom tracking is not the detailed reaction mechanism.",
                       size=15, color=MUTED)
        caveat.move_to(DOWN * 3.45)

        self.play(FadeIn(final_title), Write(equation), run_time=1.1)
        self.play(FadeIn(conditions), run_time=0.45)
        self.play(Create(takeaway_line), FadeIn(exam_label),
                  FadeIn(exam_text), FadeIn(note), run_time=0.9)
        self.play(FadeIn(caveat), run_time=0.45)
        self.wait(2.0)
        self.play(FadeOut(VGroup(top_rule, brand, final_title, equation,
                                 conditions, takeaway_line, exam_label,
                                 exam_text, note, caveat)), run_time=0.7)


if __name__ == "__main__":
    pass
