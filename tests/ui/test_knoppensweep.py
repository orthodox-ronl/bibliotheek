"""Knoppensweep: elke knop uit knoppen.py wordt op een steekproef van pagina's echt aangeklikt.

Dit is de brede vangst voor 'iets ging stuk dat niemand verwachtte': na elke klik mag er
geen JavaScript-fout, geen mislukt verzoek en geen kapotte pagina zijn, en de bezoeker
mag niet ongemerkt van de site af geleid worden. Wat een knop *hoort* te doen staat in de
gerichte tests (zie knoppen.py); deze test controleert alleen dat niets omvalt.
"""

from __future__ import annotations

import os

import pytest
from conftest import BASIS
from knoppen import KNOPPEN
from paginas import KENMERKEN, alle_paginas, paginas_met

# Links (a) worden niet aangeklikt: ze verlaten de pagina. test_knoplinks.py controleert hun doel.
KLIKBAAR = [k for k in KNOPPEN if k.id not in ("knoplinks",)]


def _steekproef() -> list[str]:
    paginas = list(alle_paginas())
    keuze = set()
    for k in KENMERKEN:
        keuze.update(paginas_met(k, 1))
    keuze.update(paginas[::180])
    return sorted(keuze)


# UI_SWEEP=volledig (CI): laptop en telefoon, 3 exemplaren per knop. Anders: alleen laptop, 2 per knop.
VOLLEDIG = os.environ.get("UI_SWEEP") == "volledig"


@pytest.mark.parametrize("breedte", [1280, 390], ids=["laptop", "telefoon"])
def test_elke_knop_aanklikken_laat_niets_omvallen(browser, server, breedte):
    if breedte < 800 and not VOLLEDIG:
        pytest.skip("telefoonvariant alleen met UI_SWEEP=volledig (CI)")
    from conftest import _controleer, _maak_pagina

    pg = _maak_pagina(browser, {"width": breedte, "height": 900})
    geklikt = 0
    soorten: set[str] = set()
    fouten: list[str] = []
    try:
        for adres in _steekproef():
            pg.page.goto(BASIS + adres)
            pg.page.wait_for_load_state("load")
            plan: list[tuple[str, int]] = []
            for k in KLIKBAAR:
                n = pg.page.locator(k.selector).count()
                if n:
                    plan += [(k.selector, i) for i in sorted({0, n - 1, n // 2} if VOLLEDIG else {0, n - 1})]
            for selector, i in plan:
                voor = len(pg.problemen)
                pg.page.goto(BASIS + adres)
                pg.page.wait_for_load_state("load")
                el = pg.page.locator(selector).nth(i)
                if el.count() == 0:
                    continue
                info = el.evaluate("e => (e.tagName + '.' + (e.className || '')).toString().slice(0, 60)")
                # Dichtgeklapte menu's openen, zodat ook wat erin zit een kans krijgt.
                el.evaluate("e => { for (let d = e.closest('details'); d; d = d.parentElement && d.parentElement.closest('details')) d.open = true; }")
                if not el.is_visible():
                    continue
                try:
                    if el.evaluate("e => e.tagName === 'INPUT' && ['search','text'].includes(e.type)"):
                        el.fill("x")
                    elif el.evaluate("e => e.tagName === 'SELECT'"):
                        el.select_option(index=0)
                    elif el.evaluate("e => e.tagName === 'A' && e.hasAttribute('href')"):
                        el.hover()  # een link: alleen aanwijzen (uitleg-popup); klikken verlaat de pagina
                    elif el.evaluate("e => e.tagName === 'INPUT' && ['checkbox','radio'].includes(e.type)"):
                        # Het vinkje zelf is onzichtbaar; een bezoeker klikt op het label ernaast.
                        el.locator("xpath=ancestor::label[1]").click(timeout=3000)
                    elif el.evaluate("e => e.getAttribute('aria-disabled') === 'true'"):
                        el.click(timeout=3000, force=True)  # doorgestreepte knop: toont alleen uitleg
                    else:
                        el.click(timeout=3000)
                except Exception as e:  # noqa: BLE001
                    # Een knop die een bezoeker niet kan aanklikken (bv. afgedekt) is een bevinding.
                    fouten.append(f"{adres}: {info} kan niet worden aangeklikt ({str(e).splitlines()[0][:100]})")
                    continue
                geklikt += 1
                soorten.add(selector)
                pg.page.wait_for_timeout(50)
                if not pg.page.url.startswith(BASIS):
                    fouten.append(f"{adres}: {info} stuurt de bezoeker weg naar {pg.page.url}")
                for p in pg.problemen[voor:]:
                    fouten.append(f"{adres}: na klik op {info}: {p}")
                del pg.problemen[voor:]
    finally:
        _controleer(pg)
    assert geklikt > 20 and len(soorten) >= 8, f"slechts {geklikt} klikken op {len(soorten)} soorten knoppen: steekproef te klein of selectors kapot"
    assert not fouten, f"{len(fouten)} bevinding(en) bij {geklikt} klikken:\n  " + "\n  ".join(fouten[:40])
