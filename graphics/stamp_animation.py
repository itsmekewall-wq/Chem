from PIL import Image
from graphics.stamps import add_stamp
import math


def animated_stamp(background, text="IMPORTANT",
                   progress=1.0, center=None, color=None):

    background = background.convert("RGBA")
    width, height = background.size

    if center is None:
        center = (width // 2, height // 2)

    if color is None:
        color = (190, 20, 35, 245)

    progress = max(0.0, min(1.0, progress))

    if progress <= 0:
        return background

    # Create the approved stamp on a transparent layer
    layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    layer = add_stamp(layer, text, center, color)

    bbox = layer.getbbox()
    if bbox is None:
        return background

    stamp = layer.crop(bbox)

    # Fast entrance with a small overshoot and bounce
    if progress < 0.72:
        t = progress / 0.72
        scale = 0.15 + 0.97 * t
    else:
        t = (progress - 0.72) / 0.28
        scale = 1.12 - 0.12 * t

    new_size = (
        max(1, int(stamp.width * scale)),
        max(1, int(stamp.height * scale))
    )

    stamp = stamp.resize(new_size, Image.Resampling.LANCZOS)

    # Brief impact movement
    if progress < 0.72:
        offset_y = int(35 * (1 - progress / 0.72))
    else:
        offset_y = int(5 * math.sin((progress - 0.72) * math.pi / 0.28)
                       * (1 - progress))

    x = center[0] - stamp.width // 2
    y = center[1] - stamp.height // 2 + offset_y

    background.alpha_composite(stamp, (x, y))

    return background


def exam_stamp(background, stamp_type, progress=1.0, center=None):
    styles = {
        "IMPORTANT": (190, 130, 15, 245),
        "CORRECT": (20, 145, 75, 245),
        "INCORRECT": (190, 20, 35, 245),
    }

    if stamp_type not in styles:
        raise ValueError(
            "Stamp type must be IMPORTANT, CORRECT or INCORRECT"
        )

    return animated_stamp(
        background,
        text=stamp_type,
        progress=progress,
        center=center,
        color=styles[stamp_type]
    )
