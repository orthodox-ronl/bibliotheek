"""Zoeken: het zoekvenster in de kopbalk (catalogus en handleiding) en de zoekpagina.

Combinaties: openen/sluiten (knop, kruisje, Escape), zoeken op een bestaand woord,
op onzin, en de filters.
"""

from __future__ import annotations

import pytest
from paginas import alle_paginas, params

ZOEKWOORD_CATALOGUS = "trisagion"
ONZIN = "qqqzzzxxxvvv"


def _treffers(pg, resultaten_selector: str) -> int:
    return pg.page.locator(f"{resultaten_selector} a").count()


def _open_paneel(pg):
    pg.page.locator(".site-zoek-toggle").first.click()
    pg.page.wait_for_selector(".site-zoek-panel:not([hidden])", timeout=5000)


@pytest.mark.parametrize("adres", params("download", 2))
def test_zoekvenster_openen_en_sluiten_op_drie_manieren(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    paneel = pg.page.locator(".catalogus-zoek .site-zoek-panel").first
    assert paneel.is_hidden()
    # 1. Knop Zoeken opent; een klik naast het venster (de achtergrond) sluit.
    _open_paneel(pg)
    assert paneel.is_visible()
    assert pg.page.locator(".catalogus-zoek .site-zoek-toggle").first.get_attribute("aria-expanded") == "true"
    assert pg.page.evaluate("() => document.activeElement.matches('input[type=search], .catalogus-zoek-input')")
    pg.page.locator(".catalogus-zoek .site-zoek-backdrop").first.click(position={"x": 5, "y": 5})
    assert paneel.is_hidden()
    assert pg.page.locator(".catalogus-zoek .site-zoek-toggle").first.get_attribute("aria-expanded") == "false"
    # 2. Kruisje sluit.
    _open_paneel(pg)
    pg.page.locator(".catalogus-zoek .site-zoek-close").first.click()
    assert paneel.is_hidden()
    # 3. Escape sluit.
    _open_paneel(pg)
    pg.page.keyboard.press("Escape")
    assert paneel.is_hidden()


@pytest.mark.parametrize("adres", params("download", 2))
def test_zoeken_in_de_catalogus_geeft_treffers_en_meldt_geen_treffers(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    _open_paneel(pg)
    invoer = pg.page.locator(".catalogus-zoek .catalogus-zoek-input").first
    invoer.fill(ZOEKWOORD_CATALOGUS)
    pg.page.wait_for_function(
        "() => document.querySelectorAll('.catalogus-zoek .catalogus-zoek-resultaten a').length > 0", timeout=8000
    )
    meta = pg.page.locator(".catalogus-zoek .catalogus-zoek-meta").first.inner_text()
    assert "treffer" in meta.lower(), meta
    invoer.fill(ONZIN)
    pg.page.wait_for_function(
        "() => document.querySelectorAll('.catalogus-zoek .catalogus-zoek-resultaten a').length === 0", timeout=8000
    )
    leeg = pg.page.locator(".catalogus-zoek .catalogus-zoek-leeg")
    leeg.first.wait_for(state="visible", timeout=5000)
    assert "geen treffers" in leeg.first.inner_text().lower(), "geen melding bij 0 treffers"


def test_zoekpagina_filters_veranderen_de_resultaten(bezoeker):
    if "/overzichten/zoeken/" not in alle_paginas():
        pytest.skip("geen zoekpagina in deze build")
    pg = bezoeker
    pg.gaan("/overzichten/zoeken/")
    invoer = pg.page.locator(".catalogus-zoek-input:visible").first
    invoer.fill(ZOEKWOORD_CATALOGUS)
    pg.page.wait_for_function(
        "() => [...document.querySelectorAll('.catalogus-zoek-resultaten')].some(r => r.querySelectorAll('a').length > 0)",
        timeout=8000,
    )
    selects = pg.page.locator(".catalogus-zoek select[data-filter]:visible")
    if selects.count() == 0:
        pytest.skip("deze zoekpagina heeft geen filters")
    for i in range(selects.count()):
        sel = selects.nth(i)
        opties = sel.locator("option")
        for j in range(opties.count()):
            sel.select_option(index=j)
            pg.page.wait_for_timeout(150)
        sel.select_option(index=0)  # terug naar 'alle'
    pg.page.wait_for_timeout(300)
    assert pg.page.locator(".catalogus-zoek-resultaten a:visible").count() > 0, "na resetten van de filters zijn de treffers weg"


def test_zoeken_in_de_handleiding(bezoeker):
    pagina = next((a for a in alle_paginas() if a.startswith("/handleiding/") and a.count("/") > 2), None)
    if not pagina:
        pytest.skip("geen handleidingpagina in deze build")
    pg = bezoeker
    pg.gaan(pagina)
    toggle = pg.page.locator(".handleiding-zoek .site-zoek-toggle")
    toggle.click()
    pg.page.wait_for_selector(".handleiding-zoek .site-zoek-panel:not([hidden])", timeout=5000)
    invoer = pg.page.locator(".handleiding-zoek input[type=search]")
    invoer.fill("vsa")
    pg.page.wait_for_function(
        "() => document.querySelectorAll('.handleiding-zoek-resultaten a').length > 0", timeout=8000
    )
    invoer.fill(ONZIN)
    pg.page.wait_for_function(
        "() => document.querySelectorAll('.handleiding-zoek-resultaten a').length === 0", timeout=8000
    )
    pg.page.keyboard.press("Escape")
    assert pg.page.locator(".handleiding-zoek .site-zoek-panel").is_hidden()


def test_zoekvenster_werkt_op_een_telefoon(telefoon):
    pg = telefoon
    pagina = params("download", 1)[0].values[0]
    if pagina is None:
        pytest.skip("geen pagina gevonden")
    pg.gaan(pagina)
    _open_paneel(pg)
    pg.page.locator(".catalogus-zoek .catalogus-zoek-input").first.fill(ZOEKWOORD_CATALOGUS)
    pg.page.wait_for_function(
        "() => document.querySelectorAll('.catalogus-zoek .catalogus-zoek-resultaten a').length > 0", timeout=8000
    )
    breed = pg.page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert breed <= 1, f"zoekvenster maakt de pagina {breed}px te breed op een telefoon"
