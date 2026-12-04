"""MY BOOKSHELF: cinco portadas conceptuales originales y su estantería."""
from __future__ import annotations

import math
import random
from dataclasses import dataclass

from PIL import Image, ImageDraw

from ewill_bot import col
from gifkit import canvas, centered, crt_texture, text
from pixel_theme import wrap

ART_W, ART_H = 60, 50
BAYER = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))


@dataclass(frozen=True)
class Book:
    title: str
    author: str
    cover_title: tuple[str, ...]
    cover_author: tuple[str, ...]
    paper: str
    ink: str
    art: str


BOOKS = (
    Book("Ensayo sobre la ceguera", "José Saramago",
         ("ENSAYO", "SOBRE LA", "CEGUERA"), ("JOSÉ", "SARAMAGO"),
         "white", "black", "blindness"),
    Book("1984", "George Orwell",
         ("1984",), ("GEORGE", "ORWELL"), "coal", "white", "thirteen"),
    Book("El extraño caso del doctor Jekyll y el señor Hyde",
         "Robert Louis Stevenson",
         ("EL EXTRAÑO", "CASO DEL", "DOCTOR", "JEKYLL Y EL", "SEÑOR HYDE"),
         ("ROBERT", "LOUIS", "STEVENSON"), "light", "black", "double"),
    Book("Noches blancas", "Fiódor Dostoyevski",
         ("NOCHES", "BLANCAS"), ("FIÓDOR", "DOSTOYEVSKI"),
         "black", "white", "bridge"),
    Book("Poesía completa", "Alejandra Pizarnik",
         ("POESÍA", "COMPLETA"), ("ALEJANDRA", "PIZARNIK"),
         "white", "black", "cage"),
)


# --------------------------------------------------------------------------
# Ilustraciones originales, una idea por libro
# --------------------------------------------------------------------------
def _blindness(d: ImageDraw.ImageDraw) -> None:
    """Una niebla blanca que va borrando a una fila de personas."""
    for x in range(6, 56, 11):
        d.rectangle((x, 25, x + 3, 28), fill=col("white"))
        d.rectangle((x - 1, 30, x + 4, 40), fill=col("light"))
        d.line((x, 41, x, 46), fill=col("light"))
        d.line((x + 3, 41, x + 3, 46), fill=col("light"))
    for y in range(ART_H):
        for x in range(ART_W):
            density = (x - 12) / 40 + 0.15 * math.sin(y / 5)
            if density * 16 > BAYER[y % 4][x % 4]:
                d.point((x, y), fill=col("white"))


def _thirteen(d: ImageDraw.ImageDraw) -> None:
    """Un reloj con trece horas."""
    cx, cy = 30, 25
    d.ellipse((cx - 23, cy - 23, cx + 23, cy + 23), outline=col("white"))
    d.ellipse((cx - 21, cy - 21, cx + 21, cy + 21), outline=col("mid"))
    for k in range(13):
        a = 2 * math.pi * k / 13 - math.pi / 2
        inner = 14 if k == 0 else 16
        d.line((cx + round(inner * math.cos(a)), cy + round(inner * math.sin(a)),
                cx + round(19 * math.cos(a)), cy + round(19 * math.sin(a))),
               fill=col("white"))
    d.line((cx, cy, cx, cy - 12), fill=col("white"), width=2)
    d.line((cx, cy, cx + 8, cy + 5), fill=col("light"))
    d.rectangle((cx - 1, cy - 1, cx + 1, cy + 1), fill=col("white"))


def _double(d: ImageDraw.ImageDraw) -> None:
    """Una sola silueta partida en dos mitades opuestas."""
    d.rectangle((0, 0, 29, ART_H), fill=col("white"))
    d.rectangle((30, 0, ART_W, ART_H), fill=col("black"))
    left_head = [(30, 8), (24, 9), (20, 14), (20, 24), (25, 30), (25, 34),
                 (14, 38), (11, 50), (30, 50)]
    right_head = [(30, 8), (37, 6), (38, 12), (43, 13), (39, 18), (44, 24),
                  (37, 26), (36, 30), (35, 34), (48, 36), (45, 42), (52, 50),
                  (30, 50)]
    d.polygon(left_head, fill=col("black"))
    d.polygon(right_head, fill=col("white"))
    d.rectangle((23, 18, 26, 19), fill=col("white"))
    d.line((33, 17, 37, 19), fill=col("black"), width=2)
    d.line((29, 0, 29, ART_H), fill=col("mid"))


