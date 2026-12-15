from PIL import Image, ImageDraw, ImageFont
import random

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def add_stamp(image, text="IMPORTANT", center=None, color=None):
    image = image.convert("RGBA")
    w, h = image.size

    if center is None:
        center = (w // 2, h // 2)

    if color is None:
        color = (190, 20, 35, 245)

    sw, sh = 760, 210
    layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)

    # Bold double stamp border
    draw.rectangle((7, 7, sw-7, sh-7), outline=color, width=13)
    draw.rectangle((23, 23, sw-23, sh-23), outline=color, width=4)

    # Load a real bold font and automatically fit the text
    font_size = 125
    while font_size > 30:
        font = ImageFont.truetype(FONT_PATH, font_size)
        box = draw.textbbox((0, 0), text, font=font)
        if box[2] - box[0] <= sw - 100:
            break
        font_size -= 2

    draw.text(
        (sw // 2, sh // 2),
        text,
        fill=color,
        font=font,
        anchor="mm",
        stroke_width=1,
        stroke_fill=color
    )

    # Distressed ink texture
    random.seed(12)
    for _ in range(450):
        x = random.randint(8, sw-8)
        y = random.randint(8, sh-8)
        draw.point((x, y), fill=(255, 255, 255, random.randint(40, 130)))

    layer = layer.rotate(-9, expand=True, resample=Image.Resampling.BICUBIC)

    x = center[0] - layer.width // 2
    y = center[1] - layer.height // 2

    image.alpha_composite(layer, (x, y))
    return image
