"""Simple atom-tracking animation for NEB Class 12 esterification.

This is an overall-reaction teaching model, NOT a step-by-step molecular
mechanism. It avoids implying that esterification is a one-step process.
Run from the repository root:
    ./venv/bin/python chemistry/esterification_mechanism_preview.py
"""
from pathlib import Path
import math
import subprocess

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "esterification_mechanism_preview.mp4"
W, H, FPS = 720, 1280, 30
DURATION = 18
TOTAL = FPS * DURATION

BG = (9, 18, 37)
WHITE = (242, 247, 255)
MUTED = (157, 177, 205)
GOLD = (255, 190, 70)       # carboxylic-acid –OH oxygen/group
CYAN = (65, 218, 235)       # alcohol hydrogen / alcohol oxygen
GREEN = (103, 226, 160)
RED = (255, 105, 105)
PANEL = (17, 33, 59)
LINE = (64, 91, 128)


def font(size, bold=False):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


F_KICKER = font(17, True)
F_TITLE = font(38, True)
F_LABEL = font(24, True)
F_FORMULA = font(37, True)
F_BODY = font(22)
F_SMALL = font(19)
F_TINY = font(16, True)


def text_width(draw, text, fnt):
    return draw.textbbox((0, 0), text, font=fnt)[2]


