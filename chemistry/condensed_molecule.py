"""Student-friendly condensed molecular diagrams using RDKit validation and Manim.

Groups such as CH₃, CH₂ and OH stay together. Important bonds are drawn
explicitly, while individual C-H bonds are intentionally omitted.
"""
from __future__ import annotations

from manim import *


def validate_smiles(smiles: str) -> None:
    """Raise ValueError if RDKit cannot parse the supplied molecular structure."""
    from rdkit import Chem

    if Chem.MolFromSmiles(smiles) is None:
        raise ValueError(f"RDKit could not parse SMILES: {smiles}")


def bond_line(start, end, color=WHITE, width=4):
    return Line(start, end, color=color, stroke_width=width)


class CondensedMoleculeDemo(Scene):
    """Preview NEB-style condensed formulas with selected explicit bonds."""

    def construct(self):
        validate_smiles("CC(=O)O")       # Ethanoic acid
        validate_smiles("CCO")           # Ethanol
        validate_smiles("CC(=O)OCC")     # Ethyl ethanoate

        title = Text("NEB Chemistry: Condensed Structural Formula", font_size=30)
        title.to_edge(UP)
        self.play(Write(title))

        acid_title = Text("Ethanoic acid", font_size=28, color=YELLOW)
        acid_title.move_to(UP * 1.45)
        acid = self.ethanoic_acid().move_to(DOWN * 0.15)
        self.play(FadeIn(acid_title), FadeIn(acid))
        self.wait(1.2)

        alcohol_title = Text("Ethanol", font_size=28, color=GREEN)
        alcohol_title.move_to(DOWN * 1.35)
        alcohol = self.ethanol().move_to(DOWN * 2.05)
        self.play(FadeIn(alcohol_title), FadeIn(alcohol))
        self.wait(2)

    def ethanoic_acid(self):
        # Correct arrangement: CH₃—C(=O)—OH, with C=O vertical.
        methyl = Text("CH₃", font_size=44)
        carbon = Text("C", font_size=44)
        oxygen = Text("O", font_size=44, color=RED)
        hydroxyl = Text("OH", font_size=44, color=BLUE)

        methyl.move_to(LEFT * 2.0)
        carbon.move_to(ORIGIN)
        oxygen.move_to(UP * 1.35)
        hydroxyl.move_to(RIGHT * 2.0)

        methyl_bond = bond_line(methyl.get_right(), carbon.get_left())
        hydroxyl_bond = bond_line(carbon.get_right(), hydroxyl.get_left())

        c_top = carbon.get_top()
        o_bottom = oxygen.get_bottom()
        carbonyl_bond_1 = bond_line(c_top + LEFT * 0.075, o_bottom + LEFT * 0.075)
        carbonyl_bond_2 = bond_line(c_top + RIGHT * 0.075, o_bottom + RIGHT * 0.075)

        return VGroup(
            methyl, carbon, oxygen, hydroxyl,
            methyl_bond, hydroxyl_bond, carbonyl_bond_1, carbonyl_bond_2
        )

    def ethanol(self):
        methyl = Text("CH₃", font_size=42)
        methylene = Text("CH₂", font_size=42)
        hydroxyl = Text("OH", font_size=42, color=BLUE)

        methyl.move_to(LEFT * 2.0)
        methylene.move_to(ORIGIN)
        hydroxyl.move_to(RIGHT * 2.0)

        first_bond = bond_line(methyl.get_right(), methylene.get_left())
        second_bond = bond_line(methylene.get_right(), hydroxyl.get_left())
        return VGroup(methyl, methylene, hydroxyl, first_bond, second_bond)


if __name__ == "__main__":
    # Render: ./venv/bin/manim -ql chemistry/condensed_molecule.py CondensedMoleculeDemo
    pass
