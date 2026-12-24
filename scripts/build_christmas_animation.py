"""Generate a 72x16 Christmas scene for the device and dashboard."""

from pathlib import Path

from animation_assets import write_anim, write_webp
from PIL import Image, ImageDraw

WIDTH, HEIGHT, FPS = 72, 16, 12
FLYBY_FRAMES, GREETING_FRAMES = 24, 60
NIGHT = (3, 6, 16)
RED = (255, 61, 71)
GREEN = (74, 240, 126)
WHITE = (255, 251, 239)
GOLD = (255, 195, 81)
PINE = (19, 105, 63)
SNOW = (33, 50, 72)

GLYPHS = {
    "A": ("01110", "11011", "11011", "11111", "11011", "11011", "11011"),
    "C": ("01111", "11000", "11000", "11000", "11000", "11000", "01111"),
    "E": ("11111", "11000", "11000", "11110", "11000", "11000", "11111"),
    "H": ("11011", "11011", "11011", "11111", "11011", "11011", "11011"),
    "I": ("111", "010", "010", "010", "010", "010", "111"),
    "M": ("10001", "11011", "11111", "10101", "10001", "10001", "10001"),
    "R": ("11110", "11011", "11011", "11110", "11100", "11010", "11001"),
    "S": ("01111", "11000", "11000", "01110", "00011", "00011", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "Y": ("11011", "11011", "01010", "00100", "00100", "00100", "00100"),
}

# Red coat and hat above a gold runner, with a gift sack behind Santa.
SLEIGH = (
    ".............rrw...",
    "............rrr....",
    "...........wwww....",
    "....oo......pww....",
    "...oooo....rrww....",
    "..oooooo..rrrrr....",
    "..oooooo.rrrrwrr...",
    "r..ooooo.rrr....r.r",
    "rrr.ooo.rrrrrrrrrrr",
    ".rrrrrrrrrrrrrrrrr.",
    "...rrrrrrrrrrrrr...",
    ".....g......g.....g",
    "..gggggggggggggggg.",
)
REINDEER = (
    ".........b.b..",
    ".........bbb..",
    "..........b...",
    ".........bbbn.",
    "..bbb...bbbb..",
    ".bbbbbbbbb....",
    "..bbbbbbb.....",
    "...b..bb......",
    "..b.....b.....",
)
SPRITE_COLORS = {
    "r": RED,
    "w": WHITE,
    "o": (42, 166, 93),
    "p": (255, 177, 128),
    "g": GOLD,
    "b": (198, 122, 70),
    "n": (255, 38, 54),
}


def draw_sprite(draw: ImageDraw.ImageDraw, rows: tuple[str, ...], x: int, y: int) -> None:
    for dy, row in enumerate(rows):
        for dx, symbol in enumerate(row):
            if symbol != ".":
                draw.point((x + dx, y + dy), fill=SPRITE_COLORS[symbol])


def draw_tree(draw: ImageDraw.ImageDraw, x: int, y: int, phase: int) -> None:
    draw.point((x, y), fill=GOLD)
    for row, half_width in enumerate((0, 1, 1, 2, 1, 2, 3, 2, 3), start=1):
        draw.line((x - half_width, y + row, x + half_width, y + row), fill=PINE)
    draw.point((x, y + 10), fill=(160, 95, 52))
    draw.point((x, y + 3), fill=RED)
    draw.point((x - 2, y + 7), fill=WHITE if phase == 0 else GREEN)
    draw.point((x + 2, y + 9), fill=GOLD)


def draw_word(draw: ImageDraw.ImageDraw, word: str, y: int, phase: int) -> None:
    width = sum(len(GLYPHS[letter][0]) + 1 for letter in word) - 1
    x = (WIDTH - width) // 2
    for index, letter in enumerate(word):
        glyph = GLYPHS[letter]
        color = RED if (index + y) % 2 == 0 else GREEN
        pixels = [
            (x + dx, y + dy)
            for dy, row in enumerate(glyph)
            for dx, bit in enumerate(row)
            if bit == "1"
        ]
        draw.point(pixels, fill=color)
        if (index + phase) % 4 == 0:
            draw.point(pixels[(phase * 5 + index * 3) % len(pixels)], fill=WHITE)
        x += len(glyph[0]) + 1


def render_frame(index: int) -> Image.Image:
    frame = Image.new("RGB", (WIDTH, HEIGHT), NIGHT)
    draw = ImageDraw.Draw(frame)

    if index < FLYBY_FRAMES:
        x = -39 + round(115 * index / (FLYBY_FRAMES - 1))
        y = 1 + (index // 4) % 2
        for star_x, star_y in ((6, 3), (19, 11), (35, 2), (49, 13), (64, 4)):
            draw.point((star_x, star_y), fill=SNOW)
        for offset, dy in ((3, 9), (7, 11), (12, 10), (17, 12)):
            draw.point((x - offset, y + dy), fill=WHITE if offset < 8 else SNOW)
        draw.line((x + 16, y + 7, x + 27, y + 6), fill=GOLD)
        draw_sprite(draw, SLEIGH, x, y)
        draw_sprite(draw, REINDEER, x + 23, y + index % 3 // 2)
    else:
        phase = (index - FLYBY_FRAMES) // 4
        draw_tree(draw, 4, 4, phase % 4)
        draw_tree(draw, 67, 3, (phase + 2) % 4)
        draw_word(draw, "MERRY", 0, phase)
        draw_word(draw, "CHRISTMAS", 8, phase + 1)
        for star_index, point in enumerate(((14, 2), (19, 6), (52, 3), (57, 6), (36, 15))):
            draw.point(point, fill=WHITE if (phase + star_index) % 5 == 0 else SNOW)

    return frame


def main() -> None:
    root = Path(__file__).resolve().parents[1] / "src/busybar_home"
    frames = [render_frame(index) for index in range(FLYBY_FRAMES + GREETING_FRAMES)]
    try:
        write_anim(frames, root / "assets/christmas_72x16.anim", fps=FPS)
        write_webp(frames, root / "static/animations/christmas_72x16.webp", fps=FPS)
    finally:
        for frame in frames:
            frame.close()


if __name__ == "__main__":
    main()
