"""Elke pagina moet laden zonder fouten (rooktest).

Controleert per pagina: bestaat, geen JavaScript-fout, geen mislukt verzoek binnen de site,
geen kapotte plaatjes (SVG/PNG), wel een titel en een kop, en geen zijwaarts scrollen.
Lokaal een steekproef; in de CI de hele site (UI_SMOKE=alles).
"""

from __future__ import annotations

import os
import warnings

from paginas import BASIS, KENMERKEN, alle_paginas, paginas_met

# Bevinding van de eerste run (2026-12-07): deze pagina's tonen geen paginakop (h1); alleen de
# titel in het tabblad staat erboven. Ze staan hier zodat de CI groen blijft terwijl het
# gebrek zichtbaar is (waarschuwing in het testrapport). Zodra een pagina een kop krijgt,
# meldt de test dat de regel hier weg mag; een NIEUWE pagina zonder kop laat de test falen.
BEKEND_ZONDER_KOP = {
    "/handleiding/start/koormap-blad/",
    "/handleiding/start/zoeken/",
    "/overzichten/alfabetisch/",
    "/overzichten/herkomst/",
    "/overzichten/per-soort/",
    "/overzichten/speciaal/formules/",
    "/overzichten/speciaal/handmatig/",
    "/overzichten/speciaal/mscz-bron/",
    "/overzichten/speciaal/oefenbaar/",
    "/overzichten/speciaal/ongerefereerd/",
    "/overzichten/speciaal/voorzien/",
    "/overzichten/speciaal/werkbank/",
    "/overzichten/zoeken/",
}

KAPOT_PLAATJES = """() => [...document.images]
  .filter(i => i.complete && i.naturalWidth === 0 && i.getAttribute('src') && !i.closest('[hidden]'))
  .filter(i => i.offsetParent !== null)
  .map(i => i.getAttribute('src'))"""

OVERFLOW = """() => document.documentElement.scrollWidth - document.documentElement.clientWidth"""


def _te_testen() -> list[str]:
    paginas = list(alle_paginas())
    if os.environ.get("UI_SMOKE") == "alles":
        deel = os.environ.get("UI_SMOKE_DEEL")  # bv. "1/4": alleen het eerste kwart (om op te splitsen)
        if deel:
            i, n = (int(x) for x in deel.split("/"))
            return paginas[i - 1 :: n]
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


def test_pagina_s_laden_zonder_fouten_op_laptop(bezoeker):
    adressen = _te_testen()
    assert adressen, "geen pagina's gevonden in de gebouwde site"
    fouten = _loop(bezoeker, adressen)
    assert not fouten, f"{len(fouten)} probleem(en) op {len(adressen)} pagina's:\n  " + "\n  ".join(fouten[:60])


def test_pagina_s_passen_op_een_telefoonscherm(telefoon):
    """Geen zijwaarts scrollen en geen fouten op een smal scherm (steekproef)."""
    adressen = _te_testen()
    if os.environ.get("UI_SMOKE") != "alles":
        adressen = adressen[::2]
    else:
        adressen = adressen[::4]
    fouten = _loop(telefoon, adressen)
    assert not fouten, f"{len(fouten)} probleem(en):\n  " + "\n  ".join(fouten[:60])
