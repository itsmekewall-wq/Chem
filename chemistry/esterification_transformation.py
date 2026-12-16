"""Simplified atom-tracking animation for esterification.

This is an overall atom-accounting illustration, NOT a stepwise mechanism.
It shows the net origin of atoms in water and the ester product.

Render from the repository root:
./venv/bin/manim -ql chemistry/esterification_transformation.py EsterificationTransformation
"""
from manim import *

# Match the approved vertical video style.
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
BLUE = "#55C8E8"


def validate_esterification_structures():
    """Use RDKit to verify the reactant and product molecular connectivity."""
    from rdkit import Chem

    structures = {
        "ethanoic acid": "CC(=O)O",
        "ethanol": "CCO",
        "ethyl ethanoate": "CC(=O)OCC",
        "water": "O",
    }
    for name, smiles in structures.items():
        if Chem.MolFromSmiles(smiles) is None:
            raise ValueError(f"RDKit could not validate {name}: {smiles}")


def label(text, color=CREAM, size=30, weight=BOLD):
    return Text(text, font_size=size, color=color, weight=weight)


class EsterificationTransformation(Scene):
    """Explain simplified net atom tracking without depicting a false mechanism."""

    def construct(self):
        validate_esterification_structures()
        self.camera.background_color = BG

        eyebrow = label("FOLLOW THE ATOMS", CYAN, 23)
        eyebrow.move_to(UP * 4.6)
        title = label("How are products formed?", CREAM, 35)
        title.move_to(UP * 3.85)
        accent = Line(LEFT * 1.25 + UP * 3.3, RIGHT * 1.25 + UP * 3.3,
                      color=GOLD, stroke_width=4)
        self.play(FadeIn(eyebrow, shift=UP * 0.15), Write(title),
                  GrowFromCenter(accent), run_time=1.2)

        # Reactant panel: compact formulas retain the important group structure.
        acid_panel = RoundedRectangle(
            width=6.2, height=1.75, corner_radius=0.16,
            stroke_color="#31516A", stroke_width=2,
            fill_color="#102235", fill_opacity=0.95,
        ).move_to(UP * 2.15)
        acid_name = label("ETHANOIC ACID", GOLD, 19).move_to(UP * 2.65)
        acid_formula = MathTex(
            r"\mathrm{CH_3-C(=O)-}", r"\mathrm{OH}",
            font_size=43, color=CREAM,
        )
        acid_formula[1].set_color(GOLD)
        acid_formula.move_to(UP * 1.85)

        alcohol_panel = RoundedRectangle(
            width=6.2, height=1.75, corner_radius=0.16,
            stroke_color="#31516A", stroke_width=2,
            fill_color="#102235", fill_opacity=0.95,
        ).move_to(DOWN * 0.15)
        alcohol_name = label("ETHANOL", GREEN, 19).move_to(UP * 0.35)
        alcohol_formula = MathTex(
            r"\mathrm{CH_3-CH_2-O-}", r"\mathrm{H}",
            font_size=43, color=CREAM,
        )
        alcohol_formula[1].set_color(CYAN)
        alcohol_formula.move_to(DOWN * 0.45)

        self.play(
            FadeIn(acid_panel), FadeIn(acid_name), Write(acid_formula),
            run_time=1.0,
        )
        self.play(
            FadeIn(alcohol_panel), FadeIn(alcohol_name), Write(alcohol_formula),
            run_time=1.0,
        )

        # Highlight the acid OH and alcohol H for net atom accounting.
        acid_oh_box = SurroundingRectangle(
            acid_formula[1], color=GOLD, buff=0.10, corner_radius=0.08,
            stroke_width=3,
        )
        alcohol_h_box = SurroundingRectangle(
            alcohol_formula[1], color=CYAN, buff=0.10, corner_radius=0.08,
            stroke_width=3,
        )
        acid_caption = label("OH from the acid", GOLD, 22, NORMAL)
        acid_caption.move_to(DOWN * 1.55)
        alcohol_caption = label("H from the alcohol", CYAN, 22, NORMAL)
        alcohol_caption.move_to(DOWN * 2.05)
        self.play(
            Create(acid_oh_box), Create(alcohol_h_box),
            FadeIn(acid_caption), FadeIn(alcohol_caption),
            run_time=0.9,
        )

        # State explicitly that this is overall atom tracking, not the mechanism.
        tracking_note = label("Overall atom tracking — not the stepwise mechanism",
                              MUTED, 18, NORMAL)
        tracking_note.move_to(DOWN * 3.0)
        self.play(FadeIn(tracking_note), run_time=0.6)
        self.wait(1.2)

        # Water receives the acid OH oxygen and an H from the alcohol OH.
        self.play(
            FadeOut(VGroup(
                acid_panel, acid_name, acid_formula, alcohol_panel,
                alcohol_name, alcohol_formula, acid_oh_box, alcohol_h_box,
                acid_caption, alcohol_caption, tracking_note
            )),
            run_time=0.7,
        )
        water_title = label("WATER FORMS", CYAN, 23)
        water_title.move_to(UP * 1.65)
        water = MathTex(r"\mathrm{H_2O}", font_size=82, color=CYAN)
        water.move_to(UP * 0.35)
        water_explain = label("Acid's OH oxygen  +  alcohol's H", MUTED, 23, NORMAL)
        water_explain.move_to(DOWN * 0.85)
        self.play(FadeIn(water_title, shift=UP * 0.2),
                  FadeIn(water, scale=0.7), run_time=1.0)
        self.play(FadeIn(water_explain), run_time=0.7)
        self.wait(1.1)

        # The alcohol oxygen remains in the ester; show the correct product formula.
        self.play(FadeOut(VGroup(water_title, water, water_explain)), run_time=0.6)
        product_title = label("THE ESTER PRODUCT", GREEN, 23)
        product_title.move_to(UP * 1.65)
        product = MathTex(
            r"\mathrm{CH_3-C(=O)-O-CH_2-CH_3}",
            font_size=43, color=GREEN,
        )
        product.move_to(UP * 0.35)
        product_name = label("ETHYL ETHANOATE", GREEN, 24)
        product_name.move_to(DOWN * 0.55)
        water_side = MathTex(r"+\ H_2O", font_size=42, color=CYAN)
        water_side.move_to(DOWN * 1.55)
        reminder = label("The alcohol oxygen stays in the ester",
                         MUTED, 21, NORMAL)
        reminder.move_to(DOWN * 2.65)

        self.play(FadeIn(product_title, shift=UP * 0.2),
                  Write(product), run_time=1.1)
        self.play(FadeIn(product_name), FadeIn(water_side), run_time=0.8)
        self.play(FadeIn(reminder), run_time=0.7)
        self.wait(2)

        self.play(FadeOut(VGroup(
            eyebrow, title, accent, product_title, product,
            product_name, water_side, reminder
        )), run_time=0.9)


if __name__ == "__main__":
    pass
