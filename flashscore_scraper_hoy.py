#!/usr/bin/env python3
"""Extrae partidos del día desde Flashscore España.

Uso rápido:
  python flashscore_scraper_hoy.py

Salida por defecto:
  resultados/partidos_hoy_YYYYMMDD.json
"""

from __future__ import annotations

import argparse
import csv
import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Sequence

SPORT_URLS = {
    "futbol": "https://www.flashscore.es/futbol/",
    "baloncesto": "https://www.flashscore.es/baloncesto/",
    "tenis": "https://www.flashscore.es/tenis/",
    "hockey": "https://www.flashscore.es/hockey/",
    "all": "https://www.flashscore.es/",
}


@dataclass
class Partido:
    deporte: str
    torneo: str
    hora: str
    local: str
    visitante: str
    marcador_local: str
    marcador_visitante: str
    estado: str


def output_por_defecto(fmt: str) -> Path:
    hoy = datetime.now(timezone.utc).strftime("%Y%m%d")
    return Path("resultados") / f"partidos_hoy_{hoy}.{fmt}"


def _click_if_visible(page, selectors: Sequence[str]) -> None:
    for selector in selectors:
        locator = page.locator(selector)
        if locator.count() > 0 and locator.first.is_visible():
            locator.first.click(timeout=2000)
            return


def preparar_pagina(page) -> None:
    page.wait_for_timeout(1200)
    _click_if_visible(
        page,
        [
            "#onetrust-accept-btn-handler",
            "button:has-text('Aceptar')",
            "button:has-text('Acepto')",
            "button:has-text('Accept')",
        ],
    )
    _click_if_visible(
        page,
        [
            "button[data-day='today']",
            "button:has-text('Hoy')",
            "a:has-text('Hoy')",
            "button:has-text('TODAY')",
        ],
    )
    page.wait_for_timeout(1500)


def extraer_partidos(page, deporte: str) -> List[Partido]:
    page.wait_for_selector(".event__match, .event__titleBox", timeout=15000)
    rows = page.locator(".event__match")
    partidos: List[Partido] = []

    for i in range(rows.count()):
        row = rows.nth(i)
        torneo = ""
        titlebox = row.locator("xpath=preceding::div[contains(@class,'event__titleBox')][1]")
        if titlebox.count() > 0:
            torneo = titlebox.first.inner_text().strip()

        def texto(selector: str) -> str:
            loc = row.locator(selector)
            return loc.first.inner_text().strip() if loc.count() else ""

        partidos.append(
            Partido(
                deporte=deporte,
                torneo=torneo,
                hora=texto(".event__time"),
                local=texto(".event__participant--home"),
                visitante=texto(".event__participant--away"),
                marcador_local=texto(".event__score--home"),
                marcador_visitante=texto(".event__score--away"),
                estado=texto(".event__stage, .event__status"),
            )
        )

    return partidos


def guardar_json(partidos: List[Partido], path: Path, sport: str, source_url: str) -> None:
    payload = {
        "scraped_at_utc": datetime.now(timezone.utc).isoformat(),
        "sport": sport,
        "source": source_url,
        "total": len(partidos),
        "partidos": [asdict(p) for p in partidos],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def guardar_csv(partidos: List[Partido], path: Path) -> None:
    campos = [
        "deporte",
        "torneo",
        "hora",
        "local",
        "visitante",
        "marcador_local",
        "marcador_visitante",
        "estado",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=campos)
        writer.writeheader()
        for partido in partidos:
            writer.writerow(asdict(partido))


def run(sport: str, output: Path, fmt: str, headless: bool) -> int:
    try:
        from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
        from playwright.sync_api import sync_playwright
    except ModuleNotFoundError:
        print("Falta dependencia: playwright")
        print("Instala con:")
        print("  pip install playwright")
        print("  playwright install chromium")
        return 3

    url = SPORT_URLS[sport]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        page = browser.new_page()
        page.goto(url, wait_until="domcontentloaded", timeout=45000)

        try:
            preparar_pagina(page)
            partidos = extraer_partidos(page, sport)
        except PlaywrightTimeoutError:
            print("No se pudieron cargar partidos a tiempo. Reintenta en unos segundos.")
            browser.close()
            return 2

        if fmt == "json":
            guardar_json(partidos, output, sport=sport, source_url=url)
        else:
            guardar_csv(partidos, output)

        browser.close()

    print(f"Partidos extraídos: {len(partidos)}")
    print(f"Resultado guardado en: {output.resolve()}")
    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Scraper de partidos del día en Flashscore ES")
    parser.add_argument("--sport", choices=sorted(SPORT_URLS), default="futbol")
    parser.add_argument("--format", choices=["json", "csv"], default="json")
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--headed", action="store_true", help="Muestra navegador")
    args = parser.parse_args()
    if args.output is None:
        args.output = output_por_defecto(args.format)
    return args


if __name__ == "__main__":
    args = parse_args()
    raise SystemExit(run(args.sport, args.output, args.format, headless=not args.headed))
