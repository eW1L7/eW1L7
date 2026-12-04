"""BEYOND THE CODE: inventario de videojuego con un pequeño casete."""
from __future__ import annotations

import math

from PIL import ImageDraw

from ewill_bot import col
from gifkit import canvas, centered, crt_texture, text
from pixel_theme import text_width, wrap

ICONS = {
    "GAMING": [
        "................", "................", "................",
        "...####..####...", "..############..", ".##.##########..",
        ".#...######.#.#.", ".##.#########.#.", ".########.#.###.",
        ".######....####.", ".####......####.", "..##........##..",
        "................", "................", "................",
        "................"],
    "MUSIC": [
        "................", "......########..", "......########..",
        "......##....##..", "......##....##..", "......##....##..",
        "......##....##..", "......##....##..", "......##....##..",
        "...#####..####..", "..######.#####..", "..######.#####..",
        "...####...###...", "................", "................",
        "................"],
    "READING": [
        "................", "................", ".#####....#####.",
        "#.....#..#.....#", "#.###..##..###.#", "#......##......#",
        "#.###..##..###.#", "#......##......#", "#.###..##..###.#",
        "#......##......#", "#.....#..#.....#", "######....######",
        ".......##.......", "................", "................",
        "................"],
    "TECHNOLOGY": [
        "....#..#..#.....", "....#..#..#.....", "..############..",
        "..#..........#..", "###.########.###", "..#.#......#.#..",
        "..#.#.####.#.#..", "###.#.####.#.###", "..#.#.####.#.#..",
        "..#.#......#.#..", "###.########.###", "..#..........#..",
        "..############..", "....#..#..#.....", "....#..#..#.....",
        "................"],
    "LEARNING": [
        "......####......", "....##....##....", "...#........#...",
        "..#...##.....#..", "..#..#.......#..", "..#..#.......#..",
        "..#..........#..", "...#........#...", "....#......#....",
        ".....#....#.....", ".....######.....", "................",
        ".....######.....", "................", "......####......",
        "................"],
}
DESCRIPTIONS = {
    "GAMING": "I enjoy video games.",
    "MUSIC": "Van Halen, Led Zeppelin, Radiohead.",
    "READING": "Literature and poetry.",
    "TECHNOLOGY": "Technology and programming.",
    "LEARNING": "Curious about almost anything.",
}
ARTISTS = ("VAN HALEN", "LED ZEPPELIN", "RADIOHEAD")


def _icon(d, name: str, x: int, y: int, scale: int, color: str) -> None:
    for dy, row in enumerate(ICONS[name]):
        for dx, key in enumerate(row):
            if key == "#":
                d.rectangle((x + dx * scale, y + dy * scale,
                             x + dx * scale + scale - 1,
                             y + dy * scale + scale - 1), fill=col(color))


