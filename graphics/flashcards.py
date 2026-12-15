from PIL import Image, ImageDraw, ImageFont
import math

FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REGULAR_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

STYLES = {
    "NEB EXAM": ((35, 90, 165), (225, 240, 255)),
    "IMPORTANT": ((190, 130, 15), (255, 245, 210)),
    "EXAM TIP": ((115, 65, 170), (245, 230, 255)),
    "CORRECT": ((20, 135, 75), (220, 255, 235)),
    "INCORRECT": ((190, 25, 40), (255, 225, 225)),
}


def get_font(size, bold=False):
    path = FONT_PATH if bold else REGULAR_FONT
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def wrap_text(draw, text, font, max_width):
    words = str(text).split()
    lines = []
    current = ""

    for word in words:
        test = current + " " + word if current else word
        if draw.textbbox((0, 0), test, font=font)[2] <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word

    if current:
        lines.append(current)

    return lines


def draw_lines(draw, text, center_x, y, font, fill,
               max_width, spacing=12):
    lines = wrap_text(draw, text, font, max_width)

    for line in lines:
        box = draw.textbbox((0, 0), line, font=font)
        width = box[2] - box[0]
        draw.text(
            (center_x - width // 2, y),
            line,
            font=font,
            fill=fill
        )
        y += box[3] - box[1] + spacing

    return y


def render_flashcard(
    background,
    question,
    answer,
    progress=1.0,
    reveal=0.0,
    label="NEB EXAM",
    center=None
):
    background = background.convert("RGBA")
    width, height = background.size

    if label not in STYLES:
        raise ValueError("Unknown flashcard label: " + label)

    progress = max(0.0, min(1.0, progress))
    reveal = max(0.0, min(1.0, reveal))

    if progress <= 0:
        return background

    accent, pale = STYLES[label]

    if center is None:
        center = (width // 2, height // 2)

    # Animated entrance
    scale = 0.82 + 0.18 * progress
    card_width = int(width * 0.86 * scale)
    card_height = int(height * 0.39 * scale)

    left = center[0] - card_width // 2
    top = center[1] - card_height // 2
    right = left + card_width
    bottom = top + card_height

    layer = Image.new("RGBA", background.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)

    # Soft shadow
    draw.rounded_rectangle(
        (left + 12, top + 16, right + 12, bottom + 16),
        radius=35,
        fill=(0, 0, 0, 65)
    )

    # Main card
    draw.rounded_rectangle(
        (left, top, right, bottom),
        radius=35,
        fill=(250, 252, 255, 255),
        outline=accent + (255,),
        width=7
    )

    # Coloured heading
    header_height = int(card_height * 0.19)
    draw.rounded_rectangle(
        (left, top, right, top + header_height + 25),
        radius=32,
        fill=accent + (255,)
    )
    draw.rectangle(
        (left, top + header_height, right, top + header_height + 20),
        fill=accent + (255,)
    )

    small_font = get_font(max(20, int(card_width * 0.035)))
    heading_box = draw.textbbox((0, 0), label, font=small_font)
    heading_width = heading_box[2] - heading_box[0]

    draw.text(
        (center[0] - heading_width // 2, top + 22),
        label,
        font=small_font,
        fill=(255, 255, 255, 255)
    )

    # Question
    question_font = get_font(max(25, int(card_width * 0.055)), True)
    question_y = top + header_height + 55

    question_bottom = draw_lines(
        draw, question, center[0], question_y,
        question_font, (25, 40, 65, 255),
        int(card_width * 0.82), spacing=15
    )

    # Answer reveal panel
    if reveal > 0:
        panel_top = question_bottom + 25
        available_height = bottom - panel_top - 25
        panel_height = int(max(0, available_height) * reveal)

        if panel_height > 10:
            draw.rounded_rectangle(
                (
                    left + 25,
                    panel_top,
                    right - 25,
                    panel_top + panel_height
                ),
                radius=22,
                fill=pale + (255,)
            )

            if reveal >= 0.25:
                answer_font = get_font(max(22, int(card_width * 0.038)))
                draw_lines(
                    draw, answer, center[0],
                    panel_top + 18,
                    answer_font, (25, 45, 60, 255),
                    int(card_width * 0.75),
                    spacing=10
                )

    background.alpha_composite(layer)
    return background
