"""Generate the device and browser assets for the Hungover scene."""

from pathlib import Path

from animation_assets import write_anim, write_webp
from PIL import Image, ImageDraw

WIDTH, HEIGHT, FPS, FRAME_COUNT = 72, 16, 12, 84
BLACK = (3, 5, 3)
GREEN = (166, 255, 92)
SICK_GREEN = (93, 156, 68)
AMBER = (255, 176, 56)
WHITE = (240, 244, 226)
SHADOW = (34, 54, 28)

GLYPHS = {
    ".": ("0", "0", "0", "0", "0", "1", "1"),
    ":": ("0", "1", "1", "0", "1", "1", "0"),
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01110"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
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


def draw_recovery_meter(draw: ImageDraw.ImageDraw, index: int) -> None:
    draw.rectangle((16, 13, 55, 15), outline=SHADOW)
    level = 3 + (index // 4) % 8
    for segment in range(level):
        x = 18 + segment * 4
        color = AMBER if segment < 3 else SICK_GREEN
        draw.line((x, 14, x + 2, 14), fill=color)


def render_frame(index: int) -> Image.Image:
    frame = Image.new("RGB", (WIDTH, HEIGHT), BLACK)
    draw = ImageDraw.Draw(frame)

    if index < 28:
        visible = max(1, min(len("STATUS:"), index // 4 + 1))
        text = "STATUS:"[:visible]
        draw_text(draw, text, (WIDTH - text_width("STATUS:")) // 2, 4, WHITE)
        cursor_x = (WIDTH - text_width("STATUS:")) // 2 + text_width(text) + 2
        if index % 8 < 5:
            draw.line((cursor_x, 4, cursor_x, 10), fill=GREEN)
    elif index < 42:
        dots = min(3, 1 + (index - 28) // 4)
        status = f"STATUS:{'.' * dots}"
        draw_text(draw, status, (WIDTH - text_width("STATUS:...")) // 2, 4, WHITE)
    else:
        local = index - 42
        wobble_x = (-1, 0, 1, 0)[local % 4] if local < 12 else 0
        wobble_y = 1 if local in {2, 6, 10} else 0
        x = (WIDTH - text_width("HUNGOVER")) // 2
        draw_text(draw, "HUNGOVER", x + 1, 3 + wobble_y, SHADOW)
        draw_text(
            draw,
            "HUNGOVER",
            x + wobble_x,
            2 + wobble_y,
            AMBER if local in {0, 1, 12} else GREEN,
        )
        draw_recovery_meter(draw, local)

    if index % 18 in {0, 1}:
        draw.line((2, 1, 12, 1), fill=AMBER)
        draw.line((59, 14, 69, 14), fill=SICK_GREEN)
    return frame


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    frames = [render_frame(index) for index in range(FRAME_COUNT)]
    try:
        write_anim(frames, root / "src/busybar_home/assets/hungover_72x16.anim", fps=FPS)
        write_webp(
            frames,
            root / "src/busybar_home/static/animations/hungover_72x16.webp",
            fps=FPS,
        )
    finally:
        for frame in frames:
            frame.close()


if __name__ == "__main__":
    main()
