#!/usr/bin/env python3
"""Genera todos los recursos visuales de EWILL.OS 2.0.

Desde la raíz del repositorio:
    python scripts/generate_animations.py                  # todo
    python scripts/generate_animations.py --only header    # solo una parte
    python scripts/generate_animations.py --speed 1.5      # 50 % más rápido
    python scripts/generate_animations.py --from-sheet     # usa tu sprite sheet

Colores: pixel_theme.py. Robot: ewill_bot.py. Libros: bookshelf.py.
Intereses: inventory.py. Los movimientos son periódicos respecto a la
duración del bucle para que el GIF repita sin saltos.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw

import bookshelf
import ewill_bot
import inventory
from ewill_bot import col
from gifkit import (SEED, canvas, centered, crt_texture, draw_stars,
                    make_stars, save_gif, text)
from pixel_theme import (svg_document, svg_rect, svg_text, svg_window,
                         text_rects, text_width)

ROOT = Path(__file__).resolve().parent.parent

# Escala de salida, fotogramas y milisegundos por fotograma de cada escena.
CONFIG = {
    "header":    {"scale": 2, "frames": 210, "ms": 70},
    "footer":    {"scale": 2, "frames": 64,  "ms": 110},
    "status":    {"scale": 3, "frames": 150, "ms": 90},
    "bookshelf": {"scale": 2, "frames": 50,  "ms": 200},
    "inventory": {"scale": 2, "frames": 100, "ms": 120},
    "bot":       {"scale": 3},
}


# --------------------------------------------------------------------------
# Banner CRT
# --------------------------------------------------------------------------
def _moon(img: Image.Image, cx: int, cy: int, radius: int) -> None:
    """Luna en medios tonos, como una fotografía impresa."""
    shades = ("coal", "dark", "mid", "light", "white")
    craters = ((-0.35, -0.2, 0.22), (0.25, 0.3, 0.28), (0.1, -0.5, 0.12),
               (-0.2, 0.52, 0.14), (0.5, -0.15, 0.1))
    pixels = img.load()
    for y in range(-radius, radius + 1):
        for x in range(-radius, radius + 1):
            nx, ny = x / radius, y / radius
            if nx * nx + ny * ny > 1:
                continue
            nz = math.sqrt(1 - nx * nx - ny * ny)
            light = max(0.0, -0.55 * nx - 0.45 * ny + 0.70 * nz)
            for ax, ay, size in craters:
                if (nx - ax) ** 2 + (ny - ay) ** 2 < size ** 2:
                    light *= 0.62
            level = light * (len(shades) - 1)
            threshold = (bookshelf.BAYER[(cy + y) % 4][(cx + x) % 4] + 0.5) / 16
            index = min(len(shades) - 1, int(level) + (level % 1 > threshold))
            pixels[cx + x, cy + y] = col(shades[index])


def _typed(value: str, t: int, total: int) -> str:
    """Completo al principio; después se borra y se vuelve a escribir."""
    erase_at = int(total * 0.68)
    if t < erase_at:
        return value
    erased = (t - erase_at) * 3
    if erased < len(value):
        return value[:len(value) - erased]
    start = erase_at + math.ceil(len(value) / 3) + 8
    return value[:max(0, t - start)] if t < start + len(value) else value


def header_frames(bot: dict, mobile: bool = False):
    total = CONFIG["header"]["frames"]
    width, height = (250, 196) if mobile else (500, 156)
    floor = height - 8
    scale = 5 if mobile else 6
    title_w = text_width("EWILL", scale, serif=True)
    title_x = (width - title_w) // 2 if mobile else 28
    title_y = 50 if mobile else 33
    lines = ["Systems Engineering", "Student"] if mobile else \
            ["Systems Engineering Student"]
    line_at = [((width - text_width(s, 2)) // 2 if mobile else 28,
                (108 if mobile else 96) + i * 18) for i, s in enumerate(lines)]

    base = canvas(width, height)
    crt_texture(base)
    if mobile:
        _moon(base, 222, 32, 11)
    else:
        _moon(base, 424, 60, 34)
    d = ImageDraw.Draw(base)
    d.rectangle((0, 0, width - 1, height - 1), outline=col("mid"))
    d.rectangle((2, 2, width - 3, height - 3), outline=col("dark"))
    d.point([(0, 0), (width - 1, 0), (0, height - 1), (width - 1, height - 1)],
            fill=col("black"))
    d.rectangle((3, 3, width - 4, 15), fill=col("white"))
    text(d, 8, 6, "EWILL.OS 2.0", "black")
    if not mobile:
        text(d, 104, 6, "Books  Games  Music", "dark")
        text(d, 28, 22, "eW1L7@ewill.os:~$", "mid")

    stars = make_stars(34 if mobile else 70, width, 18, floor - 4, SEED)
    # Zonas sin estrellas para que el texto se lea limpio.
    blocked = [(title_x - 4, title_y - 4, title_x + title_w + 6,
                title_y + 9 * scale + 6)]
    blocked += [(x - 4, y - 4, x + text_width(s, 2) + 14, y + 16)
                for s, (x, y) in zip(lines, line_at)]
    blocked.append((200, 18, 246, 46) if mobile else (386, 22, 462, 98))

    cell = ewill_bot.CELL
    travel, speed = width + cell, 3
    pause = total - math.ceil(travel / speed)
    if pause < 16:
        raise ValueError("header: aumenta CONFIG['header']['frames']")
    stop_x = width - (60 if mobile else 96)
    glitches = {62: 3, 63: -2, 64: 1, 150: -3, 151: 2}

    frames = []
    for t in range(total):
        img = base.copy()
        d = ImageDraw.Draw(img)
        draw_stars(d, stars, t, total, 18, floor - 4, blocked)

        # Estrella fugaz, una vez por bucle.
        if 100 <= t < 112:
            x = width // 2 + (t - 100) * 9
            y = 20 + (t - 100)
            if x < width - 6:
                d.line((x - 10, y - 1, x - 4, y), fill=col("mid"))
                d.line((x - 3, y, x, y), fill=col("white"))

        # Título con sombra y base rayada, como un grabado.
        for rx, ry, rw, rh in text_rects("EWILL", title_x + 3, title_y + 3,
                                         scale, serif=True):
            d.rectangle((rx, ry, rx + rw - 1, ry + rh - 1), fill=col("dark"))
        for rx, ry, rw, rh in text_rects("EWILL", title_x, title_y, scale,
                                         serif=True):
            d.rectangle((rx, ry, rx + rw - 1, ry + rh - 1), fill=col("white"))
            if (ry - title_y) // scale >= 6:
                for y in range(ry + 1, ry + rh, 2):
                    d.line((rx, y, rx + rw - 1, y), fill=col("mid"))

        # Glitch breve: dos franjas del título se desplazan.
        if t in glitches:
            for top, tall, sign in ((title_y + 12, 6, 1), (title_y + 33, 4, -1)):
                box = (title_x - 6, top, title_x + title_w + 6, top + tall)
                strip = img.crop(box)
                img.paste(col("black"), box)
                img.paste(strip, (box[0] + glitches[t] * sign * 2, top))
            d = ImageDraw.Draw(img)

        # Subtítulo mecanografiado con cursor.
        shown = len(_typed(" ".join(lines), t, total))
        cursor = line_at[0]
        for line, (x, y) in zip(lines, line_at):
            part = line[:max(0, shown)]
            if part:
                text(d, x, y, part, "light", 2)
                cursor = (x + len(part) * 12, y)
            shown -= len(line) + 1
        if t % 14 < 8:
            x, y = cursor
            d.rectangle((x, y, x + 9, y + 13), fill=col("white"))

        # Indicador SYSTEM ONLINE.
        label = "ONLINE" if mobile else "SYSTEM ONLINE"
        x = width - text_width(label) - 8
        text(d, x, 6, label, "black")
        d.rectangle((x - 10, 6, x - 4, 12), outline=col("black"))
        if t % 30 < 20:
            d.rectangle((x - 8, 8, x - 6, 10), fill=col("black"))

        # Suelo y robot: se detiene a saludar y sigue su camino.
        d.line((3, floor, width - 4, floor), fill=col("light"))
        shift = int(t / total * 24 * 20) % 24
        for x in range(shift - 24, width, 24):
            if 4 <= x < width - 10:
                d.line((x, floor + 3, x + 5, floor + 3), fill=col("mid"))
        if t < pause:
            x, sprite = stop_x, bot["wave"][(t // 2) % len(bot["wave"])]
        else:
            x = (stop_x + cell + speed * (t - pause)) % travel - cell
            sprite = bot["walk"][t % len(bot["walk"])]
        img.alpha_composite(sprite, (x, floor - cell))

        # Banda de refresco del tubo: aclara el negro mientras baja.
        # Entra y sale por los bordes, así que no salta al repetir.
        band = 10 + t * (height - 13) // total
        pixels = img.load()
        for y in range(max(16, band), min(band + 6, height - 3)):
            for x in range(3, width - 3):
                if pixels[x, y] == col("black"):
                    pixels[x, y] = col("coal")
        frames.append(img)
    return frames


def make_header(out: Path, bot: dict, speed: float):
    cfg = CONFIG["header"]
    for mobile, name in ((False, "header-pixels"), (True, "header-pixels-mobile")):
        save_gif(header_frames(bot, mobile), out / f"{name}.gif",
                 cfg["ms"], cfg["scale"], speed)


# --------------------------------------------------------------------------
# Footer: el robot descansa sobre una pila de libros
# --------------------------------------------------------------------------
def footer_frames(bot: dict, mobile: bool = False):
    total = CONFIG["footer"]["frames"]
    width, height = (195, 128) if mobile else (423, 112)
    center = width // 2
    base = canvas(width, height)
    crt_texture(base, seed=3)
    d = ImageDraw.Draw(base)
    for dx, dy, w, face in ((-33, 52, 62, "light"), (-28, 59, 60, "dark"),
                            (-36, 66, 70, "white")):
        x = center + dx
        d.rectangle((x, dy, x + w, dy + 6), fill=col(face), outline=col("mid"))
        d.line((x + 6, dy + 1, x + 6, dy + 5), fill=col("mid"))
        d.line((x + 10, dy + 3, x + w - 20, dy + 3), fill=col("mid"))
        d.rectangle((x + w - 4, dy + 1, x + w - 1, dy + 5), fill=col("light"))
    d.line((12, 73, width - 13, 73), fill=col("mid"))
    phrase = ["Keep exploring.", "Keep creating."] if mobile else \
             ["Keep exploring. Keep creating."]
    for i, line in enumerate(phrase):
        centered(d, width, 84 + i * 18, line, "white", 2)

    stars = make_stars(22 if mobile else 52, width, 3, 70, SEED + 4)
    blocked = [(center - 40, 14, center + 40, 72)]
    frames = []
    for t in range(total):
        img = base.copy()
        d = ImageDraw.Draw(img)
        draw_stars(d, stars, t, total, 3, 70, blocked)
        # Puntos de datos que recorren la línea divisoria.
        span = width - 24
        for k in range(3):
            x = 12 + int(t / total * span / 3 + k * span / 3) % span
            d.rectangle((x, 72, x + 3, 74), fill=col("white"))
        sleeper = bot["sleep"][(t // 2) % len(bot["sleep"])]
        img.alpha_composite(sleeper, (center - ewill_bot.CELL // 2, 12))
        frames.append(img)
    return frames


def make_footer(out: Path, bot: dict, speed: float):
    cfg = CONFIG["footer"]
    for mobile, name in ((False, "footer-pixels"), (True, "footer-pixels-mobile")):
        save_gif(footer_frames(bot, mobile), out / f"{name}.gif",
                 cfg["ms"], cfg["scale"], speed)


# --------------------------------------------------------------------------
# Terminal "System status"
# --------------------------------------------------------------------------
# (es_comando, texto)
SESSION = [
    (True, "whoami"),
    (False, "eW1L7"),
    (True, "cat ewill.conf"),
    (False, "name      = EWILL"),
    (False, "role      = student"),
    (False, "status    = learning"),
    (False, "curiosity = unlimited"),
    (False, "bookshelf = 5 favourites"),
    (False, "bugs      = still existing"),
    (True, "sudo know-everything"),
    (False, "Permission denied. Keep reading."),
]
BUG = ["#.....#", ".#...#.", "..###..", "#######", "..###..", ".#.#.#."]


def _timeline(session):
    """Fotograma (relativo) en que empieza cada línea al reescribirse."""
    clock, starts = 4, []
    for is_command, value in session:
        starts.append(clock)
        clock += len(value) // 2 + 4 if is_command else 2
    return starts, clock


def status_frames():
    total = CONFIG["status"]["frames"]
    width, height = 240, 152
    starts, needed = _timeline(SESSION)
    restart = total - needed - 4
    if restart < 20:
        raise ValueError("status: aumenta CONFIG['status']['frames']")

    base = canvas(width, height)
    crt_texture(base, seed=11)
    d = ImageDraw.Draw(base)
    d.rectangle((0, 0, width - 1, height - 1), outline=col("mid"))
    d.rectangle((1, 1, width - 2, 13), fill=col("white"))
    for y in (4, 6, 8, 10):                      # barra de título rayada
        d.line((6, y, width - 7, y), fill=col("black"))
    title = " eW1L7: tty1 "
    x = (width - text_width(title)) // 2
    d.rectangle((x, 2, x + text_width(title), 12), fill=col("white"))
    text(d, x, 4, title, "black")

    frames = []
    for t in range(total):
        img = base.copy()
        d = ImageDraw.Draw(img)
        step = None if t < restart else t - restart
        cursor = None
        for i, ((is_command, value), start) in enumerate(zip(SESSION, starts)):
            y = 19 + i * 10
            if step is not None and step < start:
                break
            if is_command:
                typed = value if step is None else value[:(step - start) * 2]
                text(d, 8, y, "$", "mid")
                text(d, 20, y, typed, "white")
                if typed != value:
                    cursor = (20 + len(typed) * 6, y)
            else:
                text(d, 8, y, value, "light")
        if step is None or step >= needed:
            y = 19 + len(SESSION) * 10
            text(d, 8, y, "$", "mid")
            cursor = (20, y)
        if cursor and t % 10 < 6:
            x, y = cursor
            d.rectangle((x, y, x + 4, y + 6), fill=col("white"))

        # El bug que todavía existe cruza la parte baja de la ventana.
        bx = int(t / total * (width + 16)) - 8
        wiggle = (t // 3) % 2
        for dy, row in enumerate(BUG):
            for dx, key in enumerate(row):
                x, y = bx + dx, 140 + dy + (wiggle if dx in (0, 6) else 0)
                if key == "#" and 30 < x < width - 1:
                    d.point((x, y), fill=col("white"))
        frames.append(img)
    return frames


def make_status(out: Path, bot: dict, speed: float):
    cfg = CONFIG["status"]
    save_gif(status_frames(), out / "system-status.gif", cfg["ms"],
             cfg["scale"], speed)


# --------------------------------------------------------------------------
# EWILL BOT: fichas animadas, sprite sheet e icono
# --------------------------------------------------------------------------
def tile_frames(state: str, sprites):
    """Ficha de colección: el robot y el nombre del estado."""
    frames = []
    for i, sprite in enumerate(sprites):
        img = canvas(48, 56)
        d = ImageDraw.Draw(img)
        d.rectangle((0, 0, 47, 55), outline=col("mid"))
        d.rectangle((2, 2, 45, 53), outline=col("dark"))
        shift = (i * 2) % 8 if state == "walk" else 0
        for x in range(4 - shift, 44, 8):
            if x + 3 >= 4:
                d.line((max(4, x), 42, min(43, x + 3), 42), fill=col("mid"))
        img.alpha_composite(sprite, (4, 2))
        d.rectangle((3, 44, 44, 52), fill=col("white"))
        centered(d, 48, 45, state.upper(), "black")
        frames.append(img)
    return frames


def make_bot(out: Path, bot: dict, speed: float):
    for state in ewill_bot.STATES:
        save_gif(tile_frames(state, bot[state]), out / f"ewill-bot-{state}.gif",
                 ewill_bot.STATE_MS[state], CONFIG["bot"]["scale"], speed)


def make_sheet(out: Path, bot: dict, speed: float):
    """Sprite sheet a tamaño nativo: una fila por estado."""
    cell = ewill_bot.CELL
    columns = max(len(bot[s]) for s in ewill_bot.STATES)
    sheet = Image.new("RGBA", (columns * cell, len(ewill_bot.STATES) * cell),
                      (0, 0, 0, 0))
    meta = {"cell": cell, "states": {}}
    for row, state in enumerate(ewill_bot.STATES):
        for column, frame in enumerate(bot[state]):
            sheet.paste(frame, (column * cell, row * cell))
        meta["states"][state] = {"row": row, "frames": len(bot[state]),
                                 "ms": ewill_bot.STATE_MS[state]}
    sheet.save(out / "ewill-bot-sprite.png", optimize=True)
    (out / "ewill-bot-sprite.json").write_text(
        json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"  ewill-bot-sprite.png         {sheet.width}x{sheet.height}")


def load_sheet(out: Path) -> dict:
    """Lee los fotogramas desde un sprite sheet editado a mano."""
    meta = json.loads((out / "ewill-bot-sprite.json").read_text(encoding="utf-8"))
    sheet = Image.open(out / "ewill-bot-sprite.png").convert("RGBA")
    cell = meta["cell"]
    if cell != ewill_bot.CELL:
        raise ValueError(f"El sprite sheet debe usar celdas de {ewill_bot.CELL}px")
    states = {}
    for name, info in meta["states"].items():
        ewill_bot.STATE_MS[name] = info["ms"]
        top = info["row"] * cell
        states[name] = [sheet.crop((i * cell, top, (i + 1) * cell, top + cell))
                        for i in range(info["frames"])]
    return states


def make_icon(out: Path, bot: dict, speed: float):
    image = ewill_bot.icon(144)
    image.save(out / "pixel-icon.png", optimize=True)
    print(f"  pixel-icon.png               {image.width}x{image.height}")


# --------------------------------------------------------------------------
# Biblioteca e inventario
# --------------------------------------------------------------------------
def make_bookshelf(out: Path, bot: dict, speed: float):
    cfg = CONFIG["bookshelf"]
    for builder, name in ((bookshelf.shelf_frames, "bookshelf"),
                          (bookshelf.index_frames, "bookshelf-mobile")):
        save_gif(builder(cfg["frames"]), out / f"{name}.gif", cfg["ms"],
                 cfg["scale"], speed)


def make_inventory(out: Path, bot: dict, speed: float):
    cfg = CONFIG["inventory"]
    for mobile, name in ((False, "inventory"), (True, "inventory-mobile")):
        save_gif(inventory.frames(mobile, cfg["frames"]), out / f"{name}.gif",
                 cfg["ms"], cfg["scale"], speed)


# --------------------------------------------------------------------------
# Encabezados de sección (SVG estáticos)
# --------------------------------------------------------------------------
SECTIONS = {
    "about": ("02", "ABOUT ME"),
    "focus": ("03", "CURRENT FOCUS"),
    "beyond": ("04", "BEYOND THE CODE"),
    "books": ("05", "MY BOOKSHELF"),
    "companion": ("06", "MY DIGITAL COMPANION"),
    "status": ("07", "SYSTEM STATUS"),
    "stats": ("08", "GITHUB STATISTICS"),
}


def section_svg(number: str, title: str, width: int, scale: int) -> str:
    height = 56
    body = svg_window(width, height)
    body += svg_rect(14, 15, 34, 26, "white")
    body += svg_text(number, 20, 21, 2, "black")
    top = (height - 9 * scale) // 2
    body += svg_text(title, 62, top, scale, "white", serif=True)
    start = 62 + text_width(title, scale, serif=True) + 18
    end = width - 20
    if end - start > 24:
        body += svg_rect(start, 23, end - start - 16, 2, "light")
        body += svg_rect(start, 31, end - start - 16, 2, "mid")
        body += svg_rect(end - 8, 24, 8, 8, "white")
    return svg_document(width, height, f"{number} {title}", body)


def make_svg(out: Path, bot: dict, speed: float):
    for key, (number, title) in SECTIONS.items():
        for suffix, width, scale in (("", 846, 3), ("-mobile", 423, 2)):
            (out / f"section-{key}{suffix}.svg").write_text(
                section_svg(number, title, width, scale), encoding="utf-8")
    print(f"  section-*.svg                {2 * len(SECTIONS)} archivos")


# --------------------------------------------------------------------------
# Línea de comandos
# --------------------------------------------------------------------------
TARGETS = {
    "header": make_header,
    "footer": make_footer,
    "status": make_status,
    "bookshelf": make_bookshelf,
    "inventory": make_inventory,
    "bot": make_bot,
    "sheet": make_sheet,
    "icon": make_icon,
    "svg": make_svg,
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--only", nargs="+", choices=TARGETS, help="partes a generar")
    parser.add_argument("--speed", type=float, default=1.0,
                        help="multiplicador de velocidad (1.0 = normal)")
    parser.add_argument("--out", type=Path, default=ROOT / "assets",
                        help="carpeta de salida")
    parser.add_argument("--from-sheet", action="store_true",
                        help="usar el sprite sheet editado en vez del mapa de píxeles")
    args = parser.parse_args()
    if args.speed <= 0:
        parser.error("--speed debe ser mayor que 0")

    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    bot = load_sheet(out) if args.from_sheet else ewill_bot.all_states()
    targets = args.only or list(TARGETS)
    if args.from_sheet:
        targets = [t for t in targets if t != "sheet"]  # no pisar tus cambios

    print("Generando EWILL.OS 2.0...")
    for target in targets:
        TARGETS[target](out, bot, args.speed)
    print("Listo.")


if __name__ == "__main__":
    main()
