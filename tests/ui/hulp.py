"""Kleine hulpfuncties voor de UI-tests."""

from __future__ import annotations

# Transliteratie: een bezoeker klikt op het label (het vinkje zelf is onzichtbaar).
def translit_label(pg, modus: str):
    return pg.page.locator(f'label:has(input[data-translit-modus="{modus}"])')


def translit_vinkjes(pg) -> dict[str, bool]:
    return pg.page.evaluate(
        """() => Object.fromEntries([...document.querySelectorAll('input[data-translit-modus]')]
            .map(i => [i.dataset.translitModus, i.checked]))"""
    )


def translit_stand(pg) -> str:
    return pg.page.evaluate("() => document.documentElement.dataset.translitModus || 'uit'")


def kies_translit(pg, gewenst: str) -> None:
    """Zet de twee transliteratieknoppen zoals een bezoeker: uit, latn, cyrl of beide."""
    wil = {"uit": (False, False), "latn": (True, False), "cyrl": (False, True), "beide": (True, True)}[gewenst]
    for modus, aan in zip(("latn", "cyrl"), wil):
        if translit_vinkjes(pg).get(modus) != aan:
            translit_label(pg, modus).click()
    assert translit_stand(pg) == gewenst, f"stand {translit_stand(pg)!r}, verwacht {gewenst!r}"


def zichtbare_translit_panelen(pg) -> list[str]:
    """Welke translit-weergaven (uit/latn/cyrl/beide) zijn er niet verborgen?"""
    return pg.page.evaluate(
        """() => [...new Set([...document.querySelectorAll('[data-translit-view]')]
            .filter(e => !e.hidden && !e.closest('[hidden]'))
            .map(e => e.dataset.translitView === 'uit' ? 'uit' : e.dataset.translitForModus))]"""
    )


def open_menu(pg, samenvatting: str) -> None:
    """Klap een <details>-menu (bv. 'summary.score-bron-tip-trigger') open als het dicht is."""
    el = pg.page.locator(samenvatting).first
    if not el.evaluate("e => e.closest('details').open"):
        el.click()
    assert el.evaluate("e => e.closest('details').open"), f"menu {samenvatting} ging niet open"
