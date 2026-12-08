"""Vorige/volgende-pijlen in koormappen: ook een blad dat alleen in zijn map staat krijgt ze."""

from __future__ import annotations

import pytest

ENIG_KIND = [
    ("/koormappen/hemelum/liturgie-weekdagen/08-trisagion/8a-trisagion-slav/", "(7d)", "(9a)"),
    ("/koormappen/hemelum/liturgie-zondag/08-trisagion/8a-trisagion-slav/", "(7d)", "(9)"),
]


@pytest.mark.parametrize("adres,vorige,volgende", ENIG_KIND)
def test_enig_blad_in_map_loopt_mee_met_de_map_erboven(bezoeker, adres, vorige, volgende):
    pg = bezoeker
    pg.gaan(adres)
    prev = pg.page.locator(".koormap-liturgie-nav--top .koormap-liturgie-nav-slot--prev .koormap-liturgie-nav-label")
    nxt = pg.page.locator(".koormap-liturgie-nav--top .koormap-liturgie-nav-slot--next .koormap-liturgie-nav-label")
    assert prev.count() == 1 and prev.inner_text().startswith(vorige), "terug-link ontbreekt of wijst verkeerd"
    assert nxt.count() == 1 and nxt.inner_text().startswith(volgende), "heen-link ontbreekt of wijst verkeerd"
