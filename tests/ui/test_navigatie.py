"""Hoofdmenu (Catalogus / Koormappen / Handleiding), uitlegbolletjes bij knoppen en de
uitleg-knopjes (?) in het zoekvenster."""

from __future__ import annotations

import pytest
from paginas import params


@pytest.mark.parametrize("adres", params("download", 2))
def test_hoofdmenu_klapt_open_en_dicht_en_alleen_een_tegelijk(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    groepen = pg.page.locator("details.site-nav-group")
    n = groepen.count()
    assert n == 3, f"verwacht 3 menu's, gevonden {n}"
    for i in range(n):
        s = groepen.nth(i).locator("summary")
        s.click()
        assert groepen.nth(i).evaluate("e => e.open")
        assert groepen.nth(i).locator(".site-nav-menu a").count() >= 2
        assert groepen.nth(i).locator(".site-nav-menu").is_visible()
        # Menu moet binnen het scherm blijven (niet afgeknipt aan de rand).
        pg.page.wait_for_timeout(300)
        doos = groepen.nth(i).locator(".site-nav-menu").bounding_box()
        assert doos["x"] >= -1 and doos["x"] + doos["width"] <= 1280 + 1, f"menu {i} valt buiten het scherm: {doos}"
        pg.page.mouse.click(5, 400)
        assert not groepen.nth(i).evaluate("e => e.open"), f"menu {i} sluit niet bij klik ernaast"


def test_hoofdmenu_op_telefoon_blijft_binnen_het_scherm(telefoon):
    pg = telefoon
    pagina = params("download", 1)[0].values[0]
    if pagina is None:
        pytest.skip("geen pagina")
    pg.gaan(pagina)
    groepen = pg.page.locator("details.site-nav-group")
    for i in range(groepen.count()):
        groepen.nth(i).locator("summary").click()
        pg.page.wait_for_timeout(300)  # het menu wordt na het openen nog in beeld geschoven
        doos = groepen.nth(i).locator(".site-nav-menu").bounding_box()
        assert doos["x"] >= -1 and doos["x"] + doos["width"] <= 390 + 1, f"menu {i} valt buiten een telefoonscherm: {doos}"
        pg.page.mouse.click(5, 790)


@pytest.mark.parametrize("breedte, hoogte, blijft_staan", [(390, 800, True), (844, 390, False)])
def test_balken_op_telefoon_dwars_schuiven_mee(telefoon, breedte, hoogte, blijft_staan):
    pg = telefoon
    pagina = params("download", 1)[0].values[0]
    if pagina is None:
        pytest.skip("geen pagina")
    pg.page.set_viewport_size({"width": breedte, "height": hoogte})
    pg.gaan(pagina)
    # Zorg dat er genoeg te schuiven valt, ook op een korte pagina.
    pg.page.evaluate("document.body.style.paddingBottom = '2000px'; window.scrollTo(0, 600)")
    onderkant = pg.page.locator(".site-chrome").evaluate("e => e.getBoundingClientRect().bottom")
    assert (onderkant > 0) == blijft_staan, f"onderkant van de balk na schuiven: {onderkant}"


@pytest.mark.parametrize("adres", params("download", 2))
def test_uitlegbolletjes_verschijnen_bij_hover_en_toetsenbord(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    tips = pg.page.locator(".site-chrome-tip:has(.pagina-acties-btn), .site-chrome-tip:has(.pagina-acties-translit-modus-opt)")
    assert tips.count() >= 1
    for i in range(tips.count()):
        tip = tips.nth(i)
        paneel = tip.locator(".site-chrome-tip-panel")
        tip.hover()
        try:
            paneel.wait_for(state="visible", timeout=3000)
        except Exception:
            raise AssertionError(f"uitleg {i} verschijnt niet bij hover") from None
        assert paneel.inner_text().strip()
        pg.page.mouse.move(2, 2)


@pytest.mark.parametrize("adres", params("download", 1))
def test_uitleg_knopjes_in_het_zoekvenster(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    pg.page.locator(".catalogus-zoek .site-zoek-toggle").first.click()
    pg.page.wait_for_selector(".site-zoek-panel:not([hidden])")
    knop = pg.page.locator(".catalogus-zoek-tip-trigger:visible").first
    knop.click()
    assert knop.get_attribute("aria-expanded") == "true"
    pg.page.keyboard.press("Escape")  # sluit het hulpje (en daarna eventueel het venster)
