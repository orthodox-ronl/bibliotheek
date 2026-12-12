"""Inzet, Inzetregel, het Oefenen-menu (♪), het {}-menu met bronnen, de kopieerknoppen
(id / bieb / pad) en het publicatiestatus-hulpje (?).
"""

from __future__ import annotations

import re
from urllib.parse import parse_qs, unquote, urlparse

import pytest
from conftest import SITE_DIR
from hulp import kies_translit, open_menu
from paginas import params


# ----------------------------------------------------------------------- Inzet (beginnoten)


@pytest.mark.parametrize("adres", params("inzet", 3))
def test_inzetknop_speelt_en_stopt(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    knop = pg.page.locator(".score-inzet-speel").first
    assert knop.get_attribute("aria-pressed") == "false"
    knop.click()
    pg.page.wait_for_function(
        "() => document.querySelector('.score-inzet-speel').getAttribute('aria-pressed') === 'true'",
        timeout=10000,
    )
    knop.click()  # nogmaals: stopt
    pg.page.wait_for_function(
        "() => document.querySelector('.score-inzet-speel').getAttribute('aria-pressed') === 'false'",
        timeout=10000,
    )


@pytest.mark.parametrize("adres", params("inzet", 3))
def test_inzet_instellingen_openen_sluiten_en_wijzigen(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    kies = pg.page.locator("[data-inzet-kies]").first
    paneel = pg.page.locator(".inzet-paneel")
    assert kies.get_attribute("aria-expanded") == "false"
    # Openen en weer dichtklikken op dezelfde knop.
    kies.click()
    assert kies.get_attribute("aria-expanded") == "true" and paneel.count() == 1
    kies.click()
    assert kies.get_attribute("aria-expanded") == "false" and paneel.count() == 0
    # Escape sluit het paneel.
    kies.click()
    pg.page.keyboard.press("Escape")
    assert paneel.count() == 0
    # Klik buiten het paneel sluit het ook.
    kies.click()
    pg.page.locator("main, body").first.click(position={"x": 5, "y": 5}, force=True)
    assert paneel.count() == 0
    # Elke knop in het paneel een keer indrukken: er mag niets stuk gaan.
    kies.click()
    acties = pg.page.evaluate(
        "() => [...document.querySelectorAll('.inzet-paneel [data-inzet-actie]')].map(b => b.dataset.inzetActie)"
    )
    assert acties, "het instellingenpaneel heeft geen knoppen"
    voor = kies.inner_text()
    for actie in acties:
        pg.page.locator(f'.inzet-paneel [data-inzet-actie="{actie}"]').first.click()
        assert paneel.count() == 1, f"paneel ging dicht na knop {actie}"
    # De wijziging blijft na herladen (bewaard in deze browser).
    na = kies.inner_text()
    pg.page.reload()
    pg.page.wait_for_load_state("networkidle")
    assert pg.page.locator("[data-inzet-kies]").first.inner_text() == na, f"{voor!r} -> {na!r} bleef niet bewaard"


@pytest.mark.parametrize("adres", params("inzetregel", 3))
def test_inzetregel_knop_schakelt_de_regel(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    vink = pg.page.locator("[data-inzetregel-keuze]")
    label = pg.page.locator("label:has([data-inzetregel-keuze])")
    start = vink.is_checked()
    for verwacht in (not start, start, not start):
        label.click()
        assert vink.is_checked() == verwacht
    pg.page.reload()
    pg.page.wait_for_load_state("networkidle")
    assert pg.page.locator("[data-inzetregel-keuze]").is_checked() == (not start), "keuze Inzetregel ging verloren"


@pytest.mark.parametrize("adres", params("inzetregel", 3, en=("schermstand",)))
def test_inzetregel_staat_ook_bij_stand_noten(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    menu = pg.page.locator('details.score-bron-tip:has([data-schermstand="noten"])')
    if not menu.count() or not pg.page.locator(".score-inzetregel").count():
        pytest.skip("pagina heeft geen stand Noten met inzetregel")
    vink = pg.page.locator("[data-inzetregel-keuze]")
    if not vink.is_checked():
        pg.page.locator("label:has([data-inzetregel-keuze])").click()
    menu.first.locator("summary.score-bron-tip-trigger").click()
    menu.first.locator('[data-schermstand="noten"]').click()
    pg.page.wait_for_timeout(300)
    regel = pg.page.locator(".score-inzetregel:visible")
    assert regel.count() >= 1, "inzetregel ontbreekt bij stand Noten"
    pg.page.locator("label:has([data-inzetregel-keuze])").click()
    pg.page.wait_for_timeout(200)
    assert pg.page.locator(".score-inzetregel:visible").count() == 0, "knop Inzetregel uit moet de regel weghalen"


def test_inzetregel_staat_er_ook_zonder_pdf_download(bezoeker):
    """De knop hangt aan 'er is een inzet', niet aan de PDF of de VSA-weergave."""
    pg = bezoeker
    pg.gaan("/koormappen/hemelum/liturgie-weekdagen/08-trisagion/8a-trisagion-slav/")
    assert pg.page.locator("[data-inzet]").count() >= 1
    assert pg.page.locator("[data-inzetregel-keuze]").count() == 1, "knop Inzetregel ontbreekt"
    if not pg.page.locator("[data-inzetregel-keuze]").is_checked():
        pg.page.locator("label:has([data-inzetregel-keuze])").click()
    pg.page.wait_for_timeout(400)
    assert pg.page.locator(".score-inzetregel:visible").count() >= 1, "inzetregel niet zichtbaar"


@pytest.mark.parametrize("adres", params("inzetregel", 2, en=("translit",)))
def test_inzetregel_blijft_werken_bij_elke_transliteratiestand(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    label = pg.page.locator("label:has([data-inzetregel-keuze])")
    for stand in ["latn", "cyrl", "beide", "uit"]:
        kies_translit(pg, stand)
        label.click()
        label.click()


# ----------------------------------------------------------------------- Oefenen (♪)


@pytest.mark.parametrize("adres", params("coria", 3))
def test_oefenen_menu_opent_en_wijst_naar_een_bestaand_bestand(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    open_menu(pg, "summary.score-oefen-tip-trigger")
    links = pg.page.locator(".score-oefen-tip-panel a.coria-play")
    assert links.count() >= 1
    for i in range(links.count()):
        href = links.nth(i).get_attribute("href")
        assert href.startswith("https://coria.nl/"), href
        doel = parse_qs(urlparse(href).query).get("url", [""])[0]
        assert doel.startswith("https://"), f"Coria-link zonder bestandsadres: {href}"
        # Coria haalt het bestand zelf op; hier moet het bestand in de gebouwde site bestaan.
        m = re.search(r"/(?:preview/)?(mxl/.+)$", unquote(doel))
        assert m, f"onverwacht bestandsadres: {doel}"
        assert (SITE_DIR / m.group(1)).is_file(), f"Coria zou {doel} niet vinden: {m.group(1)} ontbreekt"
    # Klik ernaast: menu sluit.
    pg.page.mouse.click(5, 5)
    assert not pg.page.locator("details.score-oefen-tip").first.evaluate("e => e.open")


# ----------------------------------------------------------------------- {} bronnen


@pytest.mark.parametrize("adres", params("bronnen", 3))
def test_bronnen_tonen_de_brontekst_en_terug_naar_de_partituur(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    bundle = pg.page.locator(".score-bundle").first
    open_menu(pg, "summary.score-bron-tip-trigger")
    # Bij meerdere bronnen staat er een uitklapmenu 'Bronnen', anders een directe knop.
    trigger = pg.page.locator('.score-bron-tip-panel [data-score-role="bronnen"] .score-action-menu-trigger')
    if trigger.count():
        trigger.first.hover()
    bron = pg.page.locator(".score-bron-tip-panel a.score-bron-show").first
    assert bron.is_visible()
    bron.click()
    assert "is-bron-view" in (bundle.get_attribute("class") or "")
    assert pg.page.locator(".score-bron-panel:not([hidden])").count() == 1
    assert pg.page.locator(".score-bron-panel:not([hidden])").first.inner_text().strip(), "lege brontekst"
    assert pg.page.locator(".score-partituur").first.is_hidden()
    # Terug: via een standkeuze (de stand waarin het stuk opent) in hetzelfde menu.
    if bundle.locator("[data-schermstand-switch]").count():
        open_menu(pg, "summary.score-bron-tip-trigger")
        stand = bundle.locator("[data-scherm-root]").get_attribute("data-stand-open")
        bundle.locator(f'[data-schermstand-switch][data-schermstand="{stand}"]').click()
        assert "is-bron-view" not in (bundle.get_attribute("class") or "")
        assert pg.page.locator(".score-partituur").first.is_visible()


# ----------------------------------------------------------------------- kopieerknoppen


@pytest.mark.parametrize("adres", params("kopieer", 3))
def test_kopieerknoppen_zetten_de_tekst_op_het_klembord(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    knoppen = pg.page.locator(".kopieer-knop")
    assert knoppen.count() >= 1
    for i in range(knoppen.count()):
        knop = knoppen.nth(i)
        verwacht = knop.get_attribute("data-kopieer")
        assert verwacht, f"kopieerknop {i} heeft niets om te kopiëren"
        knop.click()
        pg.page.wait_for_timeout(100)
        assert pg.page.evaluate("() => navigator.clipboard.readText()") == verwacht
        melding = knop.locator("xpath=..").locator(".kopieer-melding")
        if melding.count():
            assert "Gekopieerd" in melding.first.inner_text()


# ----------------------------------------------------------------------- publicatiestatus (?)


@pytest.mark.parametrize("adres", params("download", 2))
def test_publicatiestatus_hulpje_klapt_open_en_dicht(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    s = pg.page.locator("summary.publicatiestatus-tip-trigger").first
    if s.count() == 0:
        pytest.skip("geen publicatiestatus op deze pagina")
    s.click()
    assert s.evaluate("e => e.closest('details').open")
    assert pg.page.locator("details.publicatiestatus-tip[open] .publicatiestatus-tip-panel").first.inner_text().strip()
    pg.page.mouse.click(5, 5)
    assert not s.evaluate("e => e.closest('details').open")
