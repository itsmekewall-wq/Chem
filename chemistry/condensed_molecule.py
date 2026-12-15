"""Student-friendly condensed molecular diagrams using RDKit validation and Manim.

The first version deliberately uses explicit group labels (CH₃, CH₂, OH)
rather than skeletal notation. RDKit validates the underlying molecule;
Manim draws the selected bonds used in NEB teaching diagrams.
"""
from __future__ import annotations

from manim import *


def validate_smiles(smiles: str) -> None:
    """Raise ValueError if RDKit cannot parse the supplied molecular structure."""
    from rdkit import Chem

    molecule = Chem.MolFromSmiles(smiles)
    if molecule is None:
        raise ValueError(f"RDKit could not parse SMILES: {smiles}")


def bond_line(start, end, color=WHITE, width=4):
    return Line(start, end, color=color, stroke_width=width)


class CondensedMoleculeDemo(Scene):
    """Preview the agreed NEB style: condensed groups plus selected explicit bonds."""

    def construct(self):
        validate_smiles("CC(=O)O")       # Ethanoic acid
        validate_smiles("CCO")           # Ethanol
        validate_smiles("CC(=O)OCC")     # Ethyl ethanoate

        title = Text("NEB Chemistry: Condensed Structural Formula", font_size=30)
        title.to_edge(UP)
        self.play(Write(title))

        acid_title = Text("Ethanoic acid", font_size=26, color=YELLOW)
        acid_title.move_to(UP * 1.35)
        acid = self.ethanoic_acid()
        acid.move_to(ORIGIN + DOWN * 0.1)
        self.play(FadeIn(acid_title), FadeIn(acid))
        self.wait(1)

        alcohol_title = Text("Ethanol", font_size=26, color=GREEN)
        alcohol_title.move_to(DOWN * 1.25)
        alcohol = self.ethanol()
        alcohol.move_to(DOWN * 2.0)
        self.play(FadeIn(alcohol_title), FadeIn(alcohol))
        self.wait(2)

    def ethanoic_acid(self):
        left = Text("CH₃", font_size=44)
        carbon = Text("C", font_size=44)
        oxygen = Text("O", font_size=44, color=RED)
        hydroxyl = Text("OH", font_size=44, color=BLUE)

        left.move_to(LEFT * 2.1)
        carbon.move_to(LEFT * 0.55)
        oxygen.move_to(RIGHT * 0.55 + UP * 0.72)
        hydroxyl.move_to(RIGHT * 2.0)

        single1 = bond_line(left.get_right(), carbon.get_left())
        single2 = bond_line(carbon.get_right(), hydroxyl.get_left())
        double_a = bond_line(carbon.get_top() + RIGHT * 0.08, oxygen.get_bottom() + LEFT * 0.08)
        double_b = bond_line(carbon.get_top() + LEFT * 0.08, oxygen.get_bottom() + RIGHT * 0.08)
        return VGroup(left, carbon, oxygen, hydroxyl, single1, single2, double_a, double_b)

    def ethanol(self):
        methyl = Text("CH₃", font_size=42)
        methylene = Text("CH₂", font_size=42)
        oh = Text("OH", font_size=42, color=BLUE)
        methyl.move_to(LEFT * 2.0)
        methylene.move_to(ORIGIN)
        oh.move_to(RIGHT * 2.0)
        first = bond_line(methyl.get_right(), methylene.get_left())
        second = bond_line(methylene.get_right(), oh.get_left())
        return VGroup(methyl, methylene, oh, first, second)


if __name__ == "__main__":
    # Run with: manim -pql chemistry/condensed_molecule.py CondensedMoleculeDemo
    pass
