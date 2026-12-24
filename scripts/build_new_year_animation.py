"""Generate the New Year's countdown and fireworks for the BUSY Bar."""

from math import cos, sin, tau
from pathlib import Path

from animation_assets import write_anim, write_webp
from PIL import Image, ImageDraw

WIDTH, HEIGHT, FPS = 72, 16, 12
COUNTDOWN_FRAMES = 3 * FPS
FIREWORK_FRAMES = 16
GREETING_FRAMES = 54
NIGHT = (4, 5, 17)
GOLD = (255, 194, 76)
WHITE = (255, 248, 224)
MINT = (66, 234, 198)
PINK = (255, 91, 164)
LAVENDER = (149, 123, 255)
STARS = ((2, 4), (10, 12), (15, 3), (21, 14), (50, 1), (56, 15), (62, 3), (69, 10))

GLYPHS = {
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "A": ("01110", "11011", "11011", "11111", "11011", "11011", "11011"),
    "E": ("11111", "11000", "11000", "11110", "11000", "11000", "11111"),
    "H": ("11011", "11011", "11011", "11111", "11011", "11011", "11011"),
    "N": ("10001", "11001", "11001", "10101", "10011", "10011", "10001"),
    "P": ("11110", "11011", "11011", "11110", "11000", "11000", "11000"),
    "R": ("11110", "11011", "11011", "11110", "11100", "11010", "11001"),
    "W": ("10001", "10001", "10001", "10101", "11111", "11011", "10001"),
    "Y": ("11011", "11011", "01010", "00100", "00100", "00100", "00100"),
}


def draw_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    y: int,
    color: tuple[int, int, int],
    *,
    scale: int = 1,
) -> None:
    x = (WIDTH - (len(text) * 6 - 1) * scale) // 2
    for letter in text:
        if letter != " ":
            for row, bits in enumerate(GLYPHS[letter]):
                for column, bit in enumerate(bits):
                    if bit == "1":
                        left, top = x + column * scale, y + row * scale
                        draw.rectangle((left, top, left + scale - 1, top + scale - 1), fill=color)
        x += 6 * scale


def firework(
    draw: ImageDraw.ImageDraw,
    center: tuple[int, int],
    age: int,
    color: tuple[int, int, int],
    *,
    radius: int,
    spokes: int = 10,
) -> None:
    if not 0 <= age < 15:
        return
    cx, cy = center
    if age < 2:
        draw.point((cx, cy), fill=WHITE)
    distance = max(1.0, radius * (1 - (1 - age / 15) ** 2))
    fade = 1 - age / 16
    spark = tuple(round(channel * fade) for channel in color)
    trail = tuple(channel // 3 for channel in spark)
    for ray in range(spokes):
        angle = tau * (ray + 0.18) / spokes
        dx, dy = cos(angle) * distance, sin(angle) * distance
        fall = age * age / 170
        draw.point((round(cx + dx * 0.67), round(cy + dy * 0.67 + fall)), fill=trail)
        tip = (round(cx + dx), round(cy + dy + fall))
        draw.point(tip, fill=WHITE if age < 8 and (ray + age) % 4 == 0 else spark)


def render_frame(index: int) -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT), NIGHT)
    draw = ImageDraw.Draw(image)
    for star, point in enumerate(STARS):
        color = (70, 85, 137) if (index // 4 + star) % 7 == 0 else (22, 27, 58)
        draw.point(point, fill=color)

    if index < COUNTDOWN_FRAMES:
        digit = 3 - index // FPS
        tick = index % FPS
        draw_text(draw, str(digit), 1, WHITE if tick < 2 else GOLD, scale=2)
        # Mirrored progress bars contract once per count.
        for distance in range(12 - tick):
            draw.point((25 - distance, 8), fill=GOLD)
            draw.point((46 + distance, 8), fill=GOLD)
        if digit == 1 and tick >= 5:
            y = 15 - (tick - 5)
            for x, color in ((12, MINT), (60, PINK)):
                draw.line((x, y, x, min(15, y + 3)), fill=color)
                draw.point((x, y), fill=WHITE)
    elif index < COUNTDOWN_FRAMES + FIREWORK_FRAMES:
        age = index - COUNTDOWN_FRAMES
        firework(draw, (12, 8), age, MINT, radius=12)
        firework(draw, (60, 8), age, PINK, radius=12)
        firework(draw, (36, 7), age - 3, GOLD, radius=15, spokes=14)
    else:
        hold = index - COUNTDOWN_FRAMES - FIREWORK_FRAMES
        firework(draw, (6, 8), hold % 26, MINT, radius=6, spokes=8)
        firework(draw, (65, 8), (hold + 13) % 26, LAVENDER, radius=6, spokes=8)
        draw_text(draw, "HAPPY", 0, WHITE)
        draw_text(draw, "NEW YEAR", 8, GOLD)

    return image


def main() -> None:
    root = Path(__file__).resolve().parents[1] / "src/busybar_home"
    frame_count = COUNTDOWN_FRAMES + FIREWORK_FRAMES + GREETING_FRAMES
    frames = [render_frame(index) for index in range(frame_count)]
    try:
        write_anim(frames, root / "assets/new_year_72x16.anim", fps=FPS)
        write_webp(frames, root / "static/animations/new_year_72x16.webp", fps=FPS)
    finally:
        for frame in frames:
            frame.close()


if __name__ == "__main__":
    main()
