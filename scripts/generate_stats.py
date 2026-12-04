#!/usr/bin/env python3
"""Tarjetas SVG con las estadísticas reales de la cuenta eW1L7.

Consulta la API GraphQL oficial de GitHub y escribe cuatro archivos en
assets/stats/. Si todavía hay poca actividad lo dice en lugar de rellenar.
Solo usa la biblioteca estándar.

    GITHUB_TOKEN=... python scripts/generate_stats.py
    python scripts/generate_stats.py --placeholder   # tarjetas sin datos

En GitHub lo ejecuta .github/workflows/update-stats.yml.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

from pixel_theme import (svg_document, svg_rect, svg_text, svg_window,
                         text_width)

ROOT = Path(__file__).resolve().parent.parent
API_URL = "https://api.github.com/graphql"
USER = "eW1L7"  # las tarjetas solo pueden pertenecer a esta cuenta
STARTER_LIMIT = 20  # con menos contribuciones no se calculan rachas

QUERY = """
query($login: String!, $cursor: String) {
  user(login: $login) {
    login
    followers { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    repositories(first: 100, after: $cursor, ownerAffiliations: OWNER,
                 isFork: false, privacy: PUBLIC) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        name
        stargazerCount
        languages(first: 20, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date weekday contributionCount contributionLevel } }
      }
    }
  }
}
"""

# --------------------------------------------------------------------------
# Datos
# --------------------------------------------------------------------------
def graphql(token: str, variables: dict) -> dict:
    request = urllib.request.Request(
        API_URL,
        data=json.dumps({"query": QUERY, "variables": variables}).encode(),
        headers={"Authorization": f"Bearer {token}",
                 "Content-Type": "application/json",
                 "User-Agent": "ewill-profile-stats"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if payload.get("errors"):
        raise RuntimeError("; ".join(e["message"] for e in payload["errors"]))
    if not payload.get("data", {}).get("user"):
        raise RuntimeError(f"No existe el usuario {variables['login']!r}")
    return payload["data"]["user"]


def fetch(token: str, login: str) -> dict:
    """Descarga el perfil, recorriendo todas las páginas de repositorios."""
    user = graphql(token, {"login": login, "cursor": None})
    page = user["repositories"]["pageInfo"]
    while page["hasNextPage"]:
        more = graphql(token, {"login": login, "cursor": page["endCursor"]})
        user["repositories"]["nodes"] += more["repositories"]["nodes"]
        page = more["repositories"]["pageInfo"]
    return user


def streaks(days: list[dict]) -> tuple[int, int]:
    """Devuelve (racha actual, racha más larga) dentro del calendario."""
    longest = run = 0
    for day in days:
        run = run + 1 if day["contributionCount"] else 0
        longest = max(longest, run)
    recent = list(reversed(days))
    if recent and not recent[0]["contributionCount"]:
        recent = recent[1:]  # hoy todavía puede tener actividad
    current = 0
    for day in recent:
        if not day["contributionCount"]:
            break
        current += 1
    return current, longest


def top_languages(user: dict, limit: int = 3) -> list[tuple[str, float]]:
    """Porcentaje por bytes de código en repositorios públicos propios.

    Se omite el repositorio del perfil: sus scripts son decoración y no
    deben presentarse como lenguajes del usuario.
    """
    totals: dict[str, int] = {}
    for repo in user["repositories"]["nodes"]:
        if repo["name"].lower() == user["login"].lower():
            continue
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            totals[name] = totals.get(name, 0) + edge["size"]
    total = sum(totals.values())
    if not total:
        return []
    ranked = sorted(totals.items(), key=lambda item: -item[1])
    result = [(name, size / total * 100) for name, size in ranked[:limit]]
    rest = sum(size for _, size in ranked[limit:])
    if rest:
        result.append(("Other", rest / total * 100))
    return result


# --------------------------------------------------------------------------
# Tarjetas SVG
# --------------------------------------------------------------------------
LANGUAGE_COLORS = ["white", "light", "mid", "dark"]


def card(width: int, height: int, title: str, body: str) -> str:
    content = (svg_window(width, height)
               + svg_rect(12, 12, width - 24, 24, "white")
               + svg_text(title, 20, 17, 2, "black")
               + body)
    return svg_document(width, height, f"{title.title()} de {USER}", content)


def centered(text: str, width: int, y: int, color: str) -> str:
    return svg_text(text, (width - text_width(text, 2)) // 2, y, 2, color)


def message(width: int, middle: int, headline: str, detail: str) -> str:
    return (centered(headline, width, middle - 18, "white")
            + centered(detail, width, middle + 10, "mid"))


def is_starting(user: dict) -> bool:
    calendar = user["contributionsCollection"]["contributionCalendar"]
    return calendar["totalContributions"] < STARTER_LIMIT


def stats_card(user: dict) -> str:
    repos = user["repositories"]
    rows = [
        ("Public repos", repos["totalCount"]),
        ("Stars received", sum(r["stargazerCount"] for r in repos["nodes"])),
        ("Commits (1 year)", user["contributionsCollection"]["totalCommitContributions"]),
        ("Pull requests", user["pullRequests"]["totalCount"]),
        ("Issues", user["issues"]["totalCount"]),
        ("Followers", user["followers"]["totalCount"]),
    ]
    starting = is_starting(user)
    if starting:
        rows = [row for row in rows if row[1]]  # sin una columna de ceros
    body = ""
    if not rows:
        body = message(410, 124, "BUILDING MY FIRST STEPS", "Nothing to count yet.")
    else:
        step = 22 if starting else 25
        for i, (label, value) in enumerate(rows):
            y = 50 + i * step
            number = f"{value:,}"
            body += svg_text(label, 20, y, 2, "light")
            body += svg_text(number, 390 - text_width(number, 2), y, 2, "white")
        if starting:
            body += svg_rect(20, 178, 370, 2, "dark")
            body += centered("JUST GETTING STARTED", 410, 188, "mid")
    return card(410, 214, "GITHUB STATS", body)


def languages_card(languages: list[tuple[str, float]]) -> str:
    if not languages:
        body = message(410, 124, "NO DATA TO DISPLAY YET", "No public code so far.")
        return card(410, 214, "TOP LANGUAGES", body)
    body, x = svg_rect(18, 52, 374, 18, "mid") + svg_rect(19, 53, 372, 16, "black"), 20.0
    for i, (_, share) in enumerate(languages):
        width = 370 * share / 100
        body += svg_rect(round(x, 2), 54, round(width, 2), 14, LANGUAGE_COLORS[i])
        x += width
    for i, (name, share) in enumerate(languages):
        y = 90 + i * 28
        label = name if len(name) <= 20 else name[:19] + "."
        value = f"{share:.1f}%"
        body += svg_rect(20, y, 14, 14, "mid")
        body += svg_rect(21, y + 1, 12, 12, LANGUAGE_COLORS[i])
        body += svg_text(label, 44, y, 2, "white")
        body += svg_text(value, 390 - text_width(value, 2), y, 2, "light")
    return card(410, 214, "TOP LANGUAGES", body)


def day_cell(x: int, y: int, level: str) -> str:
    """El nivel se distingue por tono: apagado, gris, claro y blanco."""
    if level == "NONE":
        return svg_rect(x, y, 12, 12, "dark")
    if level == "FIRST_QUARTILE":
        return svg_rect(x, y, 12, 12, "mid")
    if level == "SECOND_QUARTILE":
        return svg_rect(x, y, 12, 12, "light")
    cell = svg_rect(x, y, 12, 12, "white")
    if level == "THIRD_QUARTILE":
        cell += svg_rect(x + 4, y + 4, 4, 4, "mid")
    return cell


def contributions_card(user: dict, today: dt.date, mobile: bool = False) -> str:
    """Mapa de calor. La versión móvil muestra las últimas 26 semanas."""
    calendar = user["contributionsCollection"]["contributionCalendar"]
    weeks = calendar["weeks"][-53:]
    total = calendar["totalContributions"]
    width = 410 if mobile else 846
    height = 248 if mobile else 214
    if not total:
        body = message(width, height // 2 + 14, "BUILDING MY FIRST STEPS",
                       "No contributions to display yet.")
        return card(width, height, "CONTRIBUTIONS", body)

    shown = weeks[-26:] if mobile else weeks
    noun = "contribution" if total == 1 else "contributions"
    headline = f"{total:,} {noun} / year"
    body = svg_text(headline, 20, 46, 2, "light")
    left = (width - (len(shown) * 15 - 3)) // 2
    for column, week in enumerate(shown):
        for day in week["contributionDays"]:
            body += day_cell(left + column * 15, 70 + day["weekday"] * 15,
                             day["contributionLevel"])
    if is_starting(user):
        note = "JUST GETTING STARTED"
    else:
        current, longest = streaks(
            [day for week in weeks for day in week["contributionDays"]])
        note = f"Streak {current}d   Best {longest}d"
    synced = f"Sync {today.isoformat()}"
    body += svg_text(note, 20, 186, 2, "white")
    if mobile:
        body += svg_text(synced, 20, 214, 2, "mid")
    else:
        body += svg_text(synced, width - 20 - text_width(synced, 2), 186, 2, "mid")
    return card(width, height, "CONTRIBUTIONS", body)


def render(user: dict | None, today: dt.date) -> dict[str, str]:
    if user is None:
        def empty(width: int, height: int, title: str) -> str:
            return card(width, height, title, message(
                width, height // 2 + 14, "NO DATA TO DISPLAY YET",
                "Waiting for first sync."))
        return {
            "github-stats.svg": empty(410, 214, "GITHUB STATS"),
            "top-languages.svg": empty(410, 214, "TOP LANGUAGES"),
            "contributions.svg": empty(846, 214, "CONTRIBUTIONS"),
            "contributions-mobile.svg": empty(410, 248, "CONTRIBUTIONS"),
        }
    return {
        "github-stats.svg": stats_card(user),
        "top-languages.svg": languages_card(top_languages(user)),
        "contributions.svg": contributions_card(user, today),
        "contributions-mobile.svg": contributions_card(user, today, mobile=True),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=ROOT / "assets" / "stats")
    parser.add_argument("--placeholder", action="store_true",
                        help="escribir tarjetas sin datos")
    args = parser.parse_args()

    user = None
    if not args.placeholder:
        token = os.getenv("GITHUB_TOKEN")
        if not token:
            print("Falta la variable GITHUB_TOKEN.", file=sys.stderr)
            return 1
        try:
            user = fetch(token, USER)
            if user["login"].casefold() != USER.casefold():
                raise RuntimeError(f"La API devolvió otra cuenta: {user['login']}")
        except (urllib.error.URLError, RuntimeError, TimeoutError) as error:
            # No se sobrescribe nada: se conservan las últimas tarjetas válidas.
            print(f"No se pudieron obtener los datos: {error}", file=sys.stderr)
            return 1

    # Primero se construyen todas las tarjetas y después se escriben.
    cards = render(user, dt.datetime.now(dt.timezone.utc).date())
    args.out.mkdir(parents=True, exist_ok=True)
    for name, content in cards.items():
        (args.out / name).write_text(content, encoding="utf-8")
        print(f"  {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