def _bridge(d: ImageDraw.ImageDraw) -> None:
    """Un puente, un farol y dos personas en una noche clara."""
    for y in range(31):
        for x in range(ART_W):
            if (31 - y) / 40 * 16 < BAYER[y % 4][x % 4] - 5:
                d.point((x, y), fill=col("light"))
            else:
                d.point((x, y), fill=col("dark"))
    for x, y in ((8, 6), (22, 3), (40, 9), (52, 4), (31, 13)):
        d.point((x, y), fill=col("white"))
    d.rectangle((0, 31, ART_W, 36), fill=col("black"))
    d.line((0, 30, ART_W, 30), fill=col("white"))
    d.rectangle((0, 37, ART_W, ART_H), fill=col("black"))
    d.rectangle((0, 31, ART_W, 36), fill=col("mid"))
    d.pieslice((13, 33, 47, 55), 180, 360, fill=col("black"), outline=col("white"))
    for x in range(2, 60, 6):
        d.line((x, 26, x, 30), fill=col("mid"))
    d.line((0, 26, ART_W, 26), fill=col("mid"))
    d.line((49, 10, 49, 29), fill=col("black"), width=2)
    d.rectangle((47, 7, 51, 11), fill=col("white"), outline=col("black"))
    for x, h in ((23, 12), (30, 10)):
        d.rectangle((x, 30 - h, x + 2, 30 - h + 2), fill=col("black"))
        d.rectangle((x - 1, 33 - h, x + 3, 29), fill=col("black"))
    for y, a, b in ((40, 4, 16), (43, 40, 55), (46, 20, 33), (48, 6, 12)):
        d.line((a, y, b, y), fill=col("mid"))


def _cage(d: ImageDraw.ImageDraw) -> None:
    """Una jaula abierta y un pájaro que se va hacia la noche."""
    d.rectangle((0, 0, ART_W, ART_H), fill=col("black"))
    d.ellipse((43, 4, 54, 15), fill=col("white"))
    d.ellipse((47, 2, 58, 13), fill=col("black"))
    d.arc((6, 10, 32, 34), 180, 360, fill=col("white"))
    d.line((19, 6, 19, 10), fill=col("white"))
    for x in (6, 11, 15, 19):
        d.line((x, 21 if x == 6 else 13, x, 44), fill=col("light"))
    d.line((32, 22, 32, 26), fill=col("light"))
    d.line((32, 40, 32, 44), fill=col("light"))
    d.line((5, 22, 33, 22), fill=col("mid"))
    d.rectangle((4, 44, 34, 46), fill=col("white"))
    d.line((32, 27, 40, 31), fill=col("light"))           # puerta abierta
    d.line((40, 31, 40, 44), fill=col("light"))
    bird = ["w.....w", "ww...ww", ".wwwww.", "..www..", "...w..."]
    for dy, row in enumerate(bird):
        for dx, key in enumerate(row):
            if key == "w":
                d.point((41 + dx, 19 + dy), fill=col("white"))
    for x, y in ((10, 4), (28, 3), (55, 27), (50, 38)):
        d.point((x, y), fill=col("mid"))


_ART = {"blindness": _blindness, "thirteen": _thirteen, "double": _double,
        "bridge": _bridge, "cage": _cage}


def artwork(book: Book) -> Image.Image:
    img = canvas(ART_W, ART_H)
    _ART[book.art](ImageDraw.Draw(img))
    return img


# --------------------------------------------------------------------------
# Composición
# --------------------------------------------------------------------------
def _physical_book(draw, x: int, y: int, w: int, h: int, paper: str) -> None:
    """Tapa, lomo con nervios y canto de las hojas."""
    draw.rectangle((x, y, x + w - 1, y + h - 1), fill=col(paper),
                   outline=col("mid"))
    spine = "mid" if paper in ("white", "light") else "dark"
    draw.rectangle((x + 1, y + 1, x + 4, y + h - 2), fill=col(spine))
    for band in (y + 12, y + 16, y + h - 18, y + h - 14):
        draw.line((x + 1, band, x + 4, band), fill=col("white"))
    for px in range(x + w, x + w + 3):
        shade = "light" if (px - x - w) % 2 == 0 else "mid"
        draw.line((px, y + 2, px, y + h - 1), fill=col(shade))


