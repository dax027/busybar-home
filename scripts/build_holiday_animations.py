"""Generate reusable, year-free holiday scenes for the BUSY Bar."""

from collections.abc import Callable
from pathlib import Path

from animation_assets import write_anim, write_webp
from build_new_year_animation import firework
from PIL import Image, ImageDraw

WIDTH, HEIGHT, FPS = 72, 16, 12
CREAM = (255, 246, 223)
WHITE = (255, 255, 255)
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
    "B": "11110/10001/10001/11110/10001/10001/11110",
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
CHICK = ("...yyy...", "..yyyyy..", ".yyyy.by.", ".yyyyyyoo", "yyyyyyyy.", ".yyyyyy..", "..o..o...")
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


def text(
    draw: ImageDraw.ImageDraw,
    label: str,
    y: int,
    color: RGB,
    *,
    center: int = WIDTH // 2,
    stretch: tuple[int, int] = (1, 1),
) -> None:
    letters = [GLYPHS[letter].split("/") for letter in label]
    sx, sy = stretch
    width = (sum(len(letter[0]) + 1 for letter in letters) - 1) * sx
    x = center - width // 2
    if x < 0 or x + width > WIDTH or y + 7 * sy > HEIGHT:
        raise ValueError(f"Holiday greeting does not fit: {label}")
    for rows in letters:
        for dy, row in enumerate(rows):
            for dx, bit in enumerate(row):
                if bit == "1":
                    left, top = x + dx * sx, y + dy * sy
                    draw.rectangle((left, top, left + sx - 1, top + sy - 1), fill=color)
        x += (len(rows[0]) + 1) * sx


def valentine(draw: ImageDraw.ImageDraw, frame: int) -> None:
    # An airmail envelope stops at the left, then the seal floats out as a heart.
    x = min(16, -12 + 2 * frame)
    if frame < 28:
        draw.rounded_rectangle((x - 11, 5, x + 11, 14), radius=2, fill=(255, 172, 188))
        fold = PINK if frame < 17 else CREAM
        draw.line(((x - 10, 6), (x, 11), (x + 10, 6)), fill=fold)
    if frame >= 14:
        heart_y = max(2, 10 - (frame - 14))
        pulse = frame >= 30 and (frame - 30) % 24 in (0, 1, 5)
        sprite(draw, HEART, x, 1 if pulse else heart_y, scale=2 if pulse else 1)
    if frame >= 25:
        text(draw, "BE MINE", 4, PINK, center=48)
        draw.line((31, 13, 65, 13), fill=(113, 31, 61))
        sparkle = 31 + (frame - 25) % 35
        draw.point((sparkle, 13), fill=CREAM)


