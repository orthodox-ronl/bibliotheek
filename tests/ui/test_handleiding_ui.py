"""Onderdelen van de handleiding: niveau-schakelaar, tabbladen, uitleg-popups en
'Alles uitklappen' bij commandolijsten."""

from __future__ import annotations

import pytest
from paginas import params


@pytest.mark.parametrize("adres", params("niveau", 3))
def test_niveau_schakelaar_toont_het_gekozen_niveau(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    knoppen = pg.page.locator("[data-niveau-nav] button[data-niveau]")
    assert knoppen.count() == 2, "niveau-knoppen ontbreken in de kopbalk"
    for niveau, ander in (("opties", "stap"), ("stap", "opties"), ("opties", "stap")):
        pg.page.locator(f'[data-niveau-nav] button[data-niveau="{niveau}"]').click()
        assert pg.page.locator(f'[data-niveau-nav] button[data-niveau="{niveau}"]').get_attribute("aria-pressed") == "true"
        assert pg.page.locator(f'[data-niveau-nav] button[data-niveau="{ander}"]').get_attribute("aria-pressed") == "false"
        zichtbaar = pg.page.evaluate(
            "() => [...new Set([...document.querySelectorAll('.niveau-blok')].filter(b => !b.hidden).map(b => b.dataset.niveau))]"
        )
        assert zichtbaar == [niveau], f"niveau {niveau}: zichtbaar {zichtbaar}"
        assert pg.page.evaluate("() => document.documentElement.dataset.niveau") == niveau
        assert f"niveau={niveau}" in pg.page.url, "het gekozen niveau staat niet in het adres"
        assert pg.ls("handleiding-niveau") == niveau


@pytest.mark.parametrize("adres", params("niveau", 2))
def test_niveau_blijft_na_herladen_en_volgt_het_adres(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    pg.page.locator('[data-niveau-nav] button[data-niveau="opties"]').click()
    pg.page.reload()
    pg.page.wait_for_load_state("networkidle")
    assert pg.page.evaluate("() => document.documentElement.dataset.niveau") == "opties"
    # Een doorgestuurde link met ?niveau=stap wint van wat in deze browser is onthouden.
    pg.page.goto(pg.page.url.split("?")[0] + "?niveau=stap")
    pg.page.wait_for_load_state("networkidle")
    assert pg.page.evaluate("() => document.documentElement.dataset.niveau") == "stap"


@pytest.mark.parametrize("adres", params("tabs", 3))
def test_tabbladen_klik_toetsenbord_en_adres(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    groepen = pg.page.locator(".paginatabs--actief")
    assert groepen.count() >= 1
    for g in range(groepen.count()):
        groep = groepen.nth(g)
        tabs = groep.locator(':scope > .paginatabs-lijst [role="tab"]')
        panelen = groep.locator(":scope > .paginatab")
        n = tabs.count()
        assert n >= 2
        for i in range(n):
            tabs.nth(i).click()
            for j in range(n):
                verwacht = "true" if i == j else "false"
                assert tabs.nth(j).get_attribute("aria-selected") == verwacht, f"groep {g}, tab {i}/{j}"
            assert panelen.locator("xpath=self::*[not(@hidden)]").count() == 1, f"groep {g}, tab {i}: niet precies een paneel zichtbaar"
            assert pg.page.url.endswith("#" + tabs.nth(i).get_attribute("aria-controls"))
        # Pijltjestoetsen en Home/End.
        tabs.nth(0).click()
        tabs.nth(0).focus()
        pg.page.keyboard.press("ArrowRight")
        assert tabs.nth(1).get_attribute("aria-selected") == "true"
        pg.page.keyboard.press("End")
        assert tabs.nth(n - 1).get_attribute("aria-selected") == "true"
        pg.page.keyboard.press("Home")
        assert tabs.nth(0).get_attribute("aria-selected") == "true"
        pg.page.keyboard.press("ArrowLeft")
        assert tabs.nth(n - 1).get_attribute("aria-selected") == "true", "ArrowLeft vanaf de eerste tab hoort naar de laatste te gaan"
    # Een adres met #tab opent die tab direct (eerste groep, tweede tab).
    eerste = pg.page.locator(".paginatabs--actief").first
    doel = eerste.locator(':scope > .paginatabs-lijst [role="tab"]').nth(1).get_attribute("aria-controls")
    pg.page.goto(pg.page.url.split("#")[0] + "#" + doel)
    pg.page.wait_for_load_state("networkidle")
    assert (
        pg.page.locator(".paginatabs--actief").first.locator(':scope > .paginatabs-lijst [role="tab"]').nth(1).get_attribute("aria-selected")
        == "true"
    )


@pytest.mark.parametrize("adres", params("uitleg", 2))
def test_uitleg_popup_bij_muis_toetsenbord_en_escape(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    woord = pg.page.locator(".uitleg").first
    woord.scroll_into_view_if_needed()
    popup = pg.page.locator(".uitleg-popup")
    woord.hover()
    pg.page.wait_for_selector(".uitleg-popup:not([hidden])", timeout=3000)
    assert popup.inner_text().strip(), "uitleg-popup is leeg"
    pg.page.keyboard.press("Escape")
    assert popup.is_hidden()
    pg.page.mouse.move(0, 0)
    woord.focus()
    pg.page.wait_for_selector(".uitleg-popup:not([hidden])", timeout=3000)
    pg.page.mouse.click(5, 5)
    assert popup.is_hidden()


@pytest.mark.parametrize("adres", params("commandos", 2))
def test_alles_uitklappen_bij_commandos(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    knop = pg.page.locator(".commandos-knop").first
    if knop.count() == 0:
        pytest.skip("deze pagina heeft maar één commando")
    totaal = pg.page.locator(".commandos").first.locator("details.commando").count()
    knop.click()
    assert pg.page.locator(".commandos").first.locator("details.commando[open]").count() == totaal
    assert "inklappen" in knop.inner_text().lower()
    knop.click()
    assert pg.page.locator(".commandos").first.locator("details.commando[open]").count() == 0
    assert "uitklappen" in knop.inner_text().lower()