def cover(number: int, book: Book) -> Image.Image:
    """Portada completa de 78x176 píxeles lógicos."""
    width, height = 78, 176
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    _physical_book(d, 0, 0, width - 3, height, book.paper)
    inner_left, inner = 6, width - 3 - 7
    centered(d, inner, 5, f"{number:02d}", book.ink, left=inner_left)
    d.line((8, 15, width - 7, 15), fill=col(book.ink))
    img.paste(artwork(book), (10, 19))
    d.rectangle((9, 18, 70, 69), outline=col(book.ink))
    if book.title == "1984":
        centered(d, inner, 88, "1984", book.ink, 2, left=inner_left)
    else:
        for i, line in enumerate(book.cover_title):
            centered(d, inner, 78 + i * 11, line, book.ink, left=inner_left)
    top = height - 3 - len(book.cover_author) * 10
    for i, line in enumerate(book.cover_author):
        shade = "mid" if book.paper in ("white", "coal", "black") else "dark"
        centered(d, inner, top + i * 10, line, shade, left=inner_left)
    return img


def _plank(d, y: int, width: int) -> None:
    d.rectangle((3, y, width - 4, y + 2), fill=col("light"))
    d.rectangle((3, y + 3, width - 4, y + 6), fill=col("mid"))
    rng = random.Random(7)
    for _ in range(width // 3):
        x = rng.randrange(5, width - 12)
        d.line((x, y + 4, x + rng.randrange(2, 7), y + 4), fill=col("dark"))


def shelf_frames(total: int = 50):
    width, height = 423, 200
    covers = [cover(i + 1, book) for i, book in enumerate(BOOKS)]
    base = canvas(width, height)
    crt_texture(base, seed=5)
    d = ImageDraw.Draw(base)
    d.rectangle((0, 0, width - 1, height - 1), outline=col("dark"))
    _plank(d, 189, width)

    frames = []
    for t in range(total):
        img = base.copy()
        d = ImageDraw.Draw(img)
        chosen = t * len(BOOKS) // total
        for i, art in enumerate(covers):
            x = 7 + i * 83
            lift = 6 if i == chosen else 0
            img.alpha_composite(art, (x, 13 - lift))
            if i == chosen:
                tip = x + 37
                bob = 1 if (t % 10) >= 5 else 0
                for k in range(3):
                    d.line((tip - 2 + k, 1 + k + bob, tip + 2 - k, 1 + k + bob),
                           fill=col("white"))
        frames.append(img)
    return frames


def index_frames(total: int = 50):
    """Versión móvil: fichas de biblioteca, una por fila."""
    width, row = 195, 72
    height = row * len(BOOKS) + 6
    base = canvas(width, height)
    crt_texture(base, seed=6)
    d = ImageDraw.Draw(base)
    d.rectangle((0, 0, width - 1, height - 1), outline=col("dark"))
    for i, book in enumerate(BOOKS):
        y = 6 + i * row
        _physical_book(d, 5, y, 70, 60, book.paper)
        base.paste(artwork(book), (12, y + 5))
        lines = wrap(book.title, 18)
        text(d, 85, y + 2, f"{i + 1:02d}", "mid")
        for k, line in enumerate(lines):
            text(d, 85, y + 15 + k * 10, line, "white")
        for k, line in enumerate(wrap(book.author, 18)):
            text(d, 85, y + 18 + (len(lines) + k) * 10, line, "mid")

    frames = []
    for t in range(total):
        img = base.copy()
        d = ImageDraw.Draw(img)
        y = 6 + (t * len(BOOKS) // total) * row
        d.rectangle((3, y - 2, 79, y + 61), outline=col("white"))
        if t % 10 < 6:
            text(d, 101, y + 2, "<", "white")
        frames.append(img)
    return frames
