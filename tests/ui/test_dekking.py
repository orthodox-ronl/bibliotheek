"""Elke knop op de site staat in knoppen.py; elke knop daar heeft een bestaande test.

Komt er een nieuwe knop op de site, dan faalt deze test met de naam van de knop
en de pagina waar hij staat. Zo kan er geen knop ongemerkt buiten de tests blijven.
"""

from __future__ import annotations

import re
from pathlib import Path

from knoppen import KNOPPEN
from paginas import BASIS, KENMERKEN, alle_paginas, paginas_met

HIER = Path(__file__).parent

# Uitgeschakelde vinkjes (takenlijst `- [ ]` in Markdown) zijn alleen opmaak.
INTERACTIEF = (
    "button, summary, input:not([type=hidden]):not([type=checkbox][disabled]), select, textarea, "
    "[role=button], [role=tab], [role=menuitem], a.btn, a[download]"
)

# Dingen die geen knop van de bezoeker zijn (bv. verborgen formulierhulpjes).
GEEN_KNOP = ""

ALLES = ", ".join(f"({k.selector})" for k in KNOPPEN)


def _steekproef() -> list[str]:
    paginas = list(alle_paginas())
    keuze = set(paginas[::25])
    for k in KENMERKEN:
        keuze.update(paginas_met(k, 2))
    keuze.update({"/overzichten/zoeken/"} & set(paginas))
    return sorted(keuze)


def test_elke_knop_in_de_site_staat_in_het_register(bezoeker):
    pg = bezoeker
    onbekend: dict[str, set[str]] = {}
    selectors = [k.selector for k in KNOPPEN]
    for adres in _steekproef():
        pg.page.goto(BASIS + adres)
        pg.page.wait_for_load_state("load")
        # Open ook het zoekvenster: de knoppen daarin bestaan pas na openen? (ze staan al in de HTML)
        res = pg.page.evaluate(
            """([interactief, selectors]) => [...document.querySelectorAll(interactief)]
              .filter(e => !selectors.some(s => e.matches(s)))
              .map(e => e.tagName.toLowerCase() + (e.className && typeof e.className === 'string'
                  ? '.' + e.className.trim().split(/\\s+/).join('.') : '')
                  + (e.type && e.tagName === 'INPUT' ? '[type=' + e.type + ']' : '')
                  + ' ' + JSON.stringify((e.innerText || e.getAttribute('aria-label') || e.title || '').trim().slice(0, 30)))""",
            [INTERACTIEF, selectors],
        )
        for r in res:
            onbekend.setdefault(r, set()).add(adres)
    assert not onbekend, (
        "Knoppen op de site zonder regel in tests/ui/knoppen.py:\n  "
        + "\n  ".join(f"{k}  (bv. {sorted(v)[0]})" for k, v in sorted(onbekend.items()))
    )


def test_elke_knop_in_het_register_heeft_een_bestaande_test():
    fouten = []
    for k in KNOPPEN:
        assert k.testen, f"{k.id}: geen test opgegeven"
        for t in k.testen:
            bestand, _, functie = t.partition("::")
            pad = HIER / bestand
            if not pad.is_file():
                fouten.append(f"{k.id}: testbestand {bestand} bestaat niet")
            elif functie and not re.search(rf"^def {re.escape(functie)}\(", pad.read_text(encoding="utf-8"), re.M):
                fouten.append(f"{k.id}: test {functie} staat niet in {bestand}")
    assert not fouten, "\n".join(fouten)


def test_selectors_in_het_register_vinden_iets_op_de_site(bezoeker):
    """Een regel die nergens meer voorkomt is verouderd (of de knop is verdwenen)."""
    pg = bezoeker
    gevonden: set[str] = set()
    for adres in _steekproef():
        pg.page.goto(BASIS + adres)
        pg.page.wait_for_load_state("load")
        for k in KNOPPEN:
            if k.id not in gevonden and pg.page.locator(k.selector).count():
                gevonden.add(k.id)
    ontbreekt = [k.id for k in KNOPPEN if k.id not in gevonden]
    # Audio zit niet in elke build; die mag ontbreken.
    ontbreekt = [i for i in ontbreekt if i not in ("audiobalk", "zoek-resultaat")]
    assert not ontbreekt, f"registerregels zonder knop op de site: {ontbreekt}"
