"""Generate reusable, year-free holiday scenes for the BUSY Bar."""

from collections.abc import Callable
from pathlib import Path

from animation_assets import write_anim, write_webp
from build_new_year_animation import firework
from PIL import Image, ImageDraw

WIDTH, HEIGHT, FPS = 72, 16, 12
INTRO_FRAMES, TOTAL_FRAMES = 24, 84
CREAM = (255, 246, 223)
GOLD = (255, 198, 84)
PINK = (255, 94, 145)
MINT = (86, 248, 151)
LILAC = (178, 146, 255)
ORANGE = (255, 139, 43)
RED = (255, 64, 74)
BLUE = (84, 153, 255)

# Fixed-height pixel lettering. Narrow characters make the long greetings fit.
GLYPHS = {
    " ": "000/000/000/000/000/000/000",
    "'": "11/01/10/00/00/00/00",
    "4": "10010/10010/10010/11111/00010/00010/00010",
    "A": "01110/10001/10001/11111/10001/10001/10001",
    "C": "01111/10000/10000/10000/10000/10000/01111",
    "D": "11110/10001/10001/10001/10001/10001/11110",
    "E": "11111/10000/10000/11110/10000/10000/11111",
    "F": "11111/10000/10000/11110/10000/10000/10000",
    "G": "01110/10001/10000/10111/10001/10001/01110",
    "H": "10001/10001/10001/11111/10001/10001/10001",
    "I": "111/010/010/010/010/010/111",
    "J": "00111/00010/00010/00010/00010/10010/01100",
    "K": "10001/10010/10100/11000/10100/10010/10001",
    "L": "10000/10000/10000/10000/10000/10000/11111",
    "M": "10001/11011/10101/10101/10001/10001/10001",
    "N": "10001/11001/11001/10101/10011/10011/10001",
    "O": "01110/10001/10001/10001/10001/10001/01110",
    "P": "11110/10001/10001/11110/10000/10000/10000",
    "R": "11110/10001/10001/11110/10100/10010/10001",
    "S": "01111/10000/10000/01110/00001/00001/11110",
    "T": "11111/00100/00100/00100/00100/00100/00100",
    "U": "10001/10001/10001/10001/10001/10001/01110",
    "V": "10001/10001/10001/10001/10001/01010/00100",
    "W": "10001/10001/10001/10101/10101/11011/10001",
    "Y": "10001/10001/01010/00100/00100/00100/00100",
}

HEART = (".rr...rr.", "rwwr.rrrr", "rrrrrrrrr", ".rrrrrrr.", "..rrrrr..", "...rrr...", "....r....")
EGG = ("...ww...", "..wwww..", ".wpwwpw.", ".pppppp.", "wppwwppw", "wwwwwwww", ".pppppp.")
CLOVER = (
    "....ggg....",
    "...ggwgg...",
    "...ggggg...",
    ".gg.ggg.gg.",
    "ggggggggggg",
    "ggggggggggg",
    ".ggg.g.ggg.",
    ".....g.....",
    "......g....",
)
PUMPKIN = (
    ".....gg....",
    "....gg.....",
    "..ooo.ooo..",
    ".ooooooooo.",
    "oo.ooooo.oo",
    "oo..ooo..oo",
    "ooooooooooo",
    "oo.o.o.o.oo",
    ".oo.....oo.",
    "..ooooooo..",
)
TURKEY = (
    "....ooo....",
    "..oyoyoyo..",
    ".oyoyoyoyo.",
    "oyoyoyoyoyo",
    "oyoybyoyoyo",
    ".oobbbbboo.",
    "...bwbb....",
    "...bbyb....",
    "....rb.....",
    "....y.y....",
)

RGB = tuple[int, int, int]
PALETTE = {"r": RED, "w": CREAM, "p": LILAC, "g": MINT, "o": ORANGE, "y": GOLD, "b": (155, 78, 49)}


def sprite(
    draw: ImageDraw.ImageDraw, pixels: tuple[str, ...], center: int, y: int, *, scale: int = 1
) -> None:
    x = center - len(pixels[0]) * scale // 2
    for dy, row in enumerate(pixels):
        for dx, color in enumerate(row):
            if color != ".":
                left, top = x + dx * scale, y + dy * scale
                draw.rectangle((left, top, left + scale - 1, top + scale - 1), fill=PALETTE[color])


