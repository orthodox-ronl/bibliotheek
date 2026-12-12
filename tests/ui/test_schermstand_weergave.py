"""Het menu {} met de standen VSA / Noten / Noten + VSA (schermpartituur §2.2).

Elk stuk heeft een deel van die standen (data-standen) en opent in
data-stand-open. Een keuze geldt voor de hele pagina; een stuk zonder die stand
blijft in zijn eigen stand. Combinaties: elke stand x elke transliteratiestand,
en de PDF-download volgt de stand.
"""

from __future__ import annotations

import json

import pytest
from hulp import kies_translit
from paginas import params

STANDEN = ["vsa", "noten", "vsa-noten"]
TRANSLIT = ["uit", "latn", "cyrl", "beide"]
BRON_MENU = "summary.score-bron-tip-trigger"
PDF_NAAM = {"vsa": "vsa", "noten": "noten", "vsa-noten": "vsanoten"}

ZICHTBARE_PANELEN = """() => [...document.querySelectorAll('[data-scherm-root]')].map(root =>
  [...root.querySelectorAll(':scope > [data-scherm]')].filter(p => !p.hidden).map(p => p.dataset.scherm))"""

PLAATJES_ZICHTBAAR = """async () => {
  const imgs = [...document.querySelectorAll('[data-scherm-root] > [data-scherm]:not([hidden]) img.vsa-notation')]
    .filter(i => !i.closest('[hidden]'));
  await Promise.all(imgs.map(i => { i.loading = 'eager'; return i.decode().catch(() => {}); }));
  return imgs.map(i => [i.getAttribute('src'), i.complete && i.naturalWidth > 0]);
}"""

# Per stuk: wat hoort zichtbaar te zijn bij deze keuze ("" = niets gekozen)?
VERWACHTE_PANELEN = """(keuze) => [...document.querySelectorAll('[data-scherm-root]')]
  .filter(root => root.querySelector(':scope > [data-scherm]'))
  .map(root => {
    const standen = (root.dataset.standen || '').split(' ').filter(Boolean);
    const wil = keuze && standen.includes(keuze) ? keuze : root.dataset.standOpen;
    const heeft = [...root.querySelectorAll(':scope > [data-scherm]')].map(p => p.dataset.scherm);
    return [heeft.includes(wil) ? wil : heeft[0]];
  })"""

# Geen MuseScore-plaatje op het scherm (alleen een handmatig print-blad mag).
MUSESCORE_ZICHTBAAR = """() => [...document.querySelectorAll('[data-scherm-root] img.vsa-notation')]
  .map(i => i.getAttribute('src'))
  .filter(s => /\\.(mvsa|mscz)(@[^.]*)?(\\.translit[^.]*)?\\.svg$/i.test(s) && !/\\.print\\./i.test(s))"""


def kies_stand(pg, stand: str) -> None:
    # Een koormap-pagina kan meer stukken hebben, elk met een eigen {}-menu: werk
    # met het eerste menu dat deze stand heeft; de keuze geldt voor de hele pagina.
    knop = pg.page.locator(
        f'details.score-bron-tip:has([data-schermstand="{stand}"]) {BRON_MENU}'
    ).first
    knop.click()
    menu = pg.page.locator("details.score-bron-tip[open]").first
    menu.locator(f'[data-schermstand-switch][data-schermstand="{stand}"]').click()


def gedrukt_per_stuk(pg) -> list[list[str]]:
    """Per stuk met menu: de ingedrukte stand(en)."""
    return pg.page.evaluate(
        "() => [...document.querySelectorAll('.score-bundle')]"
        ".filter(b => b.querySelector('[data-schermstand-switch]'))"
        ".map(b => [...b.querySelectorAll('[data-schermstand-switch]')]"
        ".filter(k => k.getAttribute('aria-pressed') === 'true').map(k => k.dataset.schermstand))"
    )


def verwacht_gedrukt(pg, keuze: str) -> list[list[str]]:
    return pg.page.evaluate(
        """(keuze) => [...document.querySelectorAll('.score-bundle')]
          .filter(b => b.querySelector('[data-schermstand-switch]'))
          .map(b => {
            const root = b.querySelector('[data-scherm-root]');
            const standen = (root.dataset.standen || '').split(' ');
            return [keuze && standen.includes(keuze) ? keuze : root.dataset.standOpen];
          })""",
        keuze,
    )


def verwacht(pg, keuze: str) -> list[list[str]]:
    return pg.page.evaluate(VERWACHTE_PANELEN, keuze)


def zichtbaar(pg) -> list[list[str]]:
    return [r for r in pg.page.evaluate(ZICHTBARE_PANELEN) if r]


