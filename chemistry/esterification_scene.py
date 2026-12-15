from PIL import Image, ImageDraw, ImageFont
import subprocess
import config

WIDTH = 1080
HEIGHT = 1920
FPS = 30
DURATION = 8

OUTPUT = config.OUTPUT_DIR
FRAMES = OUTPUT / "esterification_frames"
FRAMES.mkdir(parents=True, exist_ok=True)

VIDEO = OUTPUT / "esterification_flashcard_preview.mp4"

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

try:
    title_font = ImageFont.truetype(BOLD_PATH, 72)
    formula_font = ImageFont.truetype(BOLD_PATH, 40)
    label_font = ImageFont.truetype(FONT_PATH, 32)
except OSError:
    title_font = ImageFont.load_default()
    formula_font = ImageFont.load_default()
    label_font = ImageFont.load_default()


def centered(draw, text, y, font, color):
    box = draw.textbbox((0, 0), text, font=font)
    x = (WIDTH - (box[2] - box[0])) // 2
    draw.text((x, y), text, font=font, fill=color)


def create_frame(number):
    time = number / FPS

    image = Image.new(
        "RGB", (WIDTH, HEIGHT), (12, 20, 40)
    )
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle(
        (55, 55, 1025, 1865),
        radius=35,
        outline=(55, 160, 220),
        width=5
    )

    centered(
        draw, "ESTERIFICATION", 240,
        title_font, (255, 255, 255)
    )

    centered(
        draw, "NEB CLASS 12 CHEMISTRY", 350,
        label_font, (80, 200, 245)
    )

    draw.rounded_rectangle(
        (90, 570, 990, 850),
        radius=25,
        fill=(32, 53, 82)
    )

    centered(
        draw, "CH₃COOH + C₂H₅OH", 640,
        formula_font, (255, 255, 255)
    )

    centered(
        draw, "Ethanoic acid + Ethanol", 750,
        label_font, (180, 210, 235)
    )

    if time >= 1.5:
        centered(
            draw, "Conc. H₂SO₄ + Heat", 950,
            label_font, (255, 205, 100)
        )

    if time >= 2.5:
        centered(
            draw, "<=>", 1080,
            title_font, (70, 210, 245)
        )

    if time >= 4:
        draw.rounded_rectangle(
            (90, 1230, 990, 1500),
            radius=25,
            fill=(25, 76, 66)
        )

        centered(
            draw, "CH₃COOC₂H₅ + H₂O", 1300,
            formula_font, (255, 255, 255)
        )

        centered(
            draw, "Ethyl ethanoate + Water", 1410,
            label_font, (190, 245, 220)
        )

    if time >= 5.5:
        centered(
            draw, "ESTER IS FORMED", 1600,
            label_font, (100, 230, 175)
        )

    if 3.0 <= time < 4.0:
        from graphics.stamp_animation import exam_stamp
        image = exam_stamp(
            image, "IMPORTANT",
            progress=time - 3.0
        )
    if 5.0 <= time < 8.0:
        from graphics.flashcards import render_flashcard
        card_progress = min(1.0, (time - 5.0) / 0.5)
        answer_reveal = max(0.0, min(1.0, (time - 6.0) / 1.0))
        image = render_flashcard(
            image,
            question="What is esterification?",
            answer="The reaction between a carboxylic acid and an alcohol to form an ester and water.",
            progress=card_progress,
            reveal=answer_reveal,
            label="NEB EXAM"
        )
    image.save(FRAMES / f"frame_{number:04d}.png")


def main():
    print("Creating esterification animation...")

    for number in range(FPS * DURATION):
        create_frame(number)

    print("Rendering video with FFmpeg...")

    subprocess.run([
        "ffmpeg", "-y",
        "-framerate", str(FPS),
        "-i", str(FRAMES / "frame_%04d.png"),
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(VIDEO)
    ], check=True)

    print("ESTERIFICATION VIDEO CREATED!")
    print("File:", VIDEO)


if __name__ == "__main__":
    main()
