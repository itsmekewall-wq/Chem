"""Animated overall atom tracking for NEB Class 12 esterification.

Reactants fly in simultaneously. The acid –OH group and one H from alcohol
are tracked into water; the remaining fragments join to show the ester.
This is a simplified overall atom-balance animation, not a detailed
step-by-step molecular mechanism. Carbonyl C=O bonds are vertical.
"""
from pathlib import Path
import math
import subprocess
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "esterification_mechanism_preview.mp4"
W, H, FPS, DURATION = 720, 1280, 30, 18
TOTAL = FPS * DURATION

BG = (9, 18, 37)
WHITE = (242, 247, 255)
MUTED = (157, 177, 205)
GOLD = (255, 190, 70)       # acid –OH group
CYAN = (65, 218, 235)       # alcohol O and H
GREEN = (103, 226, 160)
RED = (255, 105, 105)
PANEL = (17, 33, 59)
LINE = (64, 91, 128)


def font(size, bold=False):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


KICKER = font(16, True)
TITLE = font(37, True)
LABEL = font(23, True)
ATOM = font(27, True)
BODY = font(20)
SMALL = font(17)
TINY = font(14, True)


def centered(d, text, y, fnt, color=WHITE, x=W//2):
    b = d.textbbox((0, 0), text, font=fnt)
    d.text((x-(b[2]-b[0])/2, y), text, font=fnt, fill=color)


def atom(d, text, x, y, color=WHITE, fnt=ATOM):
    b = d.textbbox((0, 0), text, font=fnt)
    d.text((x-(b[2]-b[0])/2, y-(b[3]-b[1])/2-3), text, font=fnt, fill=color)


def bond(d, a, b, color=WHITE, width=4):
    d.line((a, b), fill=color, width=width)


def double_vertical(d, x, y1, y2, color=RED, width=3):
    bond(d, (x-width, y1), (x-width, y2), color, 3)
    bond(d, (x+width, y1), (x+width, y2), color, 3)


def rounded(d, box, fill=PANEL, outline=LINE, radius=22, width=3):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def ease(p):
    p = max(0.0, min(1.0, p))
    return 1-(1-p)**3


def mix(a, b, p):
    return int(a + (b-a)*p)


def arrow(d, start, end, color=GREEN, width=5):
    d.line((*start, *end), fill=color, width=width)
    ang = math.atan2(end[1]-start[1], end[0]-start[0])
    size = 15
    p1 = (end[0]-size*math.cos(ang-.55), end[1]-size*math.sin(ang-.55))
    p2 = (end[0]-size*math.cos(ang+.55), end[1]-size*math.sin(ang+.55))
    d.polygon([end, p1, p2], fill=color)


def header():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    for x in range(36, W, 48):
        for y in range(185, H, 48):
            d.ellipse((x-1, y-1, x+1, y+1), fill=(25, 43, 68))
    centered(d, "NEB CLASS 12 CHEMISTRY", 25, KICKER, CYAN)
    centered(d, "ESTERIFICATION", 67, TITLE)
    d.line((42, 132, W-42, 132), fill=LINE, width=2)
    return im, d


def draw_acid(d, cx, cy, s=.68, box_oh=True, color_oh=GOLD):
    # CH3–C(=O)–OH; carbonyl O is vertically above carbonyl C.
    p = lambda x, y: (int(cx+x*s), int(cy+y*s))
    atom(d, "CH₃", *p(-112, 0), WHITE)
    atom(d, "C", *p(0, 0), WHITE)
    bond(d, p(-82, 0), p(-25, 0), WHITE, 3)
    atom(d, "O", *p(0, -76), RED)
    double_vertical(d, int(cx), int(cy-49*s), int(cy-23*s), RED, 2)
    atom(d, "OH", *p(105, 0), color_oh)
    bond(d, p(25, 0), p(72, 0), color_oh, 3)
    if box_oh:
        x, y = p(105, 0)
        r = int(37*s)
        d.rounded_rectangle((x-r, y-r, x+r, y+r), radius=9,
                            outline=GOLD, width=3)


def draw_alcohol(d, cx, cy, s=.68, box_h=True, color_h=CYAN):
    # CH3–CH2–O–H
    p = lambda x, y: (int(cx+x*s), int(cy+y*s))
    atom(d, "CH₃", *p(-125, 0), WHITE)
    atom(d, "CH₂", *p(-35, 0), WHITE)
    atom(d, "O", *p(58, 0), CYAN)
    atom(d, "H", *p(133, 0), color_h)
    bond(d, p(-94, 0), p(-67, 0), WHITE, 3)
    bond(d, p(-2, 0), p(25, 0), CYAN, 3)
    bond(d, p(83, 0), p(103, 0), color_h, 3)
    if box_h:
        x, y = p(133, 0)
        r = int(34*s)
        d.rounded_rectangle((x-r, y-r, x+r, y+r), radius=9,
                            outline=CYAN, width=3)


def draw_acyl(d, cx, cy, s=.67):
    # Acid fragment left after its OH group is removed: CH3–C(=O)–
    p = lambda x, y: (int(cx+x*s), int(cy+y*s))
    atom(d, "CH₃", *p(-75, 0), WHITE)
    atom(d, "C", *p(20, 0), WHITE)
    bond(d, p(-48, 0), p(-5, 0), WHITE, 3)
    atom(d, "O", *p(20, -72), RED)
    double_vertical(d, int(cx+20*s), int(cy-47*s), int(cy-22*s), RED, 2)
    bond(d, p(45, 0), p(85, 0), GREEN, 3)


def draw_ethoxy(d, cx, cy, s=.67):
    # Alcohol fragment retained in ester: –O–CH2–CH3
    p = lambda x, y: (int(cx+x*s), int(cy+y*s))
    atom(d, "O", *p(-95, 0), CYAN)
    atom(d, "CH₂", *p(0, 0), WHITE)
    atom(d, "CH₃", *p(105, 0), WHITE)
    bond(d, p(-70, 0), p(-40, 0), CYAN, 3)
    bond(d, p(37, 0), p(70, 0), WHITE, 3)


def draw_ester(d, cx, cy, s=.61):
    # CH3–C(=O)–O–CH2–CH3
    p = lambda x, y: (int(cx+x*s), int(cy+y*s))
    atom(d, "CH₃", *p(-190, 0), WHITE)
    atom(d, "C", *p(-90, 0), WHITE)
    atom(d, "O", *p(-90, -72), RED)
    atom(d, "O", *p(10, 0), CYAN)
    atom(d, "CH₂", *p(105, 0), WHITE)
    atom(d, "CH₃", *p(205, 0), WHITE)
    bond(d, p(-160, 0), p(-120, 0), WHITE, 3)
    double_vertical(d, int(cx-90*s), int(cy-47*s), int(cy-22*s), RED, 2)
    bond(d, p(-65, 0), p(-20, 0), CYAN, 3)
    bond(d, p(42, 0), p(67, 0), WHITE, 3)
    bond(d, p(140, 0), p(170, 0), WHITE, 3)


def draw_water(d, cx, cy, s=1.0):
    atom(d, "H", int(cx-52*s), cy, CYAN)
    atom(d, "O", cx, cy, GOLD)
    atom(d, "H", int(cx+52*s), cy, CYAN)
    bond(d, (int(cx-35*s), cy), (int(cx-18*s), cy), CYAN, 3)
    bond(d, (int(cx+18*s), cy), (int(cx+35*s), cy), CYAN, 3)


def reactant_stage(d, p):
    # Both molecules fly in at the same time from opposite sides.
    acid_x = mix(-120, 185, p)
    alcohol_x = mix(840, 535, p)
    centered(d, "REACTANTS", 185, LABEL, WHITE)
    rounded(d, (28, 265, 350, 590), fill=PANEL, outline=GOLD)
    rounded(d, (370, 265, 692, 590), fill=PANEL, outline=CYAN)
    draw_acid(d, acid_x, 430, .68, box_oh=True)
    draw_alcohol(d, alcohol_x, 430, .68, box_h=True)
    centered(d, "ETHANOIC ACID", 525, SMALL, GOLD, x=189)
    centered(d, "ETHANOL", 525, SMALL, CYAN, x=531)
    centered(d, "+", 635, TITLE, MUTED)
    centered(d, "Both reactants enter together.", 690, BODY, MUTED)


def frame_at(t):
    t = max(0.0, min(float(t), DURATION-0.001))
    im, d = header()

    if t < 4.2:
        reactant_stage(d, ease(t/1.7))

    elif t < 8.4:
        p = ease((t-4.2)/1.3)
        centered(d, "TRACK THE REMOVED GROUPS", 180, LABEL, WHITE)
        # Reactants remain together at the top; –OH and H are boxed.
        rounded(d, (28, 245, 350, 505), fill=PANEL, outline=GOLD)
        rounded(d, (370, 245, 692, 505), fill=PANEL, outline=CYAN)
        draw_acid(d, 185, 365, .62, box_oh=True)
        draw_alcohol(d, 535, 365, .62, box_h=True)
        centered(d, "ACID –OH", 455, SMALL, GOLD, x=189)
        centered(d, "ALCOHOL H", 455, SMALL, CYAN, x=531)
        # The highlighted pieces travel to a separate water-product card.
        rounded(d, (90, 650, 630, 1005), fill=(22, 48, 48), outline=GREEN)
        centered(d, "WATER FORMS ON PRODUCT SIDE", 690, SMALL, GREEN)
        oh_x = mix(185, 310, p)
        h_x = mix(535, 410, p)
        atom(d, "OH", oh_x, 820, GOLD, font(43, True))
        atom(d, "H", h_x, 820, CYAN, font(43, True))
        if p > .35:
            arrow(d, (350, 865), (350, 925), GREEN, 4)
        if p > .72:
            draw_water(d, 360, 950, .72)
        centered(d, "acid –OH  +  H from alcohol", 1060, BODY, WHITE)

    elif t < 13.2:
        p = ease((t-8.4)/1.7)
        centered(d, "THE REMAINING PARTS JOIN", 180, LABEL, GREEN)
        # Water remains visible as a formed product while fragments combine.
        rounded(d, (35, 245, 685, 430), fill=(22, 48, 48), outline=GREEN)
        centered(d, "WATER", 265, SMALL, GREEN)
        draw_water(d, 360, 355, .72)
        rounded(d, (28, 520, 350, 900), fill=PANEL, outline=GOLD)
        rounded(d, (370, 520, 692, 900), fill=PANEL, outline=CYAN)
        # Fragments fly from their reactant positions towards a central bond.
        acyl_x = mix(150, 290, p)
        ethoxy_x = mix(570, 430, p)
        draw_acyl(d, acyl_x, 690, .72)
        draw_ethoxy(d, ethoxy_x, 690, .72)
        centered(d, "ACID PART", 820, SMALL, GOLD, x=189)
        centered(d, "ALCOHOL PART", 820, SMALL, CYAN, x=531)
        if p > .45:
            arrow(d, (360, 930), (360, 995), GREEN, 4)
            rounded(d, (35, 1010, 685, 1150), fill=(22, 58, 52), outline=GREEN)
            draw_ester(d, 360, 1090, .48)
        centered(d, "Alcohol oxygen is retained in the ester.", 1160, TINY, CYAN)

    else:
        centered(d, "PRODUCTS FORMED", 180, LABEL, GREEN)
        rounded(d, (35, 260, 685, 635), fill=(22, 58, 52), outline=GREEN)
        centered(d, "ESTER: ETHYL ETHANOATE", 300, LABEL, GREEN)
        draw_ester(d, 360, 465, .68)
        rounded(d, (110, 720, 610, 970), fill=(43, 39, 31), outline=GOLD)
        centered(d, "WATER", 755, LABEL, GOLD)
        draw_water(d, 360, 860, 1.0)
        centered(d, "Overall reaction", 1030, SMALL, MUTED)
        centered(d, "CH₃COOH + C₂H₅OH", 1065, LABEL, WHITE)
        centered(d, "⇌", 1100, TITLE, CYAN)
        centered(d, "CH₃COOC₂H₅ + H₂O", 1140, LABEL, GREEN)

    progress = min(1.0, t/DURATION)
    d.rounded_rectangle((55, 1200, W-55, 1212), radius=6, fill=(42, 59, 83))
    d.rounded_rectangle((55, 1200, 55+int((W-110)*progress), 1212),
                        radius=6, fill=CYAN)
    centered(d, "SIMPLIFIED OVERALL ATOM TRACKING", 1220, TINY, MUTED)
    return im


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-an", "-c:v", "libx264", "-preset", "ultrafast",
        "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(OUT),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for i in range(TOTAL):
            proc.stdin.write(frame_at(i/FPS).tobytes())
            if i % FPS == 0:
                print(f"Rendering {i//FPS+1}/{DURATION} seconds", flush=True)
        proc.stdin.close()
        code = proc.wait()
        if code:
            raise RuntimeError(f"FFmpeg exited with code {code}")
    except Exception:
        if proc.stdin and not proc.stdin.closed:
            proc.stdin.close()
        proc.wait()
        raise
    print(f"Preview saved: {OUT}")


if __name__ == "__main__":
    main()
