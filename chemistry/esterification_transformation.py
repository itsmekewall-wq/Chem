"""Same-frame atom-removal and ester-formation animation.

Shows net atom accounting for Fischer esterification, not the detailed
acid-catalysed stepwise mechanism.
"""
from manim import *

config.pixel_width = 720
config.pixel_height = 1280
config.frame_width = 7.5
config.frame_height = 13.333
config.frame_rate = 30

BLACK = "#050505"
GOLD = "#E7C477"
WHITE = "#F4F0E8"
CYAN = "#76D7E8"
MUTED = "#B9B2A5"
GREEN = "#A8D6A0"


def label(text, size=22, color=WHITE):
    return Text(text, font="DejaVu Serif", font_size=size, color=color)


def bond(a, b, color=WHITE, width=3):
    return Line(a, b, color=color, stroke_width=width)


def make_acid():
    """CH3-C(=O)-OH; carbonyl oxygen is vertically above carbon."""
    ch3 = MathTex(r"\mathrm{CH_3}", font_size=43, color=WHITE)
    c = MathTex(r"\mathrm{C}", font_size=43, color=WHITE)
    o = MathTex(r"\mathrm{O}", font_size=39, color=WHITE)
    oh = MathTex(r"\mathrm{OH}", font_size=43, color=GOLD)
    ch3.move_to(LEFT * 2.45 + UP * 0.25)
    c.move_to(LEFT * 1.05 + UP * 0.25)
    o.move_to(LEFT * 1.05 + UP * 1.02)
    oh.move_to(RIGHT * 0.05 + UP * 0.25)
    b1 = bond(ch3.get_right(), c.get_left())
    b2 = bond(c.get_top() + LEFT * 0.055, o.get_bottom() + LEFT * 0.055)
    b3 = bond(c.get_top() + RIGHT * 0.055, o.get_bottom() + RIGHT * 0.055)
    b4 = bond(c.get_right(), oh.get_left())
    atoms = VGroup(ch3, c, o, oh)
    lines = VGroup(b1, b2, b3, b4)
    return atoms, lines, VGroup(ch3, c, o, b1, b2, b3)


def make_ethanol():
    """H-O-CH2-CH3, entering from the right; oxygen stays with ethyl group."""
    h = MathTex(r"\mathrm{H}", font_size=43, color=CYAN)
    oxy = MathTex(r"\mathrm{O}", font_size=43, color=CYAN)
    ch2 = MathTex(r"\mathrm{CH_2}", font_size=43, color=WHITE)
    ch3 = MathTex(r"\mathrm{CH_3}", font_size=43, color=WHITE)
    h.move_to(LEFT * 0.05 + UP * 0.25)
    oxy.move_to(RIGHT * 0.72 + UP * 0.25)
    ch2.move_to(RIGHT * 1.95 + UP * 0.25)
    ch3.move_to(RIGHT * 3.18 + UP * 0.25)
    b1 = bond(h.get_right(), oxy.get_left())
    b2 = bond(oxy.get_right(), ch2.get_left())
    b3 = bond(ch2.get_right(), ch3.get_left())
    atoms = VGroup(h, oxy, ch2, ch3)
    lines = VGroup(b1, b2, b3)
    # The hydrogen leaves; oxygen and ethyl group are retained in the ester.
    retained = VGroup(oxy, ch2, ch3, b2, b3)
    return atoms, lines, retained

