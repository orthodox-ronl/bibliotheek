"""Zoekt in de gebouwde site representatieve pagina's per kenmerk.

Zo hoeven de tests geen vaste adressen te kennen: ze testen steeds pagina's
waar de te testen knop echt op staat.
"""

from __future__ import annotations

import os
import re
from functools import lru_cache

from conftest import SITE_DIR

KENMERKEN: dict[str, re.Pattern[str]] = {
    # Beide transliteratieknoppen werken op de pagina.
    "translit": re.compile(r"data-translit-beschikbaar=[\"']latn cyrl[\"']"),
    # Een richting (of allebei) is doorgestreept.
    "translit-zonder-latn": re.compile(r"data-translit-nvt=[\"']?latn"),
    "translit-zonder-cyrl": re.compile(r"data-translit-nvt=[\"']?cyrl"),
    "translit-geen": re.compile(r"data-translit-nvt=[\"']?geen"),
    # De knoppen Noten / Noten + VSA in het menu {}.
    "schermstand": re.compile(r"data-schermstand=[\"']?noten"),
    # Elk blad waarop de eigen muziekrenderer een Noten-paneel heeft (ook koormappen).
    "schermpaneel": re.compile(r"data-scherm=[\"']?noten"),
    "schermstand-svg-knop": re.compile(r"data-schermstand-switch"),
    # de oefenspeler heeft een eigen, verborgen Inzet-knop: die test test_oefenspeler.py
    "inzet": re.compile(r"data-inzet-(?:src|midi)="),
    "inzetregel": re.compile(r"data-inzetregel-keuze"),
    "audio": re.compile(r"score-audio-play"),
    "oefenspeler-link": re.compile(r"oefenspeler-play"),
    "kopieer": re.compile(r"kopieer-knop"),
    "tabs": re.compile(r"data-tabs"),
    "niveau": re.compile(r"niveau-blok"),
    "uitleg": re.compile(r"class=[\"']?[^>\"']*(?<![\w-])uitleg\b"),
    "commandos": re.compile(r"class=[\"']?[^>\"']*\bcommandos\b"),
    "bronnen": re.compile(r"score-bron-show"),
    "oefenmenu": re.compile(r"score-oefen-tip-trigger"),
    "boom": re.compile(r"catalogus-boom-branch"),
    "download": re.compile(r"data-pagina-pdf-download"),
    "standpdf": re.compile(r"data-stand-pdfs="),
    "oefenspeler": re.compile(r"id=[\"']?oefenspeler[\"'> ]"),
}


@lru_cache(maxsize=1)
def alle_paginas() -> tuple[str, ...]:
    """Alle paginaadressen ('/a/b/'), gesorteerd."""
    if not SITE_DIR.is_dir():
        return ()
    uit = []
    for f in SITE_DIR.rglob("index.html"):
        rel = f.parent.relative_to(SITE_DIR).as_posix()
        adres = "/" if rel == "." else f"/{rel}/"
        if not _redirect(_tekst(adres)):
            uit.append(adres)
    return tuple(sorted(uit))


def _tekst(adres: str) -> str:
    rel = adres.strip("/")
    f = SITE_DIR / rel / "index.html" if rel else SITE_DIR / "index.html"
    try:
        return f.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _redirect(tekst: str) -> bool:
    """Hugo-aliassen zijn kleine doorverwijspagina's: niet interessant."""
    return len(tekst) < 600 and "http-equiv=refresh" in tekst.replace('"', "")


@lru_cache(maxsize=None)
def paginas_met(kenmerk: str, n: int = 3, en: tuple[str, ...] = ()) -> tuple[str, ...]:
    """Maximaal n pagina's met dit kenmerk (en eventueel ook de kenmerken in `en`),
    gespreid over de site (begin, midden, eind)."""
    patronen = [KENMERKEN[kenmerk]] + [KENMERKEN[k] for k in en]
    gevonden = []
    for adres in alle_paginas():
        t = _tekst(adres)
        if all(p.search(t) for p in patronen):
            gevonden.append(adres)
    if len(gevonden) <= n:
        return tuple(gevonden)
    stap = (len(gevonden) - 1) / (n - 1) if n > 1 else 0
    return tuple(gevonden[round(i * stap)] for i in range(n))


def params(kenmerk: str, n: int = 3, en: tuple[str, ...] = ()):
    """pytest-parameters; ontbreekt het kenmerk in deze build, dan wordt dat zichtbaar overgeslagen."""
    import pytest

    gevonden = paginas_met(kenmerk, n, en)
    if not gevonden:
        return [
            pytest.param(
                None,
                id=f"geen-pagina-met-{kenmerk}",
                marks=pytest.mark.skip(reason=f"deze build bevat geen pagina met '{kenmerk}'"),
            )
        ]
    return [pytest.param(a, id=a.strip("/").replace("/", "_") or "home") for a in gevonden]


BASIS = "http://localhost:" + os.environ.get("UI_PORT", "18735")