def text(draw: ImageDraw.ImageDraw, label: str, y: int, color: RGB) -> None:
    letters = [GLYPHS[letter].split("/") for letter in label]
    width = sum(len(letter[0]) + 1 for letter in letters) - 1
    if width > WIDTH:
        raise ValueError(f"Holiday greeting does not fit: {label}")
    x = (WIDTH - width) // 2
    for rows in letters:
        for dy, row in enumerate(rows):
            for dx, bit in enumerate(row):
                if bit == "1":
                    draw.point((x + dx, y + dy), fill=color)
        x += len(rows[0]) + 1


def valentine(draw: ImageDraw.ImageDraw, frame: int) -> None:
    pulse = frame % 12 in (2, 3, 4, 7, 8)
    sprite(draw, HEART, 36, 1 if pulse else 4, scale=2 if pulse else 1)
    sprite(draw, HEART, 17, 5 - frame // 8)
    sprite(draw, HEART, 55, 2 + frame // 8)


def easter(draw: ImageDraw.ImageDraw, frame: int) -> None:
    for index, x in enumerate((21, 36, 51)):
        phase = (frame + index * 4) % 12
        height = min(phase, 12 - phase)
        draw.line((x - 4, 14, x + 4, 14), fill=(65, 116, 84))
        sprite(draw, EGG, x, 7 - height)
        if index != 1:
            draw.point((x, 9 - height), fill=PINK if index == 0 else MINT)


def patrick(draw: ImageDraw.ImageDraw, frame: int) -> None:
    sprite(draw, CLOVER, 36, 2 + (frame // 6) % 2)
    for index in range(7):
        offset = 7 + (frame + index * 3) % 22
        y = 3 + (index * 5 + frame // 3) % 11
        draw.point((36 - offset, y), fill=GOLD)
        draw.point((36 + offset, y), fill=GOLD)


def mothers_day(draw: ImageDraw.ImageDraw, frame: int) -> None:
    for x, y, color, delay in ((23, 7, LILAC, 3), (36, 4, PINK, 0), (49, 6, (255, 159, 139), 6)):
        age = frame - delay
        if age < 0:
            continue
        draw.line((x, 15, x, max(y, 15 - age * 2)), fill=MINT)
        if age >= 4:
            draw.line((x - 3, y + 5, x, y + 7), fill=MINT)
            draw.line((x, y + 7, x + 3, y + 5), fill=MINT)
        if age >= 6:
            radius = 1 if age < 9 else 2
            for dx, dy in ((0, -radius), (-radius, 0), (radius, 0), (0, radius)):
                draw.rectangle((x + dx - 1, y + dy - 1, x + dx + 1, y + dy + 1), fill=color)
            draw.point((x, y), fill=GOLD if age < 14 else CREAM)
    if frame >= 14:
        for index, point in enumerate(((13, 4), (30, 1), (42, 3), (58, 8))):
            if (frame // 3 + index) % 3 == 0:
                draw.point(point, fill=CREAM)


def fathers_day(draw: ImageDraw.ImageDraw, frame: int) -> None:
    y = 1 + max(0, 8 - frame)
    draw.line(((30, y + 2), (26, y + 2), (26, y + 4), (30, y + 6)), fill=GOLD)
    draw.line(((42, y + 2), (46, y + 2), (46, y + 4), (42, y + 6)), fill=GOLD)
    draw.polygon(((30, y), (42, y), (42, y + 5), (38, y + 8), (34, y + 8), (30, y + 5)), fill=GOLD)
    draw.rectangle((35, y + 8, 37, y + 11), fill=GOLD)
    draw.rectangle((31, y + 12, 41, y + 13), fill=BLUE)
    draw.line((32, y + 1, 40, y + 1), fill=CREAM)
    if frame >= 8:
        firework(draw, (18, 7), frame - 8, BLUE, radius=8, spokes=8)
        firework(draw, (54, 7), frame - 10, GOLD, radius=8, spokes=8)


def independence(draw: ImageDraw.ImageDraw, frame: int) -> None:
    if frame < 8:
        y = 15 - frame * 2
        for x, color in ((21, RED), (51, BLUE)):
            draw.line((x, y, x, min(15, y + 3)), fill=color)
            draw.point((x, y), fill=CREAM)
    firework(draw, (19, 7), frame - 7, RED, radius=13)
    firework(draw, (53, 7), frame - 7, BLUE, radius=13)
    firework(draw, (36, 6), frame - 11, CREAM, radius=11)


def halloween(draw: ImageDraw.ImageDraw, frame: int) -> None:
    sprite(draw, PUMPKIN, 36, 3)
    if frame % 9 < 7:
        for x, y in ((33, 7), (39, 7), (36, 10), (34, 11), (38, 11)):
            draw.point((x, y), fill=GOLD)
    for x, y in ((9 + frame, 3), (62 - frame, 6)):
        wing = -1 if frame % 4 < 2 else 1
        draw.line(((x - 4, y + wing), (x - 2, y), (x, y + 1)), fill=LILAC)
        draw.line(((x, y + 1), (x + 2, y), (x + 4, y + wing)), fill=LILAC)


def thanksgiving(draw: ImageDraw.ImageDraw, frame: int) -> None:
    sprite(draw, TURKEY, 25 + frame, 3 + (frame // 3) % 2)
    for index, x in enumerate((11, 18, 53, 62)):
        y = (frame // 2 + 4 * index) % HEIGHT
        draw.line((x - 1, y, x + 1, y + 1), fill=GOLD if index % 2 else ORANGE)


HOLIDAYS: tuple[
    tuple[str, tuple[str, str], RGB, RGB, Callable[[ImageDraw.ImageDraw, int], None]], ...
] = (
    ("valentines", ("HAPPY", "VALENTINE'S"), (21, 4, 16), PINK, valentine),
    ("st_patricks", ("ST PATRICK'S", "DAY"), (4, 18, 12), MINT, patrick),
    ("easter", ("HAPPY", "EASTER"), (13, 7, 30), LILAC, easter),
    ("mothers_day", ("HAPPY", "MOTHER'S DAY"), (21, 6, 22), PINK, mothers_day),
    ("fathers_day", ("HAPPY", "FATHER'S DAY"), (5, 12, 29), GOLD, fathers_day),
    ("july_4th", ("HAPPY", "4TH OF JULY"), (4, 8, 28), BLUE, independence),
    ("halloween", ("HAPPY", "HALLOWEEN"), (15, 5, 24), ORANGE, halloween),
    ("thanksgiving", ("HAPPY", "THANKSGIVING"), (24, 9, 5), GOLD, thanksgiving),
)


def render_frame(
    lines: tuple[str, str],
    background: RGB,
    accent: RGB,
    intro: Callable[[ImageDraw.ImageDraw, int], None],
    frame: int,
) -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT), background)
    draw = ImageDraw.Draw(image)
    if frame < INTRO_FRAMES:
        intro(draw, frame)
    else:
        text(draw, lines[0], 0, CREAM)
        text(draw, lines[1], 8, accent)
        # Keep the letters still and animate just the four corner lights.
        points = ((3, 3), (68, 3), (1, 14), (70, 14))
        for index, (x, y) in enumerate(points):
            if index < 2 and len(lines[0]) > 9:
                continue
            color = CREAM if (frame // 4 + index) % 4 == 0 else tuple(c // 4 for c in accent)
            draw.point((x, y), fill=color)
    return image


def main() -> None:
    root = Path(__file__).resolve().parents[1] / "src/busybar_home"
    for name, lines, background, accent, intro in HOLIDAYS:
        frames = [render_frame(lines, background, accent, intro, i) for i in range(TOTAL_FRAMES)]
        try:
            write_anim(frames, root / f"assets/{name}_72x16.anim", fps=FPS)
            write_webp(frames, root / f"static/animations/{name}_72x16.webp", fps=FPS)
        finally:
            for frame in frames:
                frame.close()


if __name__ == "__main__":
    main()
