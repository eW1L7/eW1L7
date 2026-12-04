"""EWILL BOT, la mascota del perfil.

Un único robot definido como mapas de píxeles. Todos los estados, el icono,
el sprite sheet y las escenas se componen con estas mismas piezas.
La W del pecho es su pantalla de identidad.
"""
from __future__ import annotations

from PIL import Image, ImageDraw

from pixel_theme import MONO, rgb

SPRITE = 32          # tamaño del robot en píxeles lógicos
CELL = 40            # celda de animación (deja aire para los efectos)
OFFSET = (4, 8)      # posición del robot dentro de la celda

BOT_COLORS = {"K": "black", "W": "white", "L": "light", "M": "mid", "D": "dark"}

# Mitad izquierda de la cabeza cuadrada (se refleja). Empieza en la fila 4.
HEAD_HALF = [
    "......KKKKKKKKKK",
    ".....KWWWWWWWWWW",
    ".....KWWWWWWWWWW",
    ".....KWWKKKKKKKK",
    ".....KWKKKKKKKKK",
    "...KKKWKKKKKKKKK",
    "..KLLKWKKKKKKKKK",
    "..KLMKWKKKKKKKKK",
    "..KLMKWKKKKKKKKK",
    "..KLMKWKKKKKKKKK",
    "..KMMKWKKKKKKKKK",
    "...KKKWKKKKKKKKK",
    ".....KWWKKKKKKKK",
    ".....KLWWWWWWWWW",
    ".....KLLLLLLLLLL",
    "......KKKKKKKKKK",
]
HEAD_TOP = 4

# Cuello, torso y panel frontal. Empieza en la fila 20.
BODY_HALF = [
    "............KMMM",
    "........KKKKKKKK",
    "........KMKKKKKK",
    "........KMKKKKKK",
    "........KMKKKKKK",
    "........KMKKKKKK",
    "........KMKKKKKK",
    "........KLLLLLLL",
    "........KKKKKKKK",
]
BODY_TOP = 20

# La W del panel: trazos de 2 px, blanca sobre pantalla negra.
EMBLEM = [
    "WW..WW..WW",
    "WW..WW..WW",
    "WW..WW..WW",
    ".WWWWWWWW.",
    "..WW..WW..",
]
EMBLEM_POS = (11, 22)

ARM = ["KKK", "KWK", "KLK", "KWK", "KWK", "KKK"]
ARM_X = (5, 24)
ARM_Y = 22

LEG = [".KWK.", "KWWWK", "KKKKK"]
LEG_X = (10, 17)
LEG_Y = 29

EYE_X = (11, 18)
EYE_Y = 10

STATES = ("idle", "walk", "scan", "think", "sleep", "wave", "error", "boot")
STATE_MS = {"idle": 130, "walk": 100, "scan": 100, "think": 130,
            "sleep": 150, "wave": 110, "error": 90, "boot": 100}


def col(name: str) -> tuple[int, int, int, int]:
    return rgb(name) + (255,)


def _stamp(draw: ImageDraw.ImageDraw, rows: list[str], x: int, y: int) -> None:
    for dy, row in enumerate(rows):
        for dx, key in enumerate(row):
            if key != ".":
                draw.point((x + dx, y + dy), fill=col(BOT_COLORS[key]))


def _mirror(half: list[str]) -> list[str]:
    return [row + row[::-1] for row in half]


def _eyes(draw, style: str, dx: int, dy: int) -> None:
    white = col("white")
    if style == "off":
        return
    if style == "visor":
        draw.rectangle((9, 11 + dy, 22, 12 + dy), fill=white)
        return
    for eye_x in EYE_X:
        x, y = eye_x + dx, EYE_Y + dy
        if style == "closed":
            draw.line((x, y + 2, x + 2, y + 2), fill=col("mid"))
        elif style == "half":
            draw.rectangle((x, y + 1, x + 2, y + 2), fill=white)
        elif style == "happy":
            draw.point([(x, y + 2), (x + 1, y + 1), (x + 2, y + 2)], fill=white)
        elif style == "cross":
            draw.line((x, y, x + 2, y + 2), fill=white)
            draw.line((x, y + 2, x + 2, y), fill=white)
        else:
            draw.rectangle((x, y, x + 2, y + 3), fill=white)
            draw.point((x + 2, y + 3), fill=col("mid"))


def _raised_arm(draw, tilt: int) -> None:
    """Brazo derecho levantado; tilt desplaza la mano al saludar."""
    path = [(24, 23), (28, 22), (29 + tilt, 18)]
    draw.line(path, fill=col("black"), width=4)
    draw.line(path, fill=col("white"), width=2)
    x = 27 + tilt
    draw.rectangle((x, 14, x + 4, 18), fill=col("black"))
    draw.rectangle((x + 1, 15, x + 3, 17), fill=col("white"))


