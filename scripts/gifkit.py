"""Utilidades compartidas por las escenas: dibujo, estrellas y exportación GIF."""
from __future__ import annotations

import random
from pathlib import Path

from PIL import Image, ImageDraw

from ewill_bot import col
from pixel_theme import PALETTE, rgb, text_rects, text_width

SEED = 1984  # misma semilla = mismas partículas en cada ejecución


def canvas(width: int, height: int, color: str = "black") -> Image.Image:
    return Image.new("RGBA", (width, height), col(color))


def text(draw, x: int, y: int, value: str, color: str = "white",
         scale: int = 1, serif: bool = False) -> None:
    for rx, ry, rw, rh in text_rects(value, x, y, scale, serif):
        draw.rectangle((rx, ry, rx + rw - 1, ry + rh - 1), fill=col(color))


def centered(draw, width: int, y: int, value: str, color: str = "white",
             scale: int = 1, serif: bool = False, left: int = 0) -> None:
    x = left + (width - text_width(value, scale, serif)) // 2
    text(draw, x, y, value, color, scale, serif)


def crt_texture(img: Image.Image, seed: int = SEED) -> None:
    """Líneas de barrido y grano fijos (fijos para que el GIF pese poco)."""
    draw = ImageDraw.Draw(img)
    for y in range(2, img.height, 3):
        draw.line((0, y, img.width - 1, y), fill=col("coal"))
    rng = random.Random(seed)
    for _ in range(img.width * img.height // 130):
        draw.point((rng.randrange(img.width), rng.randrange(img.height)),
                   fill=col("dark"))


def make_stars(count: int, width: int, top: int, bottom: int, seed: int):
    rng = random.Random(seed)
    return [(rng.randrange(3, width - 3), rng.randrange(bottom - top),
             rng.choice((1, 1, 1, 2)), rng.randrange(40)) for _ in range(count)]


def draw_stars(draw, stars, t: int, total: int, top: int, bottom: int,
               blocked=()) -> None:
    """Estrellas y píxeles que ascienden despacio en un bucle exacto."""
    span = bottom - top
    # El parpadeo debe caber un número entero de veces en el bucle.
    period = total // max(1, round(total / 30))
    for x, y0, speed, offset in stars:
        y = top + (y0 - t * speed * span // total) % span
        if any(a <= x <= c and b <= y <= d for a, b, c, d in blocked):
            continue
        twinkle = (t + offset) % period
        color = "white" if twinkle < 6 else "mid" if speed == 1 else "light"
        draw.point((x, y), fill=col(color))
        if twinkle < 3:
            draw.point([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)],
                       fill=col("mid"))


def save_gif(frames, path: Path, ms: int, scale: int, speed: float = 1.0) -> None:
    """GIF en bucle, sin dithering y limitado a la paleta monocroma."""
    order = list(PALETTE)
    index = {rgb(name) + (255,): i for i, name in enumerate(order)}
    palette = [channel for name in order for channel in rgb(name)]

    indexed = []
    for frame in frames:
        raw = frame.tobytes()
        try:
            data = bytes(index[tuple(raw[i:i + 4])] for i in range(0, len(raw), 4))
        except KeyError as error:
            raise ValueError(f"{path.name}: color fuera de la paleta {error}")
        image = Image.frombytes("P", frame.size, data)
        image.putpalette(palette)
        indexed.append(image.resize((frame.width * scale, frame.height * scale),
                                    Image.NEAREST))

    path.parent.mkdir(parents=True, exist_ok=True)
    # GIF mide en centésimas y los navegadores no respetan menos de 20 ms.
    duration = max(20, round(ms / speed / 10) * 10)
    indexed[0].save(path, save_all=True, append_images=indexed[1:], loop=0,
                    duration=duration, disposal=1, optimize=True)
    print(f"  {path.name:28} {len(frames):>3} fotogramas  "
          f"{indexed[0].width}x{indexed[0].height}  "
          f"{path.stat().st_size / 1024:.0f} KB")
