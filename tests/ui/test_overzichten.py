"""Overzichtspagina's met uitklapbare lijsten (per soort, herkomst, speciaal, ...)."""

from __future__ import annotations

import pytest
from paginas import params


@pytest.mark.parametrize("adres", params("boom", 4))
def test_uitklaplijsten_openen_en_sluiten(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    sel = "details.catalogus-boom-branch > summary, details.catalogus-boom-leaf > summary, details.werkvoorraad > summary"
    n = pg.page.locator(sel).count()
    assert n >= 1
    # Alleen de bovenste laag per keer: eerst alle takken open, dan weer dicht.
    for i in range(min(n, 40)):
        s = pg.page.locator(sel).nth(i)
        if not s.is_visible():
            continue
        s.click()
        d = s.locator("xpath=..")
        assert d.evaluate("e => e.open"), f"lijst {i} ging niet open"
        inhoud = d.evaluate("e => e.innerText.trim().length")
        assert inhoud > len(s.inner_text().strip()), f"lijst {i} is open maar toont niets"
        s.click()
        assert not d.evaluate("e => e.open"), f"lijst {i} ging niet dicht"


def test_toets_enter_in_zoekveld(bezoeker):
    pg = bezoeker
    pg.gaan("/overzichten/zoeken/")
    invoer = pg.page.locator(".catalogus-zoek-input:visible").first
    invoer.fill("trisagion")
    invoer.press("Enter")
    pg.page.wait_for_function(
        "() => [...document.querySelectorAll('.catalogus-zoek-resultaten')].some(r => r.querySelectorAll('a').length > 0)",
        timeout=8000,
    )
    # De knop in het formulier is onzichtbaar (alleen voor schermlezers); Enter is de weg voor bezoekers.
