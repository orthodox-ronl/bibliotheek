"""Elke pagina moet laden zonder fouten (rooktest).

Controleert per pagina: bestaat, geen JavaScript-fout, geen mislukt verzoek binnen de site,
geen kapotte plaatjes (SVG/PNG), wel een titel en een kop, en geen zijwaarts scrollen.
Lokaal een steekproef; in de CI de hele site (UI_SMOKE=alles), in delen zodat ze
naast elkaar kunnen lopen (pytest -n).
"""

from __future__ import annotations

import os
import warnings

import pytest
from paginas import BASIS, KENMERKEN, alle_paginas, paginas_met

# Pagina's zonder kop (h1) die bewust zo blijven. Leeg: elke pagina hoort een kop te hebben,
# een pagina zonder kop laat de test falen.
BEKEND_ZONDER_KOP: set[str] = set()

KAPOT_PLAATJES = """() => [...document.images]
  .filter(i => i.complete && i.naturalWidth === 0 && i.getAttribute('src') && !i.closest('[hidden]'))
  .filter(i => i.offsetParent !== null)
  .map(i => i.getAttribute('src'))"""

OVERFLOW = """() => document.documentElement.scrollWidth - document.documentElement.clientWidth"""


ALLES = os.environ.get("UI_SMOKE") == "alles"
DELEN = 8 if ALLES else 1


def _te_testen() -> list[str]:
    paginas = list(alle_paginas())
    if ALLES:
        return paginas
    keuze = set(paginas[::8])
    for kenmerk in KENMERKEN:
        keuze.update(paginas_met(kenmerk, 3))
    return sorted(keuze)


def _loop(pg, adressen: list[str], overflow_toegestaan: int = 1) -> list[str]:
    fouten: list[str] = []
    zonder_kop: set[str] = set()
    verouderd: set[str] = set()
    for adres in adressen:
        voor = len(pg.problemen)
        resp = pg.page.goto(BASIS + adres)
        pg.page.wait_for_load_state("load")
        pg.page.wait_for_timeout(50)
        if resp is None or resp.status >= 400:
            fouten.append(f"{adres}: HTTP {resp.status if resp else '?'}")
            continue
        if not pg.page.title().strip():
            fouten.append(f"{adres}: pagina heeft geen titel")
        if pg.page.locator("main h1, h1").count() == 0 and adres != "/":
            if adres in BEKEND_ZONDER_KOP:
                zonder_kop.add(adres)
            else:
                fouten.append(f"{adres}: pagina heeft geen kop (h1)")
        elif adres in BEKEND_ZONDER_KOP:
            verouderd.add(adres)
        kapot = pg.page.evaluate(KAPOT_PLAATJES)
        if kapot:
            fouten.append(f"{adres}: kapotte plaatjes {kapot[:3]}")
        breder = pg.page.evaluate(OVERFLOW)
        if breder > overflow_toegestaan:
            fouten.append(f"{adres}: scrolt {breder}px zijwaarts")
        for p in pg.problemen[voor:]:
            fouten.append(f"{adres}: {p}")
        del pg.problemen[voor:]  # al gemeld; niet nogmaals bij het afsluiten
    if zonder_kop:
        warnings.warn(
            f"{len(zonder_kop)} bekende pagina('s) zonder paginakop (h1): {sorted(zonder_kop)[:4]} ...", stacklevel=2
        )
    for adres in sorted(verouderd):
        warnings.warn(f"{adres} heeft nu wel een kop: haal hem uit BEKEND_ZONDER_KOP", stacklevel=2)
    return fouten


@pytest.mark.parametrize("deel", range(DELEN))
def test_pagina_s_laden_zonder_fouten_op_laptop(bezoeker, deel):
    adressen = _te_testen()[deel::DELEN]
    assert adressen, "geen pagina's gevonden in de gebouwde site"
    fouten = _loop(bezoeker, adressen)
    assert not fouten, f"{len(fouten)} probleem(en) op {len(adressen)} pagina's:\n  " + "\n  ".join(fouten[:60])


@pytest.mark.parametrize("deel", range(DELEN))
def test_pagina_s_passen_op_een_telefoonscherm(telefoon, deel):
    """Geen zijwaarts scrollen en geen fouten op een smal scherm (steekproef)."""
    adressen = _te_testen()[:: 4 if ALLES else 2][deel::DELEN]
    fouten = _loop(telefoon, adressen)
    assert not fouten, f"{len(fouten)} probleem(en):\n  " + "\n  ".join(fouten[:60])