class EsterificationTransformation(Scene):
    def construct(self):
        from rdkit import Chem
        for name, smi in {
            "ethanoic acid": "CC(=O)O",
            "ethanol": "CCO",
            "ethyl ethanoate": "CC(=O)OCC",
            "water": "O",
        }.items():
            if Chem.MolFromSmiles(smi) is None:
                raise ValueError(f"Invalid structure: {name}")

        self.camera.background_color = BLACK
        top = label("ESTERIFICATION  •  FOLLOW THE ATOMS", 19, GOLD)
        top.move_to(UP * 5.65)
        heading = label("ETHANOIC ACID  +  HO–CH₂–CH₃", 27, WHITE)
        heading.move_to(UP * 4.55)
        self.play(FadeIn(top), FadeIn(heading), run_time=0.8)

        acid_atoms, acid_bonds, acid_core = make_acid()
        eth_atoms, eth_bonds, eth_core = make_ethanol()

        # Begin outside the frame and slide both reactants into one shared scene.
        acid_group = VGroup(acid_atoms, acid_bonds)
        eth_group = VGroup(eth_atoms, eth_bonds)
        acid_group.shift(LEFT * 3.4)
        eth_group.shift(RIGHT * 3.4)
        acid_name = label("ETHANOIC ACID", 17, GOLD).move_to(LEFT * 1.55 + UP * 1.55)
        ethanol_name = label("ETHANOL  •  HO–CH₂–CH₃", 17, CYAN).move_to(RIGHT * 2.25 + UP * 1.55)
        self.play(
            acid_group.animate.shift(RIGHT * 3.4),
            eth_group.animate.shift(LEFT * 3.4),
            FadeIn(acid_name), FadeIn(ethanol_name),
            run_time=2.0, rate_func=smooth,
        )

        # Box precisely the acid OH and the hydrogen on ethanol.
        oh = acid_atoms[3]
        h = eth_atoms[0]
        oh_box = SurroundingRectangle(oh, color=GOLD, buff=0.12, stroke_width=3)
        h_box = SurroundingRectangle(h, color=CYAN, buff=0.12, stroke_width=3)
        prompt = label("These two parts leave as water", 22, WHITE)
        prompt.move_to(DOWN * 1.25)
        self.play(Create(oh_box), Create(h_box), FadeIn(prompt), run_time=0.8)
        self.play(Indicate(oh, color=GOLD, scale_factor=1.18),
                  Indicate(h, color=CYAN, scale_factor=1.18), run_time=0.8)
        self.wait(0.35)

        # Extract the OH and H; the two highlighted atoms travel together.
        water = MathTex(r"\mathrm{H_2O}", font_size=66, color=CYAN)
        water.move_to(DOWN * 2.55)
        water_label = label("WATER", 17, GOLD).next_to(water, DOWN, buff=0.18)
        self.play(
            oh.animate.move_to(LEFT * 0.72 + DOWN * 2.55).scale(0.88),
            h.animate.move_to(RIGHT * 0.72 + DOWN * 2.55).scale(0.88),
            FadeOut(oh_box), FadeOut(h_box), FadeOut(prompt),
            run_time=1.2, rate_func=smooth,
        )
        self.play(
            Transform(VGroup(oh, h), water),
            FadeIn(water_label),
            run_time=1.0, rate_func=smooth,
        )

        # Keep the remaining acid and alcohol fragments in this same frame.
        self.play(FadeOut(acid_name), FadeOut(ethanol_name), run_time=0.35)
        join_caption = label("THE REMAINING PARTS JOIN", 20, GOLD)
        join_caption.move_to(DOWN * 0.95)
        self.play(FadeIn(join_caption), run_time=0.45)

        # Shift the retained acid and alcohol atoms toward a common product position.
        # The alcohol oxygen approaches the acyl carbon; the new C-O bond is then shown.
        acid_target = acid_core.copy()
        acid_target.move_to(LEFT * 1.25 + UP * 0.75)
        alcohol_target = eth_core.copy()
        alcohol_target.move_to(RIGHT * 1.35 + UP * 0.75)
        self.play(
            Transform(acid_core, acid_target),
            Transform(eth_core, alcohol_target),
            run_time=2.0, rate_func=smooth,
        )

        # Product is displayed as one clear, correctly connected condensed structure.
        # Final ester drawn with a vertical carbonyl C=O bond.
        p_ch3 = MathTex(r"\mathrm{CH_3}", font_size=38, color=WHITE)
        p_c = MathTex(r"\mathrm{C}", font_size=38, color=WHITE)
        p_o_carbonyl = MathTex(r"\mathrm{O}", font_size=36, color=WHITE)
        p_o_ester = MathTex(r"\mathrm{O}", font_size=38, color=CYAN)
        p_ch2 = MathTex(r"\mathrm{CH_2}", font_size=38, color=WHITE)
        p_ch3_end = MathTex(r"\mathrm{CH_3}", font_size=38, color=WHITE)
        p_ch3.move_to(LEFT * 2.55 + UP * 0.65)
        p_c.move_to(LEFT * 1.25 + UP * 0.65)
        p_o_carbonyl.move_to(LEFT * 1.25 + UP * 1.35)
        p_o_ester.move_to(RIGHT * 0.05 + UP * 0.65)
        p_ch2.move_to(RIGHT * 1.15 + UP * 0.65)
        p_ch3_end.move_to(RIGHT * 2.55 + UP * 0.65)
        product_bonds = VGroup(
            bond(p_ch3.get_right(), p_c.get_left()),
            bond(p_c.get_top() + LEFT * 0.05, p_o_carbonyl.get_bottom() + LEFT * 0.05),
            bond(p_c.get_top() + RIGHT * 0.05, p_o_carbonyl.get_bottom() + RIGHT * 0.05),
            bond(p_c.get_right(), p_o_ester.get_left()),
            bond(p_o_ester.get_right(), p_ch2.get_left()),
            bond(p_ch2.get_right(), p_ch3_end.get_left()),
        )
        product = VGroup(p_ch3, p_c, p_o_carbonyl, p_o_ester,
                         p_ch2, p_ch3_end, product_bonds)
        self.play(FadeOut(acid_group), FadeOut(eth_group),
                  FadeOut(join_caption), FadeIn(product), run_time=1.0)
        product_name = label("ETHYL ETHANOATE", 22, GOLD)
        product_name.next_to(product, DOWN, buff=0.55)
        self.play(FadeIn(product_name), run_time=0.5)
        self.play(Indicate(product, color=GREEN, scale_factor=1.06), run_time=0.8)

        note = label("Acid –OH + ethanol H  →  H₂O", 21, WHITE)
        note.move_to(DOWN * 1.55)
        mechanism_note = label("Overall atom tracking — not the stepwise mechanism", 16, MUTED)
        mechanism_note.move_to(DOWN * 2.25)
        self.play(FadeIn(note), FadeIn(mechanism_note), run_time=0.7)
        self.wait(2.0)
