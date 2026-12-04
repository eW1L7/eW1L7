#!/usr/bin/env python3
"""Comprueba el proyecto antes de subirlo.

    python scripts/verify_assets.py
"""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageChops

import ewill_bot
from pixel_theme import PALETTE, rgb

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
USER = "eW1L7"
MAX_GIF_KB = 1024
ALLOWED = {rgb(name) for name in PALETTE}
SCRIPT_INPUTS = {"ewill-bot-sprite.png", "ewill-bot-sprite.json"}
errors: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def readme_paths() -> set[str]:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    return set(re.findall(r'(?:src|srcset)="\./([^"]+)"', text))


def check_readme() -> None:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    paths = readme_paths()
    for path in sorted(paths):
        check((ROOT / path).is_file(), f"README: falta {path}")
    check(not re.search(r'(?:src|srcset)="https?:', text),
          "README: carga imágenes de un servicio externo")
    for tag in ("<script", "<iframe", "<style", " style=", " class="):
        check(tag not in text, f"README: GitHub eliminaría '{tag.strip()}'")
    print(f"README: {len(paths)} rutas relativas revisadas")


def check_identity() -> None:
    """Todo enlace a github.com debe pertenecer a la cuenta correcta."""
    files = [ROOT / "README.md", ROOT / "README_SETUP.md",
             *ROOT.glob("scripts/*.py"), *ROOT.glob(".github/workflows/*.yml")]
    links = 0
    for path in files:
        text = path.read_text(encoding="utf-8")
        for owner in re.findall(r"(?:https://|git@)github\.com[/:]([A-Za-z0-9-]+)", text):
            links += 1
            check(owner == USER, f"{path.name}: enlace a otra cuenta ({owner})")
    print(f"Identidad: {links} enlaces a github.com/{USER}")


def check_orphans() -> None:
    used = readme_paths()
    for path in sorted(ASSETS.rglob("*")):
        if path.is_file() and path.name not in SCRIPT_INPUTS:
            relative = path.relative_to(ROOT).as_posix()
            check(relative in used, f"huérfano: {relative}")


def changed(a: Image.Image, b: Image.Image) -> int:
    diff = ImageChops.difference(a, b).convert("L")
    return sum(diff.histogram()[1:])


def colors_of(image: Image.Image) -> set[tuple]:
    rgba = image.convert("RGBA")
    return {color[:3] for _, color in rgba.getcolors(rgba.width * rgba.height)
            if color[3]}


def check_gifs() -> None:
    print(f"\n{'GIF':28} {'tamaño':>10} {'frames':>6} {'KB':>5}  bucle")
    for path in sorted(ASSETS.glob("*.gif")):
        with Image.open(path) as image:
            loop = image.info.get("loop")
            frames = []
            for index in range(getattr(image, "n_frames", 1)):
                image.seek(index)
                frames.append(image.convert("RGB"))
        size_kb = path.stat().st_size / 1024
        used = set().union(*(colors_of(f) for f in frames))
        check(len(frames) > 1, f"{path.name}: un solo fotograma")
        check(loop == 0, f"{path.name}: no repite indefinidamente")
        check(size_kb <= MAX_GIF_KB, f"{path.name}: pesa {size_kb:.0f} KB")
        check(used <= ALLOWED, f"{path.name}: colores fuera de la paleta")
        # El cambio último->primero debe ser comparable a los internos (+25 %).
        steps = [changed(a, b) for a, b in zip(frames, frames[1:])]
        smooth = changed(frames[-1], frames[0]) <= max(steps, default=0) * 1.25
        check(smooth, f"{path.name}: salto brusco al repetir")
        size = f"{frames[0].width}x{frames[0].height}"
        print(f"{path.name:28} {size:>10} {len(frames):>6} {size_kb:>5.0f}  "
              f"{'continuo' if smooth else 'REVISAR'}")


def check_images() -> None:
    for path in sorted(ASSETS.glob("*.png")):
        with Image.open(path) as image:
            check(colors_of(image) <= ALLOWED,
                  f"{path.name}: colores fuera de la paleta")
    svgs = sorted(ASSETS.rglob("*.svg"))
    for path in svgs:
        source = path.read_text(encoding="utf-8")
        try:
            ET.fromstring(source)
        except ET.ParseError as error:
            errors.append(f"{path.name}: SVG no válido ({error})")
        fills = set(re.findall(r'fill="([^"]+)"', source))
        check(fills <= set(PALETTE.values()),
              f"{path.name}: colores fuera de la paleta")
        check("<script" not in source, f"{path.name}: contiene scripts")
    print(f"\nSVG: {len(svgs)} archivos revisados")


def has_w(frame: Image.Image) -> bool:
    """Busca la W exacta (blanco sobre negro) en un fotograma."""
    white, black = rgb("white") + (255,), rgb("black") + (255,)
    expected = bytes(channel for row in ewill_bot.EMBLEM for key in row
                     for channel in (white if key == "W" else black))
    w, h = len(ewill_bot.EMBLEM[0]), len(ewill_bot.EMBLEM)
    return any(frame.crop((x, y, x + w, y + h)).tobytes() == expected
               for y in range(frame.height - h + 1)
               for x in range(frame.width - w + 1))


def check_mascot() -> None:
    sheet = Image.open(ASSETS / "ewill-bot-sprite.png").convert("RGBA")
    cell = ewill_bot.CELL
    print("\nW del robot (fotogramas con la W íntegra):")
    # En scan, error y boot la W se altera a propósito durante el efecto.
    partial = {"scan", "error", "boot"}
    for row, (state, sprites) in enumerate(ewill_bot.all_states().items()):
        frames = [sheet.crop((i * cell, row * cell, (i + 1) * cell, (row + 1) * cell))
                  for i in range(len(sprites))]
        found = sum(has_w(f) for f in frames)
        minimum = len(frames) // 3 if state in partial else len(frames)
        check(found >= minimum, f"sprite sheet: falta la W en {state}")
        print(f"  {state:6} {found}/{len(frames)}")


def main() -> int:
    check_readme()
    check_identity()
    check_orphans()
    check_gifs()
    check_images()
    check_mascot()
    if errors:
        print("\nPROBLEMAS:\n- " + "\n- ".join(errors))
        return 1
    print("\nTodo correcto.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
