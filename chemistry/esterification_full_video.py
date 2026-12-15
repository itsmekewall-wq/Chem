"""Render a narration-synchronised NEB Esterification video.

Run from the repository root:
    python chemistry/esterification_full_video.py

Uses the existing Aawazz narration and the project's approved flashcard/stamp
graphics. The original 8-second preview is not modified.
"""
from pathlib import Path
import math
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import config
from graphics.flashcards import render_flashcard
from graphics.stamp_animation import exam_stamp

WIDTH = 1080
HEIGHT = 1920
FPS = 30
AUDIO = ROOT / "audio" / "esterification_nepali_gemini.wav"
OUTPUT = config.OUTPUT_DIR / "esterification_full_video.mp4"
TEMP_VIDEO = config.OUTPUT_DIR / "esterification_full_silent.mp4"

BG = (12, 20, 40)
WHITE = (248, 250, 255)
BLUE = (80, 200, 245)
MUTED = (180, 205, 230)
GOLD = (255, 205, 100)
GREEN = (100, 230, 175)

FONT_REGULAR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def load_font(size, bold=False):
    path = FONT_BOLD if bold else FONT_REGULAR
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def audio_duration():
    if not AUDIO.is_file():
        raise FileNotFoundError(
            f"Narration not found: {AUDIO}\n"
            "Please generate audio/esterification_nepali_gemini.wav first."
        )
    if not shutil.which("ffprobe") or not shutil.which("ffmpeg"):
        raise RuntimeError("FFmpeg and ffprobe must be installed and available in PATH.")
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(AUDIO)],
        check=True, capture_output=True, text=True
    )
    duration = float(result.stdout.strip())
    if duration <= 0:
        raise ValueError("The narration audio has an invalid duration.")
    return duration


def centered(draw, text, y, font, fill):
    box = draw.textbbox((0, 0), text, font=font)
    x = (WIDTH - (box[2] - box[0])) // 2
    draw.text((x, y), text, font=font, fill=fill)


def wrapped_centered(draw, text, y, font, fill, max_width=850, gap=14):
    words = text.split()
    lines = []
    line = ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if draw.textbbox((0, 0), candidate, font=font)[2] <= max_width:
            line = candidate
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)

    for item in lines:
        centered(draw, item, y, font, fill)
        box = draw.textbbox((0, 0), item, font=font)
        y += box[3] - box[1] + gap
    return y


def panel(draw, bounds, fill=(32, 53, 82), outline=(55, 160, 220)):
    draw.rounded_rectangle(bounds, radius=30, fill=fill, outline=outline, width=3)


