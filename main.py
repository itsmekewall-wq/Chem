from PIL import Image, ImageDraw, ImageFont
import subprocess
import config

W, H = 1080, 1920
FPS = 30
DURATION = 5

out = config.OUTPUT_DIR
frames = out / "frames"
frames.mkdir(exist_ok=True)

font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

try:
    title = ImageFont.truetype(font_path, 75)
    text = ImageFont.truetype(font_path, 48)
except OSError:
    title = ImageFont.load_default()
    text = ImageFont.load_default()

for i in range(FPS * DURATION):
    img = Image.new("RGB", (W, H), (12, 20, 40))
    draw = ImageDraw.Draw(img)

    draw.rounded_rectangle(
        (55, 55, 1025, 1865),
        radius=35,
        outline=(50, 180, 230),
        width=5
    )

    draw.text((250, 500), "CHEMISTRY", font=title,
              fill=(255, 255, 255))

    draw.text((300, 630), "NEB CLASS 12", font=text,
              fill=(70, 200, 255))

    draw.text((210, 950), "Chemical Reaction", font=text,
              fill=(255, 255, 255))

    draw.text((180, 1100), "H2 + Cl2 -> 2HCl", font=text,
              fill=(100, 220, 255))

    draw.text((250, 1450), "LEARN CHEMISTRY", font=text,
              fill=(255, 255, 255))

    img.save(frames / f"frame_{i:04d}.png")

print("Frames created. Rendering video...")

subprocess.run([
    "ffmpeg", "-y",
    "-framerate", str(FPS),
    "-i", str(frames / "frame_%04d.png"),
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    str(out / "first_video.mp4")
], check=True)

