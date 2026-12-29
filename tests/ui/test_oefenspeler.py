"""De oefenspeler (/oefenspeler/): stuk kiezen, openen vanuit het ♪-menu, alle knoppen, eigen bestand."""

from __future__ import annotations

import json
from urllib.parse import quote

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
    zoek = pg.page.locator("#kies-stuk .catalogus-zoek-input")
    assert zoek.is_visible(), "zoeken zoals in het uitgebreide zoekvenster"
    assert not pg.page.locator("#zoek").is_visible(), "de eenvoudige lijst is vervangen"
    zoek.fill("alleluia")
    pg.page.wait_for_selector("#kies-stuk .catalogus-zoek-oefen", timeout=10000)
    pg.page.locator("#kies-stuk .catalogus-zoek-oefen").first.click()
    _speler_klaar(pg)
    assert pg.page.locator("#titel").inner_text().strip() != "Oefenspeler"


def test_titel_catalogus_id_en_terug(bezoeker):
    pg = bezoeker
    pg.gaan(KIEZEN)
    pg.page.fill("#kies-stuk .catalogus-zoek-input", "alleluia")
    pg.page.wait_for_selector("#kies-stuk .catalogus-zoek-oefen", timeout=10000)
    pg.page.locator("#kies-stuk .catalogus-zoek-oefen").first.click()
    _speler_klaar(pg)
    kruimel = pg.page.locator(".os-kruimel")
    link = kruimel.locator("#kruimel-cat a")
    assert link.count() == 1, "de catalogus-id staat als link in de balk"
    assert "/catalogus/" in link.get_attribute("href")
    assert link.inner_text().strip() in link.get_attribute("href")
    assert pg.page.locator("#titel").inner_text().strip().lower().startswith("alleluia")
    pg.page.locator("#terug").click()  # kwam van de keuzepagina
    pg.page.wait_for_url("**" + KIEZEN)
    # direct geopend (geen vorige pagina van de site): Terug gaat naar de keuzepagina
    pg.page.goto(BASIS + "/oefenspeler/?url=/mxl/c/" + next((SITE_DIR / "mxl" / "c").glob("*.musicxml")).name)
    _speler_klaar(pg)
    pg.page.locator("#terug").click()
    pg.page.wait_for_url("**" + KIEZEN)


def test_partituur_met_bogen_in_de_speler(bezoeker):
    """Alleluia toon 3 (znameni): de bogen uit de partituur staan ook in de speler."""
    import json

    lijst = json.loads((SITE_DIR / "oefenspeler" / "lijst.json").read_text(encoding="utf-8"))
    stuk = next(x for x in lijst if x["map"] == "alleluia/toon-3-znameni/vokn")
    pg = bezoeker
    pg.page.goto(BASIS + "/oefenspeler/?url=/" + stuk["url"].removeprefix("../"))
    _speler_klaar(pg)
    pg.page.wait_for_function("() => document.querySelectorAll(\"#speler svg path.ob-open[d*=' Q']\").length > 0")


def _stuk_met_plaatje(map_rel):
    import json

    lijst = json.loads((SITE_DIR / "oefenspeler" / "lijst.json").read_text(encoding="utf-8"))
    return next(x for x in lijst if x["map"] == map_rel)


def _open_met_plaatje(pg, stuk):
    q = "url=/" + stuk["url"].removeprefix("../") + "&svg=/" + stuk["svg"].removeprefix("../")
    if stuk.get("oefen"):
        q += "&oefen=1"
    pg.page.goto(BASIS + "/oefenspeler/?" + q)
    _speler_klaar(pg)
    pg.page.wait_for_selector("#balk svg.obs", timeout=15000)


def test_weergave_is_die_van_de_site_met_recite_per_lettergreep(bezoeker):
    """Alleluia toon 2 (recite): zelfde plaatje als de site, maar zonder samengevouwen recite."""
    stuk = _stuk_met_plaatje("alleluia/toon-2-kiev/groningen")
    assert stuk.get("svg") and stuk.get("oefen"), "lijst.json wijst naar de site-plaatjes"
    pg = bezoeker
    _open_met_plaatje(pg, stuk)
    assert pg.page.locator("#balk g.note[data-kind='breve'], #balk g.note[data-kind='spacer']").count() == 0
    assert pg.page.locator("#balk g.note").count() > 0
    assert pg.page.locator("#balk text.lyric").count() > 0
    assert pg.page.locator("#balk g.note.ob-mijn").count() > 0, "de eigen stem is gekleurd"
    pg.page.locator("#start").first.click()
    pg.page.wait_for_function("() => document.querySelectorAll('#balk g.note.ob-nu').length > 0")
    pg.page.locator("#start").first.click()


