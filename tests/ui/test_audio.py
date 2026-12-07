"""Beluisteren: de audiobalk (afspelen, 10 s terug/vooruit, snelheid, sluiten) en de
afspeelknoppen in de zoekresultaten. Alleen als de build audiobestanden bevat."""

from __future__ import annotations

import pytest
from conftest import SITE_DIR
from paginas import params


def _heeft_audio() -> bool:
    cat = SITE_DIR / "catalogus"
    return cat.is_dir() and any(cat.rglob("*.mp3"))


pytestmark = pytest.mark.skipif(not _heeft_audio(), reason="deze build bevat geen audiobestanden (mp3) bij de stukken")


@pytest.mark.parametrize("adres", params("audio", 2, en=("oefenmenu",)))
def test_audiobalk_opent_bedient_en_sluit(bezoeker, adres):
    pg = bezoeker
    pg.gaan(adres)
    balk = pg.page.locator("#score-audio-bar")
    assert balk.is_hidden()
    link = pg.page.locator("a.score-audio-play:visible, .score-oefen-tip-panel a.score-audio-play").first
    if not link.is_visible():
        pg.page.locator("summary.score-oefen-tip-trigger").first.click()
    link.click()
    balk.wait_for(state="visible", timeout=5000)
    assert pg.page.locator(".score-audio-bar-title").inner_text().strip()
    assert pg.page.evaluate("() => document.getElementById('score-audio-bar-element').getAttribute('src')")
    for sel in (".score-audio-bar-skip[data-skip='-10']", ".score-audio-bar-skip[data-skip='10']", ".score-audio-bar-play"):
        pg.page.locator(sel).click()
    rate = pg.page.locator(".score-audio-bar-rate-select")
    for waarde in rate.locator("option").evaluate_all("o => o.map(x => x.value)"):
        rate.select_option(waarde)
    pg.page.locator(".score-audio-bar-close").click()
    assert balk.is_hidden()


def test_afspeelknop_in_zoekresultaten(bezoeker):
    pg = bezoeker
    pg.gaan("/overzichten/zoeken/")
    pg.page.locator(".catalogus-zoek-input:visible").first.fill("trisagion")
    pg.page.wait_for_selector(".catalogus-zoek-play", timeout=8000)
    pg.page.locator(".catalogus-zoek-rate-trigger:visible").first.click()
    opties = pg.page.locator(".catalogus-zoek-rate-option:visible")
    assert opties.count() >= 2
    opties.nth(1).click()
    pg.page.locator(".catalogus-zoek-play:visible").first.click()
    pg.page.wait_for_timeout(300)
