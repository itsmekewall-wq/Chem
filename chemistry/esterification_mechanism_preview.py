"""Portrait preview of the acid-catalysed esterification mechanism.

This is a teaching schematic, not a molecular-dynamics simulation. It uses
Pillow for graphics and FFmpeg for MP4 encoding.
Run from the repository root:
    ./venv/bin/python chemistry/esterification_mechanism_preview.py
"""
from pathlib import Path
import math
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "esterification_mechanism_preview.mp4"
W, H, FPS = 720, 1280, 30
DURATION = 18
TOTAL = FPS * DURATION

BG = (9, 18, 37)
WHITE = (242, 247, 255)
MUTED = (157, 177, 205)
GOLD = (255, 190, 70)       # carboxylic-acid OH / water oxygen trace
CYAN = (65, 218, 235)       # alcohol OH / alcohol-derived hydrogen trace
RED = (255, 105, 105)
GREEN = (103, 226, 160)
PANEL = (17, 33, 59)
LINE = (64, 91, 128)


def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


F_TITLE = font(39, True)
F_HEAD = font(29, True)
F_BODY = font(24)
F_FORMULA = font(31, True)
F_SMALL = font(19)
F_TINY = font(16, True)


def centered(draw, text, y, fnt, fill=WHITE, x=W // 2):
    box = draw.textbbox((0, 0), text, font=fnt)
    draw.text((x - (box[2] - box[0]) / 2, y), text, font=fnt, fill=fill)


def rounded(draw, xy, fill=PANEL, outline=LINE, radius=24, width=2):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def base(frame, title, subtitle=""):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    # restrained decorative chemistry grid
    for x in range(36, W, 48):
        for y in range(120, H, 48):
            d.ellipse((x-1, y-1, x+1, y+1), fill=(25, 43, 68))
    centered(d, "NEB CLASS 12 CHEMISTRY", 35, F_TINY, CYAN)
    centered(d, title, 83, F_TITLE)
    if subtitle:
        centered(d, subtitle, 140, F_SMALL, MUTED)
    d.line((42, 184, W-42, 184), fill=LINE, width=2)
    return im, d


def atom(draw, x, y, label, color=WHITE, r=24):
    draw.ellipse((x-r, y-r, x+r, y+r), fill=(23, 43, 70), outline=color, width=3)
    box = draw.textbbox((0, 0), label, font=F_BODY)
    draw.text((x-(box[2]-box[0])/2, y-(box[3]-box[1])/2-3),
              label, font=F_BODY, fill=color)


def bond(draw, p1, p2, color=WHITE, width=4, double=False):
    x1, y1 = p1
    x2, y2 = p2
    draw.line((x1, y1, x2, y2), fill=color, width=width)
    if double:
        dx, dy = x2-x1, y2-y1
        length = max(1, math.hypot(dx, dy))
        ox, oy = -dy/length*7, dx/length*7
        draw.line((x1+ox, y1+oy, x2+ox, y2+oy), fill=color, width=2)


def pill(draw, xy, text, color, fill=(27, 43, 65)):
    rounded(draw, xy, fill=fill, outline=color, radius=18, width=2)
    x1, y1, x2, y2 = xy
    box = draw.textbbox((0, 0), text, font=F_SMALL)
    draw.text(((x1+x2-(box[2]-box[0]))/2, (y1+y2-(box[3]-box[1]))/2-2),
              text, font=F_SMALL, fill=color)


def arrow(draw, start, end, color=CYAN, width=5):
    draw.line((*start, *end), fill=color, width=width)
    ang = math.atan2(end[1]-start[1], end[0]-start[0])
    size = 17
    p1 = (end[0]-size*math.cos(ang-0.55), end[1]-size*math.sin(ang-0.55))
    p2 = (end[0]-size*math.cos(ang+0.55), end[1]-size*math.sin(ang+0.55))
    draw.polygon([end, p1, p2], fill=color)


def molecule_pair(im, pulse):
    d = ImageDraw.Draw(im)
    # Ethanoic acid: CH3-C(=O)-OH
    centered(d, "ETHANOIC ACID", 235, F_TINY, GOLD, x=205)
    atom(d, 82, 365, "CH₃")
    atom(d, 205, 365, "C")
    bond(d, (106,365), (180,365))
    atom(d, 205, 270, "O", RED)
    bond(d, (205,341), (205,295), RED, double=True)
    atom(d, 328, 365, "OH", GOLD, r=30)
    bond(d, (230,365), (297,365), GOLD)
    # Ethanol: CH3-CH2-O-H
    centered(d, "ETHANOL", 235, F_TINY, CYAN, x=535)
    atom(d, 410, 365, "CH₃")
    atom(d, 520, 365, "CH₂")
    atom(d, 625, 365, "O", CYAN)
    bond(d, (434,365), (495,365))
    bond(d, (545,365), (600,365), CYAN)
    atom(d, 665, 365, "H", CYAN, r=20)
    bond(d, (649,365), (646,365), CYAN)
    # gentle glow rings highlight the two groups
    for radius in (37, 43, 49):
        d.ellipse((328-radius,365-radius,328+radius,365+radius),
                  outline=(GOLD[0], int(GOLD[1]*0.55), 35), width=2)
        d.ellipse((625-radius,365-radius,625+radius,365+radius),
                  outline=(35, int(CYAN[1]*0.55), CYAN[2]), width=2)
    pill(d, (90, 470, 320, 520), "acid –OH group", GOLD)
    pill(d, (420, 470, 660, 520), "alcohol –OH group", CYAN)
    centered(d, "The groups are highlighted for atom tracking.", 565, F_SMALL, MUTED)


def fit_font(draw, text, max_width, preferred, minimum=17, bold=True):
    """Return the largest font that keeps one line inside max_width."""
    for size in range(preferred, minimum - 1, -1):
        candidate = font(size, bold)
        if draw.textlength(text, font=candidate) <= max_width:
            return candidate
    return font(minimum, bold)


def wrap_text(draw, text, fnt, max_width):
    """Wrap text into lines that fit the available width."""
    lines, current = [], ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if current and draw.textlength(trial, font=fnt) > max_width:
            lines.append(current)
            current = word
        else:
            current = trial
    if current:
        lines.append(current)
    return lines


def stage_card(im, number, heading, formula, explanation, accent=CYAN, extra=None, motion=0.0):
    d = ImageDraw.Draw(im)
    panel = (48, 250, W-48, 990)
    rounded(d, panel, fill=PANEL, outline=accent, radius=30, width=3)
    pill(d, (78, 282, 178, 332), f"STEP {number}", accent)

    # Fit long headings and equations rather than allowing them to spill
    # beyond the panel. Equations are wrapped only when shrinking is not enough.
    heading_font = fit_font(d, heading, W-150, 29, 21)
    heading_lines = wrap_text(d, heading, heading_font, W-150)
    heading_y = 365
    for i, line in enumerate(heading_lines[:2]):
        centered(d, line, heading_y + i*38, heading_font, WHITE)

    formula_font = fit_font(d, formula, W-150, 31, 18)
    formula_lines = wrap_text(d, formula, formula_font, W-150)
    formula_y = 470 if len(heading_lines) <= 1 else 450
    for i, line in enumerate(formula_lines[:3]):
        centered(d, line, formula_y + i*42, formula_font, accent)

    # Keep explanatory text within the central content area.
    body_font = font(21)
    body_lines = wrap_text(d, explanation, body_font, W-150)
    body_y = formula_y + max(1, len(formula_lines))*45 + 34
    if body_y > 650:
        body_font = font(19)
        body_lines = wrap_text(d, explanation, body_font, W-150)
        body_y = formula_y + max(1, len(formula_lines))*42 + 24
    for i, line in enumerate(body_lines[:5]):
        centered(d, line, body_y + i*37, body_font, WHITE)

    if number == 2:
        # Simplified teaching schematic: ethanol oxygen approaches carbonyl C.
        atom(d, 310, 805, "C", WHITE, r=23)
        atom(d, 310, 735, "O", RED, r=22)
        bond(d, (310, 780), (310, 760), RED, width=4, double=True)
        donor_x = int(600 - 185 * max(0.0, min(1.0, motion)))
        atom(d, donor_x, 805, "O", CYAN, r=23)
        arrow(d, (donor_x-28, 805), (345, 805), CYAN, width=4)
        arrow(d, (330, 770), (375, 735), GOLD, width=3)
        centered(d, "ethanol O approaches carbonyl C", 855, F_TINY, CYAN)

    if extra:
        extra_font = fit_font(d, extra, W-180, 19, 15, bold=False)
        extra_lines = wrap_text(d, extra, extra_font, W-180)
        extra_y = 925 if number != 2 else 935
        for i, line in enumerate(extra_lines[:2]):
            centered(d, line, extra_y + i*25, extra_font, accent)

def frame_at(t):
    im, d = base(t, "ESTERIFICATION", "How ethanoic acid and ethanol form an ester")
    if t < 3.0:
        molecule_pair(im, t)
        centered(d, "REACTANTS", 665, F_HEAD)
        centered(d, "CH₃COOH  +  CH₃CH₂OH", 730, F_FORMULA)
        centered(d, "Acid catalyst: concentrated H₂SO₄", 825, F_BODY, MUTED)
        centered(d, "Net reaction is reversible.", 900, F_SMALL, GOLD)
    elif t < 5.8:
        stage_card(im, 1, "Activate the carbonyl group",
                   "R–C(=O)–OH  +  H⁺  →  R–C(=OH⁺)–OH",
                   "The acid catalyst protonates the carbonyl oxygen. This makes the carbonyl carbon more susceptible to attack.",
                   GOLD, "H⁺ is a catalyst intermediate — it is regenerated.")
    elif t < 8.7:
        stage_card(im, 2, "Alcohol attacks the carbonyl carbon",
                   "CH₃CH₂–OH  →  carbonyl C",
                   "The ethanol oxygen donates a lone pair to the carbonyl carbon. At the same time, the C=O π electrons shift onto oxygen.",
                   CYAN, "A tetrahedral intermediate is formed.", motion=(t-5.8)/2.9)
    elif t < 11.5:
        stage_card(im, 3, "Proton transfer prepares water to leave",
                   "acid –OH  →  acid –OH₂⁺",
                   "Proton transfers occur within the intermediate. The original acid –OH is converted into –OH₂⁺, a good leaving group.",
                   GOLD, "The alcohol oxygen remains attached to the acyl carbon.")
    elif t < 14.4:
        stage_card(im, 4, "Water leaves; the carbonyl reforms",
                   "tetrahedral intermediate  →  H₂O + protonated ester",
                   "The intermediate collapses, water leaves, and the carbonyl bond reforms. The catalyst-assisted pathway continues.",
                   CYAN, "Water contains the carboxylic-acid –OH oxygen.")
    else:
        stage_card(im, 5, "Regenerate catalyst and form ester",
                   "CH₃COOCH₂CH₃  +  H₂O",
                   "Loss of a proton gives the ester and regenerates H⁺. Overall, the hydrogen from the alcohol –OH is transferred into water.",
                   GREEN, "Ethyl ethanoate is the ester product.")
    # timeline bar
    progress = min(1.0, t / DURATION)
    d.rounded_rectangle((55, 1055, W-55, 1068), radius=7, fill=(42, 59, 83))
    d.rounded_rectangle((55, 1055, 55+(W-110)*progress, 1068), radius=7, fill=CYAN)
    centered(d, "SCHEMATIC MECHANISM • PROTON TRANSFERS ARE SIMPLIFIED", 1100, F_TINY, MUTED)
    centered(d, "NEB REVISION: catalyst is regenerated; reaction is reversible.", 1155, F_SMALL, WHITE)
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
            t = i / FPS
            frame = frame_at(t)
            proc.stdin.write(frame.tobytes())
            if i % FPS == 0:
                print(f"Rendering {i // FPS + 1}/{DURATION} seconds", flush=True)
        proc.stdin.close()
        code = proc.wait()
        if code != 0:
            raise RuntimeError(f"FFmpeg exited with code {code}")
    except Exception:
        if proc.stdin and not proc.stdin.closed:
            proc.stdin.close()
        proc.wait()
        raise
    print(f"Preview saved: {OUT}")


if __name__ == "__main__":
    main()
