"""Simple animated atom tracking for NEB Class 12 esterification.

A simplified representation of the overall atom changes, NOT a detailed
step-by-step mechanism. Carbonyl C=O bonds are drawn vertically.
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
GOLD = (255, 190, 70)       # acid –OH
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


KICKER = font(17, True)
TITLE = font(38, True)
LABEL = font(24, True)
ATOM = font(31, True)
BODY = font(21)
SMALL = font(18)
TINY = font(15, True)


def centered(d, text, y, fnt, color=WHITE, x=W//2):
    b = d.textbbox((0, 0), text, font=fnt)
    d.text((x-(b[2]-b[0])/2, y), text, font=fnt, fill=color)


def atom(d, text, x, y, color=WHITE, fnt=ATOM):
    b = d.textbbox((0, 0), text, font=fnt)
    d.text((x-(b[2]-b[0])/2, y-(b[3]-b[1])/2-3), text, font=fnt, fill=color)


def bond(d, a, b, color=WHITE, width=4):
    d.line((a, b), fill=color, width=width)


def double_vertical(d, x, y1, y2, color=RED):
    bond(d, (x-4, y1), (x-4, y2), color, 4)
    bond(d, (x+4, y1), (x+4, y2), color, 4)


def rounded(d, box, fill=PANEL, outline=LINE, radius=24, width=3):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def ease(p):
    p = max(0.0, min(1.0, p))
    return 1-(1-p)**3


def arrow(d, start, end, color=GREEN, width=5):
    d.line((*start, *end), fill=color, width=width)
    a = math.atan2(end[1]-start[1], end[0]-start[0])
    size = 16
    p1 = (end[0]-size*math.cos(a-.55), end[1]-size*math.sin(a-.55))
    p2 = (end[0]-size*math.cos(a+.55), end[1]-size*math.sin(a+.55))
    d.polygon([end, p1, p2], fill=color)


def header():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    for x in range(36, W, 48):
        for y in range(190, H, 48):
            d.ellipse((x-1, y-1, x+1, y+1), fill=(25, 43, 68))
    centered(d, "NEB CLASS 12 CHEMISTRY", 30, KICKER, CYAN)
    centered(d, "ESTERIFICATION", 76, TITLE)
    d.line((42, 145, W-42, 145), fill=LINE, width=2)
    return im, d


def draw_acid(d, cx, cy, scale=1.0, show_box=True):
    # CH3–C(=O)–OH. Carbonyl O is vertically above carbonyl C.
    s = scale
    p = lambda x, y: (int(cx+x*s), int(cy+y*s))
    atom(d, "CH₃", *p(-112, 0), WHITE)
    atom(d, "C", *p(0, 0), WHITE)
    bond(d, p(-82, 0), p(-25, 0), WHITE, max(2, int(4*s)))
    atom(d, "O", *p(0, -76), RED)
    double_vertical(d, int(cx), int(cy-49*s), int(cy-23*s), RED)
    atom(d, "OH", *p(105, 0), GOLD)
    bond(d, p(25, 0), p(72, 0), GOLD, max(2, int(4*s)))
    if show_box:
        x, y = p(105, 0)
        r = int(42*s)
        d.rounded_rectangle((x-r, y-r, x+r, y+r), radius=12,
                            outline=GOLD, width=3)


def draw_alcohol(d, cx, cy, scale=1.0, box_h=True):
    # CH3–CH2–O–H
    s = scale
    p = lambda x, y: (int(cx+x*s), int(cy+y*s))
    atom(d, "CH₃", *p(-125, 0), WHITE)
    atom(d, "CH₂", *p(-35, 0), WHITE)
    atom(d, "O", *p(58, 0), CYAN)
    atom(d, "H", *p(133, 0), CYAN)
    bond(d, p(-94, 0), p(-67, 0), WHITE, max(2, int(4*s)))
    bond(d, p(-2, 0), p(25, 0), CYAN, max(2, int(4*s)))
    bond(d, p(83, 0), p(103, 0), CYAN, max(2, int(4*s)))
    if box_h:
        x, y = p(133, 0)
        r = int(37*s)
        d.rounded_rectangle((x-r, y-r, x+r, y+r), radius=12,
                            outline=CYAN, width=3)


def draw_acyl(d, cx, cy, scale=1.0):
    # Remaining acid part CH3–C(=O)–
    s = scale
    p = lambda x, y: (int(cx+x*s), int(cy+y*s))
    atom(d, "CH₃", *p(-75, 0), WHITE)
    atom(d, "C", *p(20, 0), WHITE)
    bond(d, p(-48, 0), p(-5, 0), WHITE, max(2, int(4*s)))
    atom(d, "O", *p(20, -72), RED)
    double_vertical(d, int(cx+20*s), int(cy-47*s), int(cy-22*s), RED)
    bond(d, p(45, 0), p(85, 0), GREEN, max(2, int(4*s)))


def draw_ethoxy(d, cx, cy, scale=1.0):
    # Remaining alcohol part –O–CH2–CH3; oxygen is retained in ester.
    s = scale
    p = lambda x, y: (int(cx+x*s), int(cy+y*s))
    atom(d, "O", *p(-95, 0), CYAN)
    atom(d, "CH₂", *p(0, 0), WHITE)
    atom(d, "CH₃", *p(105, 0), WHITE)
    bond(d, p(-70, 0), p(-40, 0), CYAN, max(2, int(4*s)))
    bond(d, p(37, 0), p(70, 0), WHITE, max(2, int(4*s)))


def draw_ester(d, cx, cy, scale=1.0):
    # CH3–C(=O)–O–CH2–CH3
    s = scale
    p = lambda x, y: (int(cx+x*s), int(cy+y*s))
    atom(d, "CH₃", *p(-190, 0), WHITE)
    atom(d, "C", *p(-90, 0), WHITE)
    atom(d, "O", *p(-90, -72), RED)
    atom(d, "O", *p(10, 0), CYAN)
    atom(d, "CH₂", *p(105, 0), WHITE)
    atom(d, "CH₃", *p(205, 0), WHITE)
    bond(d, p(-160, 0), p(-120, 0), WHITE, max(2, int(4*s)))
    double_vertical(d, int(cx-90*s), int(cy-47*s), int(cy-22*s), RED)
    bond(d, p(-65, 0), p(-20, 0), CYAN, max(2, int(4*s)))
    bond(d, p(42, 0), p(67, 0), WHITE, max(2, int(4*s)))
    bond(d, p(140, 0), p(170, 0), WHITE, max(2, int(4*s)))


def frame_at(t):
    t = max(0.0, min(float(t), DURATION-0.001))
    im, d = header()

    if t < 3.4:
        p = ease(t/1.25)
        x = int(-260 + p*260)
        centered(d, "CARBOXYLIC ACID", 225, LABEL, GOLD)
        draw_acid(d, 360+x, 510, 1.0)
        centered(d, "Ethanoic acid", 680, BODY, MUTED)

    elif t < 6.8:
        p = ease((t-3.4)/1.25)
        centered(d, "ALCOHOL", 225, LABEL, CYAN)
        draw_alcohol(d, 360+int(260*(1-p)), 510, 1.0)
        centered(d, "Ethanol", 680, BODY, MUTED)

    elif t < 10.8:
        centered(d, "THESE TWO PARTS FORM WATER", 210, LABEL, WHITE)
        rounded(d, (65, 325, 330, 620), fill=(43, 39, 31), outline=GOLD)
        centered(d, "FROM ACID", 355, SMALL, GOLD, x=197)
        atom(d, "OH", 197, 475, GOLD, font(47, True))
        rounded(d, (390, 325, 655, 620), fill=(28, 43, 62), outline=CYAN)
        centered(d, "FROM ALCOHOL", 522, SMALL, CYAN, x=522)
        atom(d, "H", 522, 440, CYAN, font(52, True))
        centered(d, "+", 360, 720, TITLE, MUTED)
        rounded(d, (180, 790, 540, 990), fill=(22, 58, 52), outline=GREEN)
        centered(d, "WATER", 825, LABEL, GREEN)
        centered(d, "H–O–H", 890, TITLE, WHITE)
        centered(d, "Acid –OH + alcohol H → H₂O", 1035, BODY, WHITE)

    elif t < 14.6:
        p = ease((t-10.8)/1.4)
        centered(d, "THE REMAINING PARTS JOIN", 205, LABEL, GREEN)
        # Pieces fly towards the centre from opposite sides.
        left_cx = int(155 + 95*p)
        right_cx = int(565 - 95*p)
        rounded(d, (40, 330, 340, 650), fill=PANEL, outline=GOLD)
        draw_acyl(d, left_cx, 480, .78)
        centered(d, "ACID PART", 590, SMALL, GOLD)
        rounded(d, (380, 330, 680, 650), fill=PANEL, outline=CYAN)
        draw_ethoxy(d, right_cx, 480, .78)
        centered(d, "ALCOHOL PART", 590, SMALL, CYAN)
        if p > .45:
            arrow(d, (360, 720), (360, 805), GREEN, 5)
            rounded(d, (45, 850, 675, 1085), fill=(22, 58, 52), outline=GREEN)
            draw_ester(d, 360, 970, .72)
        centered(d, "The alcohol oxygen stays in the ester.", 1120, SMALL, CYAN)

    else:
        centered(d, "PRODUCTS FORMED", 205, LABEL, GREEN)
        rounded(d, (35, 320, 685, 650), fill=(22, 58, 52), outline=GREEN)
        centered(d, "ETHYL ETHANOATE", 355, LABEL, GREEN)
        draw_ester(d, 360, 485, .78)
        rounded(d, (160, 735, 560, 920), fill=(43, 39, 31), outline=GOLD)
        centered(d, "WATER", 765, LABEL, GOLD)
        centered(d, "H–O–H", 820, TITLE, WHITE)
        centered(d, "Overall reaction", 1000, SMALL, MUTED)
        centered(d, "CH₃COOH + C₂H₅OH", 1040, LABEL, WHITE)
        centered(d, "⇌", 1080, TITLE, CYAN)
        centered(d, "CH₃COOC₂H₅ + H₂O", 1125, LABEL, GREEN)

    progress = min(1.0, t/DURATION)
    d.rounded_rectangle((55, 1170, W-55, 1182), radius=6, fill=(42, 59, 83))
    d.rounded_rectangle((55, 1170, 55+int((W-110)*progress), 1182),
                        radius=6, fill=CYAN)
    centered(d, "SIMPLIFIED OVERALL ATOM TRACKING", 1200, TINY, MUTED)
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