def easter(draw: ImageDraw.ImageDraw, frame: int) -> None:
    draw.line((0, 15, WIDTH - 1, 15), fill=(95, 166, 108))
    if frame < 18:
        x = 53 + (frame // 3 % 3 - 1)
        bounce = (0, 2, 3, 2, 0, 0)[frame % 6]
        sprite(draw, EGG, x, 7 - bounce)
        if frame >= 12:
            draw.line(((x - 1, 9 - bounce), (x + 1, 10 - bounce), (x, 12 - bounce)), fill=LILAC)
    else:
        hop = (0, 1, 2, 1, 0, 0)[frame % 6] if frame % 24 < 6 else 0
        sprite(draw, CHICK, 53, 6 - hop)
        sprite(draw, EGG[-3:], 64, 11)
    if frame >= 18:
        text(draw, "HAPPY", 0, CREAM, center=21)
        text(draw, "EASTER", 8, LILAC, center=21)


def patrick(draw: ImageDraw.ImageDraw, frame: int) -> None:
    if frame < 22:
        for index, color in enumerate((RED, ORANGE, GOLD, MINT, BLUE)):
            arc = (index - 6, index + 1, 36 - index, 23 - index)
            draw.arc(arc, 181, min(359, 181 + frame * 10), fill=color)
        sprite(draw, CLOVER, 43, 2 + frame // 6 % 2)
        draw.rounded_rectangle((29, 11, 41, 15), radius=2, fill=(43, 64, 55))
        draw.line((30, 11, 40, 11), fill=GOLD)
        for index in range(3):
            draw.point((32 + index * 3, 10 - (frame + index * 2) % 7), fill=GOLD)
    else:
        text(draw, "ST PATRICK'S", 1, CREAM)
        text(draw, "DAY", 9, MINT)
        sprite(draw, CLOVER, 19, 7)
        sprite(draw, CLOVER, 54, 7)
        x = 26 + frame % 21
        draw.line((26, 8, 46, 8), fill=(57, 48, 24))
        draw.point((x, 8), fill=GOLD)


def mothers_day(draw: ImageDraw.ImageDraw, frame: int) -> None:
    if frame >= 24:
        text(draw, "HAPPY", 0, CREAM)
        text(draw, "MOTHER'S DAY", 8, PINK)
        for x, color in ((10, LILAC), (61, PINK)):
            draw.line((x - 2, 3, x + 2, 3), fill=color, width=3)
            draw.line((x, 1, x, 6), fill=color)
            draw.point((x, 3), fill=CREAM if (frame // 6 + x) % 3 == 0 else GOLD)
            draw.point((x + 1, 6), fill=MINT)
        return

    for x, y, color, delay in ((5, 7, LILAC, 3), (13, 4, PINK, 0), (21, 6, (255, 159, 139), 6)):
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
    if frame >= 16:
        draw.line((4, 13, 22, 13), fill=GOLD)
        text(draw, "HAPPY", 4, CREAM, center=49)
        if frame % 18 < 6:
            draw.point((20 - frame % 6, 2 + frame % 6), fill=CREAM)


def fathers_day(draw: ImageDraw.ImageDraw, frame: int) -> None:
    if frame >= 20:
        text(draw, "HAPPY", 0, GOLD)
        text(draw, "FATHER'S DAY", 8, CREAM)
        for x in (11, 60):
            draw.line((x - 5, 3, x + 5, 3), fill=BLUE, width=2)
            highlight = (frame - 20) % 23
            if highlight <= 10:
                draw.point((x - 5 + highlight, 3), fill=WHITE)
        draw.line((3, 15, 68, 15), fill=(39, 79, 142))
        return

    y = 1 + max(0, 8 - frame)
    draw.rounded_rectangle((1, 1, 70, 14), radius=3, outline=(39, 79, 142))
    draw.line(((56, y + 2), (52, y + 2), (52, y + 4), (56, y + 6)), fill=GOLD)
    draw.line(((64, y + 2), (68, y + 2), (68, y + 4), (64, y + 6)), fill=GOLD)
    draw.polygon(((56, y), (64, y), (64, y + 5), (60, y + 8), (56, y + 5)), fill=GOLD)
    draw.line((60, y + 8, 60, y + 10), fill=GOLD)
    draw.line((56, y + 11, 64, y + 11), fill=GOLD)
    if frame >= 10:
        text(draw, "DAD", 2, CREAM, center=28, stretch=(2, 1))
        draw.line((11, 11, 44, 11), fill=BLUE, width=2)
        highlight = (frame - 10) % 44
        if highlight < 34:
            draw.point((11 + highlight, 11), fill=CREAM)


def independence(draw: ImageDraw.ImageDraw, frame: int) -> None:
    if frame < 8:
        y = 15 - frame * 2
        for x, color in ((21, RED), (51, BLUE)):
            draw.line((x, y, x, min(15, y + 3)), fill=color)
            draw.point((x, y), fill=CREAM)
    if frame < 26:
        firework(draw, (19, 7), frame - 7, RED, radius=13)
        firework(draw, (53, 7), frame - 7, BLUE, radius=13)
        firework(draw, (36, 6), frame - 11, CREAM, radius=11)
    else:
        for word, center, color in (("4TH", 14, RED), ("OF", 33, WHITE), ("JULY", 55, BLUE)):
            text(draw, word, 1, color, center=center, stretch=(1, 2))
        for stripe, color in enumerate((RED, WHITE, BLUE)):
            x = (frame - 26 + stripe * 7) % 17 - 8
            draw.line((12 + x, 15, 22 + x, 15), fill=color)
            draw.line((49 - x, 15, 59 - x, 15), fill=color)


def halloween(draw: ImageDraw.ImageDraw, frame: int) -> None:
    center = max(10, 36 - max(0, frame - 15) * 3)
    sprite(draw, PUMPKIN, center, 3)
    if frame % 9 < 7:
        for dx, y in ((-3, 7), (3, 7), (0, 10), (-2, 11), (2, 11)):
            draw.point((center + dx, y), fill=GOLD)
    for x, y in (((9 + frame * 2) % 85 - 6, 2), ((62 - frame * 2) % 87 - 7, 14)):
        wing = -1 if frame % 4 < 2 else 1
        draw.line(((x - 4, y + wing), (x - 2, y), (x, y + 1)), fill=LILAC)
        draw.line(((x, y + 1), (x + 2, y), (x + 4, y + wing)), fill=LILAC)
    if frame >= 24:
        text(draw, "HALLOWEEN", 4, ORANGE, center=43)


def thanksgiving(draw: ImageDraw.ImageDraw, frame: int) -> None:
    if frame < 28:
        sprite(draw, TURKEY, 2 * frame - 6, 3 + (frame // 3) % 2)
    else:
        # The turkey leaves a little pie on a serving plate.
        draw.ellipse((1, 12, 21, 15), fill=(96, 62, 93))
        draw.polygon(((3, 11), (8, 7), (17, 7), (20, 11), (17, 13), (6, 13)), fill=ORANGE)
        draw.line((5, 11, 18, 11), fill=GOLD, width=2)
        draw.arc((7, 5 - frame % 3, 12, 10 - frame % 3), 190, 315, fill=CREAM)
        text(draw, "GIVE", 0, GOLD, center=45)
        text(draw, "THANKS", 8, CREAM, center=49)
    for index, x in enumerate((3, 17, 58, 69)):
        y = (frame // 2 + 4 * index) % HEIGHT
        if frame < 28 or x == 69:
            draw.line((x - 1, y, x + 1, y + 1), fill=GOLD if index % 2 else ORANGE)


HOLIDAYS: tuple[tuple[str, RGB, int, Callable[[ImageDraw.ImageDraw, int], None]], ...] = (
    ("valentines", (21, 4, 16), 84, valentine),
    ("st_patricks", (4, 18, 12), 76, patrick),
    ("easter", (13, 7, 30), 78, easter),
    ("mothers_day", (21, 6, 22), 84, mothers_day),
    ("fathers_day", (5, 12, 29), 76, fathers_day),
    ("july_4th", (4, 8, 28), 92, independence),
    ("halloween", (15, 5, 24), 88, halloween),
    ("thanksgiving", (24, 9, 5), 84, thanksgiving),
)


def render_frame(
    background: RGB, render: Callable[[ImageDraw.ImageDraw, int], None], frame: int
) -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT), background)
    render(ImageDraw.Draw(image), frame)
    return image


def main() -> None:
    root = Path(__file__).resolve().parents[1] / "src/busybar_home"
    for name, background, duration, render in HOLIDAYS:
        frames = [render_frame(background, render, i) for i in range(duration)]
        try:
            write_anim(frames, root / f"assets/{name}_72x16.anim", fps=FPS)
            write_webp(frames, root / f"static/animations/{name}_72x16.webp", fps=FPS)
        finally:
            for frame in frames:
                frame.close()


if __name__ == "__main__":
    main()