def test_weergave_zonder_recite_is_het_plaatje_van_de_site(bezoeker):
    """Een stuk zonder recite gebruikt het gewone plaatje (geen .oefen.svg)."""
    import json

    lijst = json.loads((SITE_DIR / "oefenspeler" / "lijst.json").read_text(encoding="utf-8"))
    stuk = next(x for x in lijst if x.get("svg") and not x.get("oefen"))
    pg = bezoeker
    _open_met_plaatje(pg, stuk)
    assert pg.page.locator("#balk g.note").count() > 0


def test_ontbrekend_plaatje_valt_terug_op_de_eigen_balk(bezoeker):
    stuk = _stuk_met_plaatje("alleluia/toon-3-znameni/vokn")
    pg = bezoeker
    pg.page.goto(BASIS + "/oefenspeler/?url=/" + stuk["url"].removeprefix("../") + "&svg=/scherm/bestaat-niet.eigen-")
    _speler_klaar(pg)
    pg.page.wait_for_function("() => document.querySelectorAll('#balk svg.ob').length > 0")
    assert pg.page.locator("#balk svg.obs").count() == 0
    # Het ontbrekende plaatje is hier de bedoeling: die 404 is geen fout.
    pg.problemen[:] = [x for x in pg.problemen if "bestaat-niet" not in x]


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
        # Alleen partijen met noten tellen: stille partijen laat de speler weg.
        return sum("<pitch>" in deel for deel in xml.split("<part id=")[1:])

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
    p.wait_for_function("() => document.getElementById('start').getAttribute('aria-label') === 'Stop'")
    p.click("#start")
    p.wait_for_function("() => document.getElementById('start').getAttribute('aria-label') === 'Start'")
    p.click("#volgende")
    p.click("#vorige")
    p.eval_on_selector("#plek", "e => { e.value = 0.4; e.dispatchEvent(new Event('input', {bubbles: true})); }")
    assert p.is_disabled("#wis-merk")
    p.click("#merk")
    assert p.is_enabled("#naar-merk")
    p.click("#naar-merk")
    p.click("#wis-merk")
    assert p.is_disabled("#wis-merk")
    assert p.is_disabled("#naar-merk")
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


def test_inzet_mute_per_stem_en_hoogte_op_de_knop(bezoeker):
    pg = bezoeker
    lijst = json.loads((SITE_DIR / "oefenspeler" / "lijst.json").read_text(encoding="utf-8"))
    stuk = next(s for s in lijst if s["map"] == "communievers/looft-de-heer-in-de-hemelen/hemelum")
    pg.page.goto(BASIS + "/oefenspeler/?url=" + quote(stuk["url"], safe=""))
    _speler_klaar(pg)
    afspelen = pg.page.locator("#m-opties")
    assert afspelen.inner_text().strip() == "Afspelen"
    afspelen.click()
    hoger = pg.page.locator("#p-opties [data-stap=transpose] [data-plus]")
    hoger.click()
    hoger.click()
    assert afspelen.inner_text().strip() == "Afspelen +1"
    afspelen.click()

    onder = pg.page.locator(".os-onder")
    alle = pg.page.locator("#demp-anderen")
    onder.locator("[data-stem-uit]", has_text="T").click()
    assert alle.get_attribute("aria-pressed") == "false"
    alle.click()
    assert onder.locator("[data-stem-uit][aria-pressed=true]").count() == onder.locator("[data-stem-uit]").count()
    pg.page.locator("[data-inzet-kies]").click()
    paneel = pg.page.locator(".inzet-paneel")
    assert "bij \'Afspelen\'" in paneel.inner_text()
    # alleen de eigen stem: een beginnoot
    pg.page.wait_for_function(
        "() => !document.querySelector('.inzet-tonen').textContent.includes(',')"
    )
    alle.click()
    assert onder.locator("[data-stem-uit][aria-pressed=true]").count() == 0