def draw_bot(*, eyes="open", eye_dx=0, eye_dy=0, head_dy=0, lifts=(0, 0),
             antenna="white", antenna_dx=0, emblem=True, wave=None) -> Image.Image:
    """Compone el robot (32x32, fondo transparente)."""
    img = Image.new("RGBA", (SPRITE, SPRITE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    for leg_x, lift in zip(LEG_X, lifts):
        _stamp(draw, LEG, leg_x, LEG_Y - lift)
    _stamp(draw, _mirror(BODY_HALF), 0, BODY_TOP)
    if emblem:
        _stamp(draw, EMBLEM, *EMBLEM_POS)
    _stamp(draw, ARM, ARM_X[0], ARM_Y)
    if wave is None:
        _stamp(draw, ARM, ARM_X[1], ARM_Y)

    head = Image.new("RGBA", (SPRITE, SPRITE), (0, 0, 0, 0))
    hd = ImageDraw.Draw(head)
    _stamp(hd, _mirror(HEAD_HALF), 0, HEAD_TOP)
    hd.line((20, 2, 20, 3), fill=col("mid"))          # antena ladeada
    x = 19 + antenna_dx
    hd.rectangle((x, 0, x + 3, 2), fill=col("black"))
    hd.line((x + 1, 1, x + 2, 1), fill=col(antenna))
    _eyes(hd, eyes, eye_dx, eye_dy)
    img.alpha_composite(head, (0, head_dy))

    if wave is not None:
        _raised_arm(ImageDraw.Draw(img), wave)
    return img


def _cell(bot: Image.Image) -> Image.Image:
    cell = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
    cell.alpha_composite(bot, OFFSET)
    return cell


def _glyph(draw, char: str, x: int, y: int, color: str) -> None:
    for dy, row in enumerate(MONO[char]):
        for dx, key in enumerate(row):
            if key == "#":
                draw.point((x + dx, y + dy), fill=col(color))


def idle_frames():
    """Respira, parpadea y mira de reojo."""
    frames = []
    for i in range(24):
        frames.append(_cell(draw_bot(
            eyes={18: "half", 19: "closed", 20: "half"}.get(i, "open"),
            eye_dx=1 if 8 <= i < 14 else 0,
            head_dy=1 if 12 <= i < 22 else 0,
            antenna="white" if i % 12 < 6 else "mid")))
    return frames


def walk_frames():
    cycle = [((1, 0), 0, 0), ((0, 0), 1, -1), ((0, 1), 0, 0), ((0, 0), 1, -1)]
    return [_cell(draw_bot(lifts=lifts, head_dy=bob, eye_dx=1, antenna_dx=sway))
            for lifts, bob, sway in cycle]


def scan_frames():
    """Una línea recorre el robot invirtiendo los tonos a su paso."""
    invert = {col("white"): col("mid"), col("black"): col("light"),
              col("light"): col("dark"), col("mid"): col("white"),
              col("dark"): col("light")}
    base = _cell(draw_bot(eyes="visor"))
    frames = []
    for i in range(24):
        tri = 1 - abs(2 * i / 24 - 1)
        line_y = 8 + round(tri * 30)
        frame = base.copy()
        px = frame.load()
        for y in (line_y, line_y + 1):
            for x in range(CELL):
                if px[x, y][3]:
                    px[x, y] = invert[px[x, y]]
                elif y == line_y and 1 <= x < CELL - 1 and x % 2 == 0:
                    px[x, y] = col("mid")
        draw = ImageDraw.Draw(frame)
        corner = col("white" if (i // 4) % 2 == 0 else "mid")
        for cx, sx in ((0, 1), (CELL - 1, -1)):
            for cy, sy in ((7, 1), (CELL - 1, -1)):
                draw.line((cx, cy, cx + 3 * sx, cy), fill=corner)
                draw.line((cx, cy, cx, cy + 3 * sy), fill=corner)
        frames.append(frame)
    return frames


def _bubble(draw, dots: int, idea: bool) -> None:
    draw.rectangle((27, 0, 39, 9), fill=col("mid"))
    draw.rectangle((28, 1, 38, 8), fill=col("black"))
    draw.point((29, 11), fill=col("mid"))
    if idea:
        _glyph(draw, "!", 31, 1, "white")
    else:
        for n in range(dots):
            draw.rectangle((30 + n * 3, 4, 31 + n * 3, 5), fill=col("white"))


def think_frames():
    frames = []
    for i in range(32):
        idea = 22 <= i < 29
        frame = _cell(draw_bot(
            eye_dy=0 if idea else -1, eye_dx=0 if idea else 1,
            antenna="white" if idea or i % 4 < 2 else "mid"))
        if 2 <= i < 29:
            _bubble(ImageDraw.Draw(frame), min(3, (i - 2) // 5 + 1), idea)
        frames.append(frame)
    return frames


def sleep_frames():
    z_big = ["####", "..#.", ".#..", "####"]
    z_small = ["###", ".#.", "###"]
    frames = []
    for i in range(32):
        frame = _cell(draw_bot(eyes="closed", head_dy=1 if i >= 16 else 0,
                               antenna="dark"))
        draw = ImageDraw.Draw(frame)
        for k, glyph in enumerate((z_small, z_big, z_small)):
            progress = ((i + k * 32 / 3) % 32) / 32
            x = 29 + round(progress * 7)
            y = 12 - round(progress * 12)
            color = "light" if progress < 0.7 else "mid"
            for dy, row in enumerate(glyph):
                for dx, key in enumerate(row):
                    if key == "#" and x + dx < CELL and y + dy >= 0:
                        draw.point((x + dx, y + dy), fill=col(color))
        frames.append(frame)
    return frames


def wave_frames():
    frames = []
    for i in range(16):
        tilt = (0, 1, 2, 1, 0, -1, -2, -1)[i % 8]
        frames.append(_cell(draw_bot(eyes="happy", wave=tilt,
                                     head_dy=1 if i % 8 >= 4 else 0)))
    return frames


def error_frames():
    """Fallo digital breve: ojos en cruz y franjas desplazadas."""
    frames = []
    for i in range(24):
        failing = 6 <= i < 19
        bot = _cell(draw_bot(eyes="cross" if failing else "open",
                             antenna="white" if not failing or i % 2 else "dark"))
        if failing:
            frame = bot.copy()
            for k, (top, height) in enumerate(((11, 3), (22, 2), (31, 3))):
                shift = ((i * 3 + k * 5) % 7) - 3
                strip = bot.crop((0, top, CELL, top + height))
                frame.paste((0, 0, 0, 0), (0, top, CELL, top + height))
                frame.paste(strip, (shift, top))
            draw = ImageDraw.Draw(frame)
            for k in range(6):
                x, y = (i * 11 + k * 17) % 37, (i * 5 + k * 13) % 38
                draw.line((x, y, x + 2, y), fill=col("light" if k % 2 else "mid"))
            if i % 4 < 3:
                draw.rectangle((0, 0, 8, 8), fill=col("white"))
                _glyph(draw, "!", 2, 1, "black")
            bot = frame
        frames.append(bot)
    return frames


def boot_frames():
    """Encendido: el cuerpo se dibuja, la W aparece y los ojos despiertan."""
    ready = _cell(draw_bot(eyes="happy"))
    frames = []
    for i in range(32):
        if i < 6:                       # listo (también es la vista estática)
            frame = ready.copy()
        elif i < 10:                    # apagado tipo CRT
            frame = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
            half = (18, 12, 6, 1)[i - 6]
            ImageDraw.Draw(frame).line((20 - half, 24, 19 + half, 24), fill=col("white"))
        elif i < 20:                    # se reconstruye de abajo arriba
            frame = _cell(draw_bot(eyes="off", emblem=False, antenna="dark"))
            cut = CELL - (i - 9) * 4
            frame.paste((0, 0, 0, 0), (0, 0, CELL, max(0, cut)))
            ImageDraw.Draw(frame).line((2, max(0, cut), 37, max(0, cut)), fill=col("mid"))
        elif i < 26:                    # la W se escribe columna a columna
            frame = _cell(draw_bot(eyes="off", antenna="mid"))
            width = len(EMBLEM[0])
            shown = min(width, (i - 19) * 2)
            left = OFFSET[0] + EMBLEM_POS[0]
            y = OFFSET[1] + EMBLEM_POS[1]
            if shown < width:
                ImageDraw.Draw(frame).rectangle(
                    (left + shown, y, left + width - 1, y + 4), fill=col("black"))
        else:                           # ojos
            frame = _cell(draw_bot(eyes="closed" if i < 28 else
                                   "half" if i < 30 else "open"))
        frames.append(frame)
    return frames


def all_states() -> dict[str, list[Image.Image]]:
    builders = (idle_frames, walk_frames, scan_frames, think_frames,
                sleep_frames, wave_frames, error_frames, boot_frames)
    return {name: build() for name, build in zip(STATES, builders)}


def icon(size: int = 128) -> Image.Image:
    """Retrato cuadrado del robot, con la W visible."""
    base = Image.new("RGBA", (36, 36), col("black"))
    draw = ImageDraw.Draw(base)
    draw.rectangle((0, 0, 35, 35), outline=col("mid"))
    for x, y in ((4, 5), (30, 9), (6, 28), (31, 25)):
        draw.point((x, y), fill=col("mid"))
    base.alpha_composite(draw_bot(), (2, 2))
    factor = max(1, size // 36)
    return base.resize((36 * factor, 36 * factor), Image.NEAREST)
