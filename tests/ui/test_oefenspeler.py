"""De oefenspeler (/oefenspeler/): stuk kiezen, openen vanuit het ♪-menu, alle knoppen, eigen bestand."""

from __future__ import annotations

import pytest
from conftest import BASIS, SITE_DIR
from paginas import params


def _speler_klaar(pg):
    pg.page.wait_for_selector("#speler:not([hidden])", timeout=15000)
    assert pg.page.locator("#melding").is_hidden(), pg.page.locator("#melding").inner_text()


KIEZEN = "/overzichten/speciaal/oefenspeler/"


def test_zonder_stuk_gaat_de_speler_naar_de_keuzepagina(bezoeker):
    pg = bezoeker
    pg.page.goto(BASIS + "/oefenspeler/")
    pg.page.wait_for_url("**" + KIEZEN)


def test_zoekresultaat_heeft_een_oefenknop(bezoeker):
    pg = bezoeker
    pg.gaan("/overzichten/zoeken/")
    pg.page.fill(".catalogus-zoek-input:visible", "tropaar")
    pg.page.wait_for_selector(".catalogus-zoek-oefen", timeout=10000)
    pg.page.locator(".catalogus-zoek-oefen").first.click()
    _speler_klaar(pg)
    assert "/oefenspeler/" in pg.page.url


def test_lijst_zoeken_en_stuk_openen(bezoeker):
    pg = bezoeker
    pg.gaan(KIEZEN)
    assert pg.page.locator("#bestand").is_visible(), "bovenaan staat de knop voor een eigen bestand"
    assert pg.page.locator("nav.site-nav").count() == 1, "de speler hoort onder de gewone navigatiebalk"
    assert pg.page.locator(".os-kop").count() == 0
    pg.page.wait_for_function("() => document.querySelectorAll('#stukken li').length > 20", timeout=10000)
    alle = pg.page.locator("#stukken li").count()
    pg.page.fill("#zoek", "tropaar")
    pg.page.wait_for_function(
        "n => { const k = document.querySelectorAll('#stukken li').length; return k > 0 && k < n; }", arg=alle
    )
    pg.page.locator("#stukken button").first.click()
    _speler_klaar(pg)
    assert pg.page.locator("#titel").inner_text().strip() != "Oefenspeler"


@pytest.mark.parametrize("adres", params("oefenmenu", 2))
def test_stuk_openen_vanuit_het_oefenmenu(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    pg.page.locator("summary.score-oefen-tip-trigger").first.click()
    link = pg.page.locator("a.oefenspeler-play:visible").first
    link.click()
    _speler_klaar(pg)
    assert "/oefenspeler/" in pg.page.url
    assert pg.page.locator("#titel").inner_text().strip() not in ("", "Oefenspeler")
    pg.page.locator("#terug").click()  # terug naar het stuk
    pg.page.wait_for_url(lambda u: "/oefenspeler/" not in u)


def _meerstemmig_adres() -> str:
    """Eerste catalogusstuk dat de speler als meerstemmig herkent: gewoon het eerste stuk met streepjes."""
    import json

    lijst = json.loads((SITE_DIR / "oefenspeler" / "lijst.json").read_text(encoding="utf-8"))
    def stemmen(x):
        xml = (SITE_DIR / x["url"].removeprefix("../")).read_text(encoding="utf-8", errors="replace")
        return xml.count("<score-part ")

    meer = [x for x in lijst if stemmen(x) >= 2]
    stuk = next((x for x in meer if x.get("vsa")), meer[0])
    adres = "/oefenspeler/?url=/" + stuk["url"].removeprefix("../")
    return adres + ("&vsa=/oefenspeler/" + stuk["vsa"] if stuk.get("vsa") else "")


def test_menus_en_knoppen_van_de_speler(bezoeker):
    pg = bezoeker
    p = pg.page
    pg.gaan(_meerstemmig_adres())
    _speler_klaar(pg)
    # Drie menu's: open, en met Escape weer dicht.
    for menu in ("#m-stem", "#m-muziek", "#m-opties"):
        p.click(menu)
        assert p.get_attribute(menu, "aria-expanded") == "true"
        p.keyboard.press("Escape")
        assert p.get_attribute(menu, "aria-expanded") == "false"
    # Weergave.
    p.click("#m-muziek")
    p.click("[data-zicht=mijn]")
    p.click("[data-zicht=alle]")
    p.click("#vsa")
    assert p.get_attribute("#vsa", "aria-pressed") == "true"
    p.click("#vsa")
    p.click("#cyrl")
    p.click("#cyrl")
    p.keyboard.press("Escape")
    # Afspelen-menu: elke stapknop, instrument, herstellen, handleiding.
    p.click("#m-opties")
    for naam in ("tempo", "transpose", "volume"):
        doos = p.locator(f"[data-stap={naam}]")
        doos.locator("[data-plus]").click()
        doos.locator("[data-min]").click()
    p.select_option("select[data-s=klank]:visible", index=1)
    p.click("#herstel")
    for _ in range(2):  # de handleiding gaat open en weer dicht
        if p.get_attribute("#m-opties", "aria-expanded") != "true":
            p.click("#m-opties")
        p.click("#handknop")
        p.wait_for_timeout(200)
    p.keyboard.press("Escape")
    # Oefenpartij.
    p.click("#m-stem")
    if p.locator("#stemmen button").count() > 1:
        p.locator("#stemmen button").nth(1).click()
    p.keyboard.press("Escape")
    # Uitleg-knop.
    p.click("#uitlegknop")
    assert p.get_attribute("#uitlegknop", "aria-pressed") == "true"
    p.click("#uitlegknop")
    # Afspelen, vooruit, markeren, dempen.
    p.click("#start")
    p.wait_for_function("() => document.getElementById('start').textContent === 'Stop'")
    p.click("#start")
    p.wait_for_function("() => document.getElementById('start').textContent === 'Start'")
    p.click("#volgende")
    p.click("#vorige")
    p.eval_on_selector("#plek", "e => { e.value = 0.4; e.dispatchEvent(new Event('input', {bubbles: true})); }")
    p.click("#merk")
    assert p.is_enabled("#naar-merk")
    p.click("#naar-merk")
    p.click("#wis-merk")
    p.click("#begin")
    p.click("#demp")
    assert p.get_attribute("#demp", "aria-pressed") == "true"
    p.click("#demp")
    p.click("#demp-anderen")
    p.click("#demp-anderen")


def test_eigen_bestand_openen(bezoeker):
    pg = bezoeker
    pg.gaan(KIEZEN)
    bestand = next((SITE_DIR / "mxl" / "c").glob("*.musicxml"))
    pg.page.set_input_files("#bestand", str(bestand))
    _speler_klaar(pg)
