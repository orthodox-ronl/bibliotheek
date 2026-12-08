"""Het menu {} (Noten / Noten + VSA / MuseScore, of Standaard SVG) en de knoppen VSA / Partituur.

Combinaties: elke schermstand x elke transliteratiestand, en Noten/Noten + VSA
samen met de weergave VSA/Partituur.
"""

from __future__ import annotations

import json

import pytest
from hulp import kies_translit, open_menu
from paginas import params

STANDEN = ["svg", "noten", "vsa-noten"]
TRANSLIT = ["uit", "latn", "cyrl", "beide"]
BRON_MENU = "summary.score-bron-tip-trigger"

ZICHTBARE_PANELEN = """() => [...document.querySelectorAll('[data-scherm-root]')].map(root =>
  [...root.querySelectorAll(':scope > [data-scherm]')].filter(p => !p.hidden).map(p => p.dataset.scherm))"""

PLAATJES_ZICHTBAAR = """async () => {
  const imgs = [...document.querySelectorAll('[data-scherm-root] > [data-scherm]:not([hidden]) img.vsa-notation')]
    .filter(i => !i.closest('[hidden]'));
  await Promise.all(imgs.map(i => { i.loading = 'eager'; return i.decode().catch(() => {}); }));
  return imgs.map(i => [i.getAttribute('src'), i.complete && i.naturalWidth > 0]);
}"""


def kies_stand(pg, stand: str) -> None:
    # Een koormap-pagina kan meer stukken hebben, elk met een eigen {}-menu: werk
    # met het eerste (open) menu, zoals een bezoeker; de keuze geldt voor de hele pagina.
    open_menu(pg, BRON_MENU)
    menu = pg.page.locator("details.score-bron-tip[open]").first
    menu.locator(f'[data-schermstand-switch][data-schermstand="{stand}"]').click()


def gedrukt(pg) -> list[str]:
    # Meer menu's op een pagina (koormap): elk hoort dezelfde stand te tonen.
    return pg.page.evaluate(
        "() => [...new Set([...document.querySelectorAll('[data-schermstand-switch]')]"
        ".filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.dataset.schermstand))]"
    )


# Per blad: wat hoort zichtbaar te zijn bij deze keuze ("" = niets gekozen)?
VERWACHTE_PANELEN = """(keuze) => [...document.querySelectorAll('[data-scherm-root]')]
  .filter(root => root.querySelector(':scope > [data-scherm]'))
  .map(root => {
    const heeft = [...root.querySelectorAll(':scope > [data-scherm]')].map(p => p.dataset.scherm);
    let wil = keuze || (root.hasAttribute('data-eigen-standaard') ? 'noten' : 'svg');
    if (root.hasAttribute('data-scorebron-dual') && root.getAttribute('data-scorebron-active') === 'vsa') wil = 'svg';
    return [heeft.includes(wil) ? wil : heeft[0]];
  })"""


def verwacht(pg, keuze: str) -> list[list[str]]:
    return pg.page.evaluate(VERWACHTE_PANELEN, keuze)


def zichtbaar(pg) -> list[list[str]]:
    return [r for r in pg.page.evaluate(ZICHTBARE_PANELEN) if r]


def eerste_blad_is_eigen(pg) -> bool:
    return pg.page.evaluate(
        "() => !!document.querySelector('details.score-bron-tip').closest('.score-bundle')"
        ".querySelector('[data-scherm-root][data-eigen-standaard]')"
    )