@pytest.mark.parametrize("adres", params("schermstand", 3))
def test_schermstand_knoppen_tonen_het_juiste_blad(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    assert zichtbaar(pg) == verwacht(pg, ""), "bij binnenkomst: elk stuk in zijn eigen stand"
    assert gedrukt_per_stuk(pg) == verwacht_gedrukt(pg, "")
    assert not pg.page.evaluate(MUSESCORE_ZICHTBAAR), "MuseScore-plaatje op het scherm"
    for stand in STANDEN + ["noten"]:
        if not pg.page.locator(f'[data-schermstand="{stand}"]').count():
            continue
        kies_stand(pg, stand)
        assert gedrukt_per_stuk(pg) == verwacht_gedrukt(pg, stand), f"na klik op {stand}"
        assert zichtbaar(pg) == verwacht(pg, stand), f"na klik op {stand}: {zichtbaar(pg)}"
        # Het menu klapt na een keuze weer dicht.
        assert not pg.page.locator("details.score-bron-tip[open]").count()
        plaatjes = pg.page.evaluate(PLAATJES_ZICHTBAAR)
        assert plaatjes, f"stand {stand}: geen enkel plaatje zichtbaar"
        kapot = [src for src, ok in plaatjes if not ok]
        assert not kapot, f"stand {stand}: plaatjes niet geladen: {kapot[:3]}"


@pytest.mark.parametrize("adres", params("schermstand", 2))
@pytest.mark.parametrize("stand", ["noten", "vsa-noten"])
def test_schermstand_wordt_niet_onthouden(bezoeker, adres, stand):
    pg = bezoeker
    pg.gaan(adres)
    kies_stand(pg, stand)
    pg.page.reload()
    pg.page.wait_for_load_state("networkidle")
    assert gedrukt_per_stuk(pg) == verwacht_gedrukt(pg, "")
    assert zichtbaar(pg) == verwacht(pg, "")


@pytest.mark.parametrize("adres", params("schermstand", 2, en=("translit",)))
@pytest.mark.parametrize("stand", STANDEN)
def test_schermstand_samen_met_elke_transliteratiestand(bezoeker, adres, stand):
    pg = bezoeker
    pg.gaan(adres)
    if not pg.page.locator(f'[data-schermstand="{stand}"]').count():
        pytest.skip(f"geen stuk met stand {stand} op deze pagina")
    kies_stand(pg, stand)
    voor = gedrukt_per_stuk(pg)
    for t in TRANSLIT:
        kies_translit(pg, t)
        assert gedrukt_per_stuk(pg) == voor, f"{stand} + translit {t}: schermstand veranderde"
        plaatjes = pg.page.evaluate(PLAATJES_ZICHTBAAR)
        assert plaatjes, f"{stand} + translit {t}: niets zichtbaar"
        assert all(ok for _, ok in plaatjes), f"{stand} + translit {t}: kapotte plaatjes"


def test_geen_vsa_partituur_knoppen_meer(bezoeker):
    """De losse knoppen VSA | Partituur zijn opgegaan in het {}-menu."""
    from paginas import paginas_met

    adressen = paginas_met("schermstand", 400)[:1]
    if not adressen:
        pytest.skip("geen pagina met het {}-menu in deze build")
    pg = bezoeker
    pg.gaan(adressen[0])
    assert not pg.page.locator("[data-weergave-kies], .score-weergave").count()


def test_koormap_opent_met_de_stand_van_elk_stuk(bezoeker):
    """Ook wie vroeger iets koos (oude localStorage-waarde) ziet de standaard."""
    from paginas import paginas_met

    koormap = [a for a in paginas_met("schermpaneel", 400) if a.startswith("/koormappen/")][:1]
    if not koormap:
        pytest.skip("geen koormappagina met Noten-paneel in deze build")
    pg = bezoeker
    pg.page.add_init_script("localStorage.setItem('bibliotheek-schermstand', 'vsa-noten')")
    pg.gaan(koormap[0])
    assert zichtbaar(pg) == verwacht(pg, ""), "oude opgeslagen keuze telt niet mee"


@pytest.mark.parametrize("adres", params("standpdf", 3))
def test_downloadknop_volgt_de_schermstand(bezoeker, adres):
    """Zonder keuze de gewone PDF; een stand met een eigen PDF geeft die PDF."""
    pg = bezoeker
    pg.gaan(adres)
    knop = pg.page.locator("[data-pagina-pdf-download]").first
    alle = json.loads(knop.get_attribute("data-stand-pdfs"))
    gewoon = knop.get_attribute("data-pdf-uit")
    assert knop.get_attribute("href") == gewoon
    for stand in STANDEN:
        if not pg.page.locator(f'[data-schermstand="{stand}"]').count():
            continue
        kies_stand(pg, stand)
        wil = alle.get(stand, {}).get("uit", gewoon)
        assert knop.get_attribute("href") == wil, f"stand {stand}"
        if stand in alle:
            assert f"weergave-{PDF_NAAM[stand]}" in wil
    pg.page.reload()
    pg.page.wait_for_load_state("networkidle")
    assert knop.get_attribute("href") == gewoon, "na herladen: weer de gewone PDF"