def draw_hanging_revision_cards(image, local):
    """Drop four NEB revision cards from ropes, one after another."""
    draw = ImageDraw.Draw(image)
    cards = [
        ("DEFINITION", "Acid + Alcohol form Ester + Water", BLUE),
        ("CHEMICAL EQUATION", "CH₃COOH + C₂H₅OH ⇌ CH₃COOC₂H₅ + H₂O", GOLD),
        ("REACTION CONDITIONS", "Concentrated H₂SO₄  •  Heat / Reflux", GREEN),
        ("CATALYST ROLE", "Acid catalyst + helps remove water", (225, 165, 255)),
    ]

    card_w, card_h = 900, 190
    left = (WIDTH - card_w) // 2
    top_positions = [470, 790, 1110, 1430]
    start_times = [0.00, 0.19, 0.38, 0.57]

    for index, (heading, detail, accent) in enumerate(cards):
        start = start_times[index]
        p = max(0.0, min(1.0, (local - start) / 0.22))
        if p <= 0:
            continue

        # Ease-out drop with a small damped settling motion.
        eased = 1 - (1 - p) ** 3
        settle = (math.sin(p * math.pi * 3) * (1 - p) * 12) if p < 1 else 0
        y = int(-card_h - 40 + (top_positions[index] + card_h + 40) * eased + settle)
        center_x = WIDTH // 2
        swing = math.sin(p * math.pi * 2.2) * (1 - p) * 10
        anchor_y = 350
        rope_left = int(left + 115 + swing)
        rope_right = int(left + card_w - 115 + swing)
        card_left = int(left + swing)
        card_right = card_left + card_w

        # Two visible ropes connect the top anchors to the card.
        draw.line((rope_left, anchor_y, card_left + 110, y), fill=(205, 215, 230), width=5)
        draw.line((rope_right, anchor_y, card_right - 110, y), fill=(205, 215, 230), width=5)
        draw.ellipse((rope_left - 7, anchor_y - 7, rope_left + 7, anchor_y + 7),
                     fill=GOLD)
        draw.ellipse((rope_right - 7, anchor_y - 7, rope_right + 7, anchor_y + 7),
                     fill=GOLD)

        draw.rounded_rectangle(
            (card_left, y, card_right, y + card_h),
            radius=28, fill=(29, 48, 75), outline=accent, width=5
        )
        heading_font = load_font(34, True)
        detail_font = load_font(25, True)
        heading_box = draw.textbbox((0, 0), heading, font=heading_font)
        heading_x = center_x - (heading_box[2] - heading_box[0]) // 2
        draw.text((heading_x, y + 28), heading, font=heading_font, fill=accent)

        # Wrap the detail to keep every card readable on a phone screen.
        words = detail.split()
        lines, line = [], ""
        for word in words:
            candidate = f"{line} {word}".strip()
            if draw.textbbox((0, 0), candidate, font=detail_font)[2] <= card_w - 70:
                line = candidate
            else:
                if line:
                    lines.append(line)
                line = word
        if line:
            lines.append(line)
        detail_y = y + 95
        for line_text in lines[:2]:
            box = draw.textbbox((0, 0), line_text, font=detail_font)
            draw.text((center_x - (box[2] - box[0]) // 2, detail_y),
                      line_text, font=detail_font, fill=WHITE)
            detail_y += 38


def make_frame(seconds, duration):
    # Seven scenes follow the narration order. The mechanism window is
    # estimated from the script and can be fine-tuned after reviewing playback.
    boundaries = [0.0, 0.105, 0.205, 0.305, 0.625, 0.765, 0.855, 1.0]
    labels = ["INTRODUCTION", "DEFINITION", "CHEMICAL EQUATION",
              "REACTION MECHANISM", "ROLE OF CONC. H₂SO₄",
              "REVERSIBLE REACTION", "NEB QUICK REVISION"]
    titles = ["ESTERIFICATION", "WHAT IS ESTERIFICATION?",
              "AN IMPORTANT EXAMPLE", "HOW DOES THE REACTION OCCUR?",
              "WHY CONC. H₂SO₄?", "A REVERSIBLE REACTION",
              "REMEMBER THESE 5 POINTS"]
    descriptions = ["NEB CLASS 12 CHEMISTRY", "Carboxylic acid + Alcohol",
                    "Ethanoic acid + Ethanol",
                    "Follow the atoms through the acid-catalysed mechanism",
                    "Two important roles", "Forward and backward",
                    "Definition • Equation • Mechanism • Conditions • Catalyst"]

    progress = max(0.0, min(0.999999, seconds / duration))
    scene = next(i for i in range(7)
                 if boundaries[i] <= progress < boundaries[i + 1])
    local = (progress - boundaries[scene]) / (boundaries[scene + 1] - boundaries[scene])

    if scene == 3:
        # Reuse the user-approved 18-second mechanism animation.
        from chemistry.esterification_mechanism_preview import frame_at as mechanism_frame
        return mechanism_frame(local * 18.0).resize(
            (WIDTH, HEIGHT), Image.Resampling.LANCZOS
        ).convert("RGB")

    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((48, 48, 1032, 1872), radius=42,
                           outline=(55, 160, 220), width=5)
    draw.rounded_rectangle((95, 115, 985, 132), radius=8, fill=(42, 60, 85))
    draw.rounded_rectangle((95, 115, 95 + int(890 * progress), 132),
                           radius=8, fill=BLUE)
    centered(draw, labels[scene], 190, load_font(30, True), BLUE)
    centered(draw, titles[scene], 270, load_font(58, True), WHITE)
    wrapped_centered(draw, descriptions[scene], 385, load_font(32),
                     MUTED, max_width=880)

    if scene in (0, 1):
        panel(draw, (100, 650, 980, 1110))
        centered(draw, "CARBOXYLIC ACID", 755, load_font(42, True), GOLD)
        centered(draw, "+", 845, load_font(54, True), WHITE)
        centered(draw, "ALCOHOL", 930, load_font(42, True), BLUE)
        centered(draw, "ESTER + WATER", 1220, load_font(48, True), GREEN)
        if scene == 1:
            wrapped_centered(draw,
                "Esterification is the reaction of a carboxylic acid with an alcohol to form an ester and water.",
                1450, load_font(28), WHITE, max_width=820, gap=12)
    elif scene == 2:
        panel(draw, (90, 590, 990, 1060))
        centered(draw, "CH₃COOH  +  C₂H₅OH", 700, load_font(45, True), WHITE)
        centered(draw, "Ethanoic acid + Ethanol", 825, load_font(30), MUTED)
        centered(draw, "⇌", 1085, load_font(86, True), BLUE)
        panel(draw, (90, 1190, 990, 1535), fill=(25, 76, 66),
              outline=(70, 170, 125))
        centered(draw, "CH₃COOC₂H₅  +  H₂O", 1290, load_font(43, True), WHITE)
        centered(draw, "Ethyl ethanoate + Water", 1400, load_font(30), (190, 245, 220))
        centered(draw, "CONC. H₂SO₄  •  HEAT / REFLUX", 1630,
                 load_font(28, True), GOLD)
    elif scene == 4:
        panel(draw, (90, 600, 990, 920))
        centered(draw, "1. ACID CATALYST", 690, load_font(42, True), GOLD)
        wrapped_centered(draw, "Speeds up the reaction by providing an acid-catalysed pathway.",
                         790, load_font(29), WHITE, max_width=800)
        panel(draw, (90, 1030, 990, 1390), fill=(25, 76, 66),
              outline=(70, 170, 125))
        centered(draw, "2. REMOVES WATER", 1110, load_font(42, True), GREEN)
        wrapped_centered(draw, "Removing water helps shift the equilibrium towards ester formation.",
                         1210, load_font(29), WHITE, max_width=800)
        image = exam_stamp(image, "IMPORTANT",
                           progress=min(1.0, max(0.0, local * 2.5)),
                           center=(540, 1570))
    elif scene == 5:
        panel(draw, (100, 640, 980, 1370))
        centered(draw, "FORWARD", 790, load_font(48, True), GREEN)
        centered(draw, "Acid + Alcohol → Ester + Water", 900,
                 load_font(30, True), WHITE)
        centered(draw, "⇌", 1050, load_font(90, True), BLUE)
        centered(draw, "BACKWARD", 1170, load_font(48, True), GOLD)
        centered(draw, "Ester + Water → Acid + Alcohol", 1270,
                 load_font(28, True), WHITE)
        wrapped_centered(draw, "Both directions are possible: esterification is reversible.",
                         1510, load_font(30), MUTED, max_width=820)
    else:
        centered(draw, "NEB EXAM QUICK REVISION", 385, load_font(30, True), GOLD)
        draw_hanging_revision_cards(image, local)
        centered(draw, "LET'S MASTER ESTERIFICATION!", 1745,
                 load_font(30, True), GREEN)
    return image.convert("RGB")

def main():
    duration = audio_duration()
    frame_count = math.ceil(duration * FPS)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    print(f"Narration duration: {duration:.2f} seconds")
    print(f"Creating {frame_count} frames at {FPS} FPS...")

    command = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "-",
        "-an", "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "20", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", str(TEMP_VIDEO)
    ]
    process = subprocess.Popen(command, stdin=subprocess.PIPE)
    try:
        for number in range(frame_count):
            timestamp = number / FPS
            frame = make_frame(timestamp, duration)
            process.stdin.write(frame.tobytes())
            if number % FPS == 0:
                print(f"Rendered {timestamp:.0f}/{duration:.0f} seconds")
        process.stdin.close()
        return_code = process.wait()
        if return_code != 0:
            raise subprocess.CalledProcessError(return_code, command)
    except Exception:
        if process.stdin and not process.stdin.closed:
            process.stdin.close()
        process.wait()
        raise

    print("Combining animation with the Nepali narration...")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", str(TEMP_VIDEO), "-i", str(AUDIO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-t", f"{duration:.3f}", "-movflags", "+faststart",
        str(OUTPUT)
    ], check=True)

    TEMP_VIDEO.unlink(missing_ok=True)
    print("SUCCESS: Esterification video created.")
    print(f"Video: {OUTPUT}")
    print(f"Duration: approximately {duration:.2f} seconds")


if __name__ == "__main__":
    main()