def _slot(d, name: str, x: int, y: int, w: int, selected: bool, t: int) -> None:
    face, ink = ("white", "black") if selected else ("coal", "light")
    d.rectangle((x, y, x + w - 1, y + 51), fill=col(face),
                outline=col("white" if selected else "mid"))
    bob = 1 if selected and t % 10 >= 5 else 0
    _icon(d, name, x + (w - 32) // 2, y + 4 - bob, 2, ink)
    centered(d, w, y + 41, name, ink, left=x)
    if selected:
        for cx, sx in ((x - 2, 1), (x + w + 1, -1)):
            for cy, sy in ((y - 2, 1), (y + 53, -1)):
                d.line((cx, cy, cx + 5 * sx, cy), fill=col("white"))
                d.line((cx, cy, cx, cy + 5 * sy), fill=col("white"))


def _cassette(d, x: int, y: int, t: int) -> None:
    d.rectangle((x, y, x + 35, y + 22), outline=col("white"))
    d.rectangle((x + 4, y + 4, x + 31, y + 15), outline=col("mid"))
    spokes = (((0, -3), (0, 3)), ((-2, -2), (2, 2)), ((-3, 0), (3, 0)),
              ((-2, 2), (2, -2)))
    a, b = spokes[(t // 5) % 4]
    for cx in (x + 11, x + 24):
        d.ellipse((cx - 4, y + 6, cx + 4, y + 14), outline=col("light"))
        d.line((cx + a[0], y + 10 + a[1], cx + b[0], y + 10 + b[1]),
               fill=col("white"))
    d.line((x + 9, y + 19, x + 26, y + 19), fill=col("mid"))


def _meter(d, x: int, y: int, bars: int, t: int, total: int) -> None:
    """Barras decorativas: no hay audio ni canciones."""
    for i in range(bars):
        level = (math.sin(2 * math.pi * (t / total * (5 + i % 4) + i * 0.37)) +
                 math.sin(2 * math.pi * (t / total * 3 + i * 0.71)))
        height = 1 + round((level + 2) * 1.6)
        for s in range(height):
            d.line((x + i * 5, y - s * 3, x + i * 5 + 2, y - s * 3),
                   fill=col("white" if s >= 4 else "light" if s >= 2 else "mid"))


def frames(mobile: bool = False, total: int = 100):
    names = list(ICONS)
    width, height = (195, 258) if mobile else (423, 162)
    base = canvas(width, height)
    crt_texture(base, seed=9)
    d = ImageDraw.Draw(base)
    d.rectangle((0, 0, width - 1, height - 1), outline=col("mid"))
    d.rectangle((1, 1, width - 2, 13), fill=col("white"))
    text(d, 7, 4, "INVENTORY", "black")
    hint = "5 ITEMS"
    text(d, width - text_width(hint) - 7, 4, hint, "black")

    if mobile:
        slots = [(4 + i * 63, 20, 61) for i in range(3)]
        slots += [(35 + i * 63, 78, 61) for i in range(2)]
        panel, deck = (4, 138, 187, 46), (4, 190, 187, 62)
    else:
        slots = [(8 + i * 83, 20, 75) for i in range(5)]
        panel, deck = (8, 80, 407, 34), (8, 120, 407, 36)

    result = []
    for frame in range(total):
        # Desfase para que la vista estática ya muestre el texto completo.
        t = (frame + 12) % total
        img = base.copy()
        d = ImageDraw.Draw(img)
        chosen = t * len(names) // total
        for i, (name, (x, y, w)) in enumerate(zip(names, slots)):
            _slot(d, name, x, y, w, i == chosen, t)

        x, y, w, h = panel
        d.rectangle((x, y, x + w - 1, y + h - 1), fill=col("black"),
                    outline=col("mid"))
        name = names[chosen]
        step = t - chosen * total // len(names)
        text(d, x + 7, y + 6, "> " + name, "white")
        message = DESCRIPTIONS[name]
        typed = step * 4                       # se escribe al seleccionarlo
        for k, line in enumerate(wrap(message, (w - 14) // 6)):
            line_y = y + (19 if mobile else 20) + k * 11
            text(d, x + 7, line_y, line[:max(0, typed)], "light")
            typed -= len(line) + 1

        x, y, w, h = deck
        d.rectangle((x, y, x + w - 1, y + h - 1), fill=col("black"),
                    outline=col("mid"))
        playing = t * len(ARTISTS) // total
        _cassette(d, x + 6, y + 6, t)
        if mobile:
            _meter(d, x + 52, y + 24, 26, t, total)
            for i, artist in enumerate(ARTISTS):
                ink = "white" if i == playing else "mid"
                mark = "> " if i == playing else "  "
                text(d, x + 48, y + 32 + i * 10, mark + artist, ink)
        else:
            _meter(d, x + 50, y + 26, 10, t, total)
            cursor = x + 110
            for i, artist in enumerate(ARTISTS):
                size = text_width(artist)
                if i == playing:
                    d.rectangle((cursor - 4, y + 11, cursor + size + 3, y + 23),
                                fill=col("white"))
                text(d, cursor, y + 14, artist,
                     "black" if i == playing else "light")
                cursor += size + 24
        result.append(img)
    return result
