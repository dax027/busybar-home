"""Generate the device and browser assets for the Exhausted scene."""

from pathlib import Path

from animation_assets import write_anim, write_webp
from PIL import Image, ImageDraw

WIDTH, HEIGHT, FPS, FRAME_COUNT = 72, 16, 12, 84
BLACK = (2, 3, 8)
ICE = (154, 196, 255)
VIOLET = (145, 118, 255)
DIM_BLUE = (55, 69, 112)
WHITE = (232, 239, 255)
SHADOW = (18, 25, 48)

GLYPHS = {
    ".": ("0", "0", "0", "0", "0", "1", "1"),
    ":": ("0", "1", "1", "0", "1", "1", "0"),
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
}


def text_width(text: str) -> int:
    return sum(len(GLYPHS[character][0]) + 1 for character in text) - 1


def draw_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    x: int,
    y: int,
    color: tuple[int, int, int],
) -> None:
    for character in text:
        glyph = GLYPHS[character]
        for row, bits in enumerate(glyph):
            for column, bit in enumerate(bits):
                if bit == "1":
                    draw.point((x + column, y + row), fill=color)
        x += len(glyph[0]) + 1


def draw_sagging_word(draw: ImageDraw.ImageDraw, index: int) -> None:
    text = "EXHAUSTED"
    x = (WIDTH - text_width(text)) // 2
    offsets = (0, 1, 1, 2, 1, 2, 2, 3, 3)
    dimmed = index % 24 in {20, 21, 22}
    for letter_index, character in enumerate(text):
        y = 1 + offsets[letter_index]
        draw_text(draw, character, x + 1, y + 1, SHADOW)
        color = DIM_BLUE if dimmed else (ICE if letter_index < 5 else VIOLET)
        draw_text(draw, character, x, y, color)
        x += len(GLYPHS[character][0]) + 1


def draw_energy_meter(draw: ImageDraw.ImageDraw, index: int) -> None:
    draw.rectangle((17, 13, 54, 15), outline=SHADOW)
    remaining = max(1, 8 - index // 5)
    for segment in range(remaining):
        x = 19 + segment * 4
        color = VIOLET if remaining <= 2 else DIM_BLUE
        draw.line((x, 14, x + 2, 14), fill=color)


def render_frame(index: int) -> Image.Image:
    frame = Image.new("RGB", (WIDTH, HEIGHT), BLACK)
    draw = ImageDraw.Draw(frame)

    if index < 28:
        visible = max(1, min(len("STATUS:"), index // 4 + 1))
        text = "STATUS:"[:visible]
        start = (WIDTH - text_width("STATUS:")) // 2
        draw_text(draw, text, start, 4, WHITE)
        cursor_x = start + text_width(text) + 2
        if index % 10 < 6:
            draw.line((cursor_x, 4, cursor_x, 10), fill=ICE)
    elif index < 42:
        dots = min(3, 1 + (index - 28) // 4)
        status = f"STATUS:{'.' * dots}"
        draw_text(draw, status, (WIDTH - text_width("STATUS:...")) // 2, 4, WHITE)
    else:
        local = index - 42
        draw_sagging_word(draw, local)
        draw_energy_meter(draw, local)

    if index % 20 in {0, 1}:
        draw.line((2, 1, 11, 1), fill=ICE)
        draw.line((60, 14, 69, 14), fill=VIOLET)
    return frame


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    frames = [render_frame(index) for index in range(FRAME_COUNT)]
    try:
        write_anim(frames, root / "src/busybar_home/assets/exhausted_72x16.anim", fps=FPS)
        write_webp(
            frames,
            root / "src/busybar_home/static/animations/exhausted_72x16.webp",
            fps=FPS,
        )
    finally:
        for frame in frames:
            frame.close()


if __name__ == "__main__":
    main()