def centered(draw, text, y, fnt, color=WHITE, x=W // 2):
    box = draw.textbbox((0, 0), text, font=fnt)
    draw.text((x - (box[2] - box[0]) / 2, y), text, font=fnt, fill=color)


def rounded(draw, box, fill=PANEL, outline=LINE, radius=24, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def base():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    for x in range(36, W, 48):
        for y in range(210, H, 48):
            d.ellipse((x-1, y-1, x+1, y+1), fill=(25, 43, 68))
    centered(d, "NEB CLASS 12 CHEMISTRY", 32, F_KICKER, CYAN)
    centered(d, "ESTERIFICATION", 78, F_TITLE)
    d.line((42, 145, W-42, 145), fill=LINE, width=2)
    return im, d


def ease(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1-p) ** 3


def formula(draw, segments, y, center_x=W//2, fnt=F_FORMULA):
    """Draw colored formula segments as one accurately spaced line."""
    widths = [text_width(draw, item[0], fnt) for item in segments]
    total_w = sum(widths)
    x = center_x - total_w / 2
    for (txt, color, highlight), width in zip(segments, widths):
        if highlight:
            draw.rounded_rectangle((int(x-7), y-7, int(x+width+7), y+48),
                                   radius=10, fill=(48, 48, 45),
                                   outline=color, width=3)
        draw.text((int(x), y), txt, font=fnt, fill=color)
        x += width


def molecule_card(draw, y, label, segments, accent, x_shift=0, alpha=1.0):
    # x_shift is used for smooth entry from either side.
    left, right = 62 + int(x_shift), 658 + int(x_shift)
    if right < 35 or left > W-35:
        return
    rounded(draw, (left, y, right, y+205), fill=(17, 33, 59),
            outline=accent, radius=25, width=3)
    centered(draw, label, y+27, F_LABEL, accent, x=W//2+int(x_shift))
    formula(draw, segments, y+105, center_x=W//2+int(x_shift), fnt=F_FORMULA)


def arrow(draw, start, end, color=CYAN, width=5):
    draw.line((*start, *end), fill=color, width=width)
    angle = math.atan2(end[1]-start[1], end[0]-start[0])
    size = 16
    p1 = (end[0]-size*math.cos(angle-0.55), end[1]-size*math.sin(angle-0.55))
    p2 = (end[0]-size*math.cos(angle+0.55), end[1]-size*math.sin(angle+0.55))
    draw.polygon([end, p1, p2], fill=color)


ACID = [("CH₃–C(=O)–", WHITE, False), ("OH", GOLD, True)]
ALCOHOL = [("CH₃–CH₂–O–", WHITE, False), ("H", CYAN, True)]
ACID_REMAINDER = [("CH₃–C(=O)–", WHITE, False)]
ETHOXY = [("–O–CH₂–CH₃", CYAN, True)]
ESTER = [("CH₃–C(=O)–", WHITE, False), ("O", CYAN, True), ("–CH₂–CH₃", WHITE, False)]


def frame_at(t):
    t = max(0.0, min(float(t), DURATION-0.001))
    im, d = base()

    if t < 3.0:
        p = ease(t / 1.1)
        molecule_card(d, 390, "ETHANOIC ACID ENTERS",
                      ACID, GOLD, x_shift=int((1-p)*-700))
        centered(d, "Carboxylic acid", 680, F_BODY, MUTED)
        centered(d, "Watch the highlighted –OH group.", 850, F_SMALL, GOLD)

    elif t < 6.2:
        p = ease((t-3.0) / 1.1)
        molecule_card(d, 275, "ETHANOIC ACID", ACID, GOLD)
        molecule_card(d, 625, "ETHANOL ENTERS",
                      ALCOHOL, CYAN, x_shift=int((1-p)*700))
        centered(d, "The acid and alcohol come together.", 920, F_SMALL, MUTED)

    elif t < 10.0:
        molecule_card(d, 260, "ETHANOIC ACID", ACID, GOLD)
        molecule_card(d, 600, "ETHANOL", ALCOHOL, CYAN)
        centered(d, "These are the parts that form water:", 865, F_BODY)
        # Atom accounting: acid –OH group + H from alcohol –OH.
        rounded(d, (95, 935, 625, 1050), fill=(43, 39, 31), outline=GOLD, radius=22, width=3)
        centered(d, "acid –OH  +  alcohol H", 953, F_LABEL, WHITE)
        centered(d, "→  H₂O", 1010, F_LABEL, GREEN)

    elif t < 14.0:
        p = ease((t-10.0) / 1.2)
        centered(d, "THE REMAINING PARTS JOIN", 205, F_LABEL, GREEN)
        rounded(d, (45, 330, 675, 505), fill=PANEL, outline=GOLD, radius=24, width=3)
        formula(d, ACID_REMAINDER, 395, fnt=F_FORMULA)
        rounded(d, (45, 565, 675, 740), fill=PANEL, outline=CYAN, radius=24, width=3)
        formula(d, ETHOXY, 630, fnt=F_FORMULA)
        arrow(d, (360, 770), (360, 845), GREEN, 5)
        rounded(d, (45, 875, 675, 1050), fill=(22, 58, 52), outline=GREEN, radius=24, width=3)
        formula(d, ESTER, 940, fnt=font(32, True))
        centered(d, "The alcohol oxygen stays in the ester.", 1100, F_SMALL, CYAN)

    else:
        centered(d, "PRODUCTS FORMED", 205, F_LABEL, GREEN)
        rounded(d, (45, 315, 675, 555), fill=(22, 58, 52), outline=GREEN, radius=26, width=3)
        centered(d, "ETHYL ETHANOATE", 355, F_LABEL, GREEN)
        formula(d, ESTER, 430, fnt=font(31, True))
        rounded(d, (125, 640, 595, 815), fill=(43, 39, 31), outline=GOLD, radius=24, width=3)
        centered(d, "WATER", 665, F_LABEL, GOLD)
        centered(d, "H–O–H", 725, F_FORMULA, WHITE)
        centered(d, "Overall reaction", 900, F_SMALL, MUTED)
        centered(d, "CH₃COOH + C₂H₅OH", 950, F_LABEL, WHITE)
        centered(d, "⇌", 1000, F_TITLE, CYAN)
        centered(d, "CH₃COOC₂H₅ + H₂O", 1060, F_LABEL, GREEN)

    # Small progress indicator; all text remains in fixed, separate regions.
    progress = min(1.0, t / DURATION)
    d.rounded_rectangle((55, 1170, W-55, 1182), radius=6, fill=(42, 59, 83))
    d.rounded_rectangle((55, 1170, 55 + int((W-110)*progress), 1182),
                        radius=6, fill=CYAN)
    centered(d, "SIMPLIFIED OVERALL ATOM TRACKING", 1200, F_TINY, MUTED)
    return im


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    command = [
        "ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-an", "-c:v", "libx264", "-preset", "ultrafast",
        "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(OUT),
    ]
    process = subprocess.Popen(command, stdin=subprocess.PIPE)
    try:
        for i in range(TOTAL):
            process.stdin.write(frame_at(i / FPS).tobytes())
            if i % FPS == 0:
                print(f"Rendering {i // FPS + 1}/{DURATION} seconds", flush=True)
        process.stdin.close()
        code = process.wait()
        if code:
            raise RuntimeError(f"FFmpeg exited with code {code}")
    except Exception:
        if process.stdin and not process.stdin.closed:
            process.stdin.close()
        process.wait()
        raise
    print(f"Preview saved: {OUT}")


if __name__ == "__main__":
    main()
