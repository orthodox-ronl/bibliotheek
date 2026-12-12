"""Transliteratieknoppen (Ксл→Latn, Nls→Кирл) en alles wat daarvan afhangt:
de getoonde tekst, de PDF-downloadknop en de Oefenen-link naar Coria.

Combinaties: uit, alleen Latijns, alleen Cyrillisch, beide.
"""

from __future__ import annotations

import pytest
from conftest import BASIS
from hulp import (
    kies_translit,
    translit_label,
    translit_stand,
    translit_vinkjes,
    zichtbare_translit_panelen,
)
from paginas import paginas_met, params

STANDEN = ["uit", "latn", "cyrl", "beide"]
VERWACHT_PANEEL = {"uit": "uit", "latn": "latn", "cyrl": "cyrl", "beide": "beide"}


@pytest.mark.parametrize("adres", params("translit", 3))
def test_knoppen_schakelen_alle_vier_de_standen(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    assert translit_stand(pg) == "uit"
    assert translit_vinkjes(pg) == {"latn": False, "cyrl": False}
    # Alle 12 overgangen tussen de vier standen: van elke stand naar elke andere.
    for van in STANDEN:
        for naar in STANDEN:
            if van == naar:
                continue
            kies_translit(pg, van)
            kies_translit(pg, naar)
            assert translit_vinkjes(pg) == {
                "latn": naar in ("latn", "beide"),
                "cyrl": naar in ("cyrl", "beide"),
            }, f"vinkjes kloppen niet na {van} -> {naar}"
            panelen = zichtbare_translit_panelen(pg)
            assert panelen == [VERWACHT_PANEEL[naar]], (
                f"na {van} -> {naar} zichtbaar: {panelen}, verwacht {[VERWACHT_PANEEL[naar]]}"
            )


@pytest.mark.parametrize("adres", params("translit", 2))
@pytest.mark.parametrize("stand", ["latn", "cyrl", "beide"])
def test_keuze_blijft_na_herladen_en_op_andere_pagina(bezoeker, adres, stand):
    pg = bezoeker
    pg.gaan(adres)
    kies_translit(pg, stand)
    pg.page.reload()
    pg.page.wait_for_load_state("networkidle")
    assert translit_stand(pg) == stand, "keuze ging verloren bij herladen"
    assert translit_vinkjes(pg) == {"latn": stand in ("latn", "beide"), "cyrl": stand in ("cyrl", "beide")}
    # Ook op een andere pagina (sitebrede keuze).
    andere = [a for a in paginas_met("translit", 3) if a != adres]
    if andere:
        pg.gaan(andere[0])
        assert translit_stand(pg) == stand, f"keuze niet overgenomen op {andere[0]}"


def _verwachte_pdf(a: dict, stand: str) -> tuple[str, str]:
    """Spiegel van de keuzeregels in translit-toggle.js (zonder weergave-varianten)."""
    def g(s):
        return a.get(f"data-pdf-{s}") or ""

    def n(s):
        return a.get(f"data-pdf-name-{s}") or ""

    volgorde = {
        "uit": ["uit"],
        "latn": ["latn", "uit"],
        "cyrl": ["cyrl", "uit"],
        "beide": ["beide", "latn", "cyrl", "uit"],
    }[stand]
    for s in volgorde:
        if g(s):
            return g(s), n(s)
    return "", ""


@pytest.mark.parametrize("adres", params("download", 4, en=("translit",)))
def test_downloadknop_volgt_de_transliteratie(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    knop = pg.page.locator("[data-pagina-pdf-download]").first
    attrs = knop.evaluate("e => Object.fromEntries([...e.attributes].map(a => [a.name, a.value]))")
    for stand in STANDEN:
        kies_translit(pg, stand)
        href, naam = _verwachte_pdf(attrs, stand)
        if not href:
            continue  # voor deze stand bestaat geen PDF; de knop mag dan verborgen zijn
        assert knop.get_attribute("href") == href, f"stand {stand}: verkeerde PDF"
        assert knop.get_attribute("hidden") is None, f"stand {stand}: downloadknop verborgen terwijl er een PDF is"
        assert (knop.get_attribute("download") or "").lower().endswith(".pdf")
        titel = knop.get_attribute("title") or ""
        if stand == "uit":
            assert "transliteratie" not in titel.lower()
        else:
            assert "transliteratie" in titel.lower() or "translit" in titel.lower(), f"titel {titel!r}"


@pytest.mark.parametrize("adres", params("download", 3, en=("translit",)))
@pytest.mark.parametrize("stand", STANDEN)
def test_klik_op_download_levert_een_pdf(bezoeker, adres, stand):
    """De echte klik: er moet een .pdf-bestand binnenkomen (de PDF zelf is hier een nepbestand)."""
    pg = bezoeker
    pg.gaan(adres)
    knop = pg.page.locator("[data-pagina-pdf-download]").first
    kies_translit(pg, stand)
    if knop.get_attribute("hidden") is not None or not knop.get_attribute("href"):
        pytest.skip(f"geen PDF beschikbaar voor stand {stand} op deze pagina")
    with pg.page.expect_download(timeout=15000) as dl:
        knop.click()
    d = dl.value
    assert d.suggested_filename.lower().endswith(".pdf"), d.suggested_filename
    pad = d.path()
    assert open(pad, "rb").read(4) == b"%PDF", "gedownload bestand is geen PDF"


@pytest.mark.parametrize("adres", params("coria", 3, en=("translit",)))
def test_oefenen_link_volgt_de_transliteratie(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    links = pg.page.locator("[data-coria-uit]")
    if links.count() == 0:
        pytest.skip("geen Oefenen-link met translit-variant op deze pagina")
    uit = links.first.get_attribute("data-coria-uit")
    translit = links.first.get_attribute("data-coria-translit")
    for stand in STANDEN:
        kies_translit(pg, stand)
        verwacht = uit if stand == "uit" else (translit or uit)
        assert links.first.get_attribute("href") == verwacht, f"Oefenen-link verkeerd bij stand {stand}"


# Doorgestreepte knoppen (schermpartituur §2.2, *Richting niet beschikbaar*).
NVT = [("translit-zonder-latn", "latn", "cyrl"), ("translit-zonder-cyrl", "cyrl", "latn")]


@pytest.mark.parametrize(
    "adres,weg,wel",
    [(p.values[0], weg, wel) for kenmerk, weg, wel in NVT for p in params(kenmerk, 2) if p.values[0]],
)
def test_richting_niet_beschikbaar_is_doorgestreept_en_keuze_blijft(bezoeker, adres, weg, wel):
    pg = bezoeker
    ander = paginas_met("translit", 1)[0]
    pg.gaan(ander)
    kies_translit(pg, "beide")
    pg.gaan(adres)
    knop = pg.page.locator(f'[data-translit-nvt="{weg}"]')
    assert knop.get_attribute("aria-disabled") == "true"
    assert pg.page.locator(f'input[data-translit-modus="{weg}"]').count() == 0
    assert translit_stand(pg) == wel, "alleen de beschikbare richting hoort aan te staan"
    # Uitleg bij aanwijzen en na een klik.
    tip = pg.page.locator(f'.site-chrome-tip:has([data-translit-nvt="{weg}"]) [role=tooltip]')
    knop.hover()
    tip.wait_for(state="visible")
    assert "geen" in tip.inner_text()
    knop.click(force=True)  # aria-disabled: Playwright wacht anders tot hij "aan" gaat
    assert tip.is_visible(), "uitleg verdween na een klik"
    # De andere knop uit- en aanzetten wist de bewaarde keuze niet.
    translit_label(pg, wel).click()
    translit_label(pg, wel).click()
    pg.gaan(ander)
    assert translit_stand(pg) == "beide", "bewaarde keuze ging verloren"


@pytest.mark.parametrize("adres", params("translit-geen", 3))
def test_pagina_zonder_transliteratie_heeft_een_doorgestreepte_knop(bezoeker, adres):
    pg = bezoeker
    ander = paginas_met("translit", 1)[0]
    pg.gaan(ander)
    kies_translit(pg, "beide")
    pg.gaan(adres)
    assert pg.page.locator("input[data-translit-modus]").count() == 0
    assert pg.page.locator('[data-translit-nvt="geen"]').count() == 1
    assert translit_stand(pg) == "uit"
    pg.gaan(ander)
    assert translit_stand(pg) == "beide", "bewaarde keuze ging verloren"


def test_uitleg_van_doorgestreepte_knop_op_aanraakscherm(browser, server):
    from conftest import _controleer, _maak_pagina

    adres = paginas_met("translit-geen", 1)
    if not adres:
        pytest.skip("geen pagina zonder transliteratie in deze build")
    pg = _maak_pagina(browser, {"width": 390, "height": 800})
    ctx = browser.new_context(viewport={"width": 390, "height": 800}, has_touch=True, is_mobile=True)
    try:
        page = ctx.new_page()
        page.goto(BASIS + adres[0])
        knop = page.locator('[data-translit-nvt="geen"]')
        tip = page.locator('.site-chrome-tip:has([data-translit-nvt="geen"]) [role=tooltip]')
        assert not tip.is_visible()
        knop.tap(force=True)
        tip.wait_for(state="visible")
        vak = tip.bounding_box()
        assert vak["x"] >= 0 and vak["x"] + vak["width"] <= 391, f"uitleg valt buiten beeld: {vak}"
        page.locator("main").tap(position={"x": 10, "y": 300}, force=True)
        tip.wait_for(state="hidden")
    finally:
        ctx.close()
        _controleer(pg)