@pytest.mark.parametrize("adres", params("schermstand", 3))
def test_schermstand_knoppen_tonen_het_juiste_blad(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    assert zichtbaar(pg) == verwacht(pg, ""), "bij binnenkomst: Noten (eigen blad), anders SVG"
    for stand in STANDEN + ["svg"]:
        kies_stand(pg, stand)
        # «Standaard SVG» (blad zonder eigen standaard) wist de keuze.
        keuze = "" if stand == "svg" and not eerste_blad_is_eigen(pg) else stand
        assert (pg.ls("bibliotheek-schermstand") or "") == keuze
        if keuze:
            assert gedrukt(pg) == [stand], f"na klik op {stand}: ingedrukt {gedrukt(pg)}"
        assert zichtbaar(pg) == verwacht(pg, keuze), f"na klik op {stand}: {zichtbaar(pg)}"
        # Het menu klapt na een keuze weer dicht.
        assert not pg.page.locator("details.score-bron-tip").first.evaluate("e => e.open")
        plaatjes = pg.page.evaluate(PLAATJES_ZICHTBAAR)
        assert plaatjes, f"stand {stand}: geen enkel plaatje zichtbaar"
        kapot = [src for src, ok in plaatjes if not ok]
        assert not kapot, f"stand {stand}: plaatjes niet geladen: {kapot[:3]}"


@pytest.mark.parametrize("adres", params("schermstand", 2))
@pytest.mark.parametrize("stand", ["noten", "vsa-noten"])
def test_schermstand_blijft_na_herladen(bezoeker, adres, stand):
    pg = bezoeker
    pg.gaan(adres)
    kies_stand(pg, stand)
    pg.page.reload()
    pg.page.wait_for_load_state("networkidle")
    assert gedrukt(pg) == [stand]
    assert all(r == [stand] for r in pg.page.evaluate(ZICHTBARE_PANELEN))


@pytest.mark.parametrize("adres", params("schermstand", 2, en=("translit",)))
@pytest.mark.parametrize("stand", STANDEN)
def test_schermstand_samen_met_elke_transliteratiestand(bezoeker, adres, stand):
    pg = bezoeker
    pg.gaan(adres)
    kies_stand(pg, stand)
    voor = gedrukt(pg)
    for t in TRANSLIT:
        kies_translit(pg, t)
        assert gedrukt(pg) == voor, f"{stand} + translit {t}: schermstand veranderde"
        plaatjes = pg.page.evaluate(PLAATJES_ZICHTBAAR)
        assert plaatjes, f"{stand} + translit {t}: niets zichtbaar"
        assert all(ok for _, ok in plaatjes), f"{stand} + translit {t}: kapotte plaatjes"


@pytest.mark.parametrize("adres", params("weergave", 3))
def test_weergave_vsa_en_partituur(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    knoppen = pg.page.locator(".score-weergave [data-weergave-kies]")
    assert knoppen.count() >= 2
    for bron in ["partituur", "vsa", "partituur", "vsa"]:
        pg.page.locator(f'.score-weergave [data-weergave-kies="{bron}"]').first.click()
        pressed = pg.page.evaluate(
            "() => [...document.querySelectorAll('.score-weergave [data-weergave-kies]')]"
            ".filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.dataset.weergaveKies)"
        )
        assert pressed == [bron], f"na klik op {bron}: ingedrukt {pressed}"
        # Noten / Noten + VSA (eigen muziekrenderer) zijn ook de partituur.
        zichtbaar = pg.page.evaluate(
            "() => [...new Set([...document.querySelectorAll('.vsa-container')]"
            ".filter(b => !b.hidden && !b.closest('[hidden]'))"
            ".map(b => b.closest('[data-scherm=\"noten\"], [data-scherm=\"vsa-noten\"]') ? 'partituur' : b.dataset.scorebron)"
            ".filter(Boolean))]"
        )
        assert zichtbaar == [bron], f"na klik op {bron} zichtbaar: {zichtbaar}"


@pytest.mark.parametrize("adres", params("weergave", 2, en=("translit",)))
@pytest.mark.parametrize("bron", ["partituur", "vsa"])
def test_weergave_samen_met_elke_transliteratiestand(bezoeker, adres, bron):
    pg = bezoeker
    pg.gaan(adres)
    pg.page.locator(f'.score-weergave [data-weergave-kies="{bron}"]').first.click()
    for t in TRANSLIT:
        kies_translit(pg, t)
        # Per zichtbaar translit-paneel: de gekozen weergave, of (als dat paneel die niet
        # heeft) wat er wel is. Zo staat het ook in score-scorebron.js.
        fouten = pg.page.evaluate(
            """(bron) => [...document.querySelectorAll('[data-translit-view]')]
              .filter(p => !p.hidden && !p.closest('[hidden]'))
              .map(p => {
                const boxes = [...p.querySelectorAll('.vsa-container[data-scorebron]')];
                if (!boxes.length) return null;
                const heeft = boxes.some(b => b.dataset.scorebron === bron);
                const zichtbaar = [...new Set(boxes.filter(b => !b.hidden).map(b => b.dataset.scorebron))];
                const goed = heeft ? (zichtbaar.length === 1 && zichtbaar[0] === bron) : zichtbaar.length === 1;
                return goed ? null : `${p.dataset.translitView}/${p.dataset.translitForModus || ''}: ${zichtbaar}`;
              }).filter(Boolean)""",
            bron,
        )
        assert not fouten, f"{bron} + translit {t}: {fouten}"
        pressed = pg.page.evaluate(
            "() => [...document.querySelectorAll('.score-weergave [data-weergave-kies]')]"
            ".filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.dataset.weergaveKies)"
        )
        assert pressed == [bron]


@pytest.mark.parametrize("adres", params("weergave", 3, en=("schermstand",)))
def test_noten_kiezen_zet_de_weergave_op_partituur(bezoeker, adres):
    """Noten en Noten + VSA zijn partituurtekeningen: de weergave springt dan naar Partituur."""
    pg = bezoeker
    pg.gaan(adres)
    pg.page.locator('.score-weergave [data-weergave-kies="vsa"]').first.click()
    kies_stand(pg, "noten")
    # Een koormap heeft meer stukken: bij alle stukken hoort Partituur ingedrukt te zijn.
    pressed = pg.page.evaluate(
        "() => [...new Set([...document.querySelectorAll('.score-weergave [data-weergave-kies]')]"
        ".filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.dataset.weergaveKies))]"
    )
    assert pressed == ["partituur"], f"na Noten: weergave {pressed}"


@pytest.mark.parametrize("adres", params("weergave", 3, en=("download",)))
def test_downloadknop_volgt_de_weergave(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    knop = pg.page.locator("[data-pagina-pdf-download]").first
    raw = knop.get_attribute("data-weergave-pdfs")
    if not raw:
        pytest.skip("deze pagina heeft geen weergave-afhankelijke PDF")
    bekend = {u for variant in json.loads(raw).values() for u in variant.values()}
    standaard = knop.get_attribute("data-pdf-uit")
    if standaard:
        bekend.add(standaard)
    for bron in ["partituur", "vsa"]:
        pg.page.locator(f'.score-weergave [data-weergave-kies="{bron}"]').first.click()
        href = knop.get_attribute("href")
        assert href in bekend, f"weergave {bron}: downloadknop wijst naar onbekende PDF {href}"


@pytest.mark.parametrize("stand", ["noten", "vsa-noten"])
def test_koormap_volgt_de_gekozen_schermstand(bezoeker, stand):
    """Koormappen hebben geen {}-menu, maar volgen wel de keuze die op de catalogus is gemaakt."""
    from paginas import paginas_met

    koormap = [a for a in paginas_met("schermpaneel", 400) if a.startswith("/koormappen/")][:1]
    if not koormap:
        pytest.skip("geen koormappagina met Noten-paneel in deze build")
    pg = bezoeker
    pg.page.add_init_script(f"localStorage.setItem('bibliotheek-schermstand', '{stand}')")
    pg.gaan(koormap[0])
    zichtbaar = pg.page.evaluate(ZICHTBARE_PANELEN)
    assert zichtbaar and all(z == [stand] for z in zichtbaar), f"koormap toont {zichtbaar}, verwacht {stand}"


@pytest.mark.parametrize("adres", params("standpdf", 3))
def test_downloadknop_volgt_de_schermstand(bezoeker, adres):
    """Noten = de gewone PDF; Noten + VSA en MuseScore hebben een eigen PDF."""
    pg = bezoeker
    pg.gaan(adres)
    knop = pg.page.locator("[data-pagina-pdf-download]").first
    alle = json.loads(knop.get_attribute("data-stand-pdfs"))
    standaard = alle.get("standaard")
    if not standaard or not pg.page.locator("details.score-bron-tip").count():
        pytest.skip("geen eigen stuk in de standaard-weergave van dit blad")
    noten = knop.get_attribute("data-pdf-uit")
    assert knop.get_attribute("href") == noten
    for stand, naam in (("vsa-noten", "vsanoten"), ("svg", "musescore")):
        if stand == "svg" and not eerste_blad_is_eigen(pg):
            continue
        pg.page.evaluate("s => localStorage.setItem('bibliotheek-schermstand', s)", stand)
        pg.page.reload()
        pg.page.wait_for_load_state("networkidle")
        assert knop.get_attribute("href") == standaard[naam]["uit"], stand
    kies_stand(pg, "noten")
    assert knop.get_attribute("href") == noten
