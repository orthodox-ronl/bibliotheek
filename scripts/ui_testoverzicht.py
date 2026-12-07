"""Maakt de handleidingpagina over de UI-tests uit het knoppenregister.

Het register ``tests/ui/knoppen.py`` is de enige plek waar staat welke knoppen
de site heeft en welke test elke knop dekt. Dit script zet dat register om in
de pagina ``content-source/handleiding/ci/ui-tests.md``, zodat de handleiding
niet kan afwijken van wat de tests werkelijk doen.

Gebruik (vanuit de map ``bibliotheek``)::

    python scripts/ui_testoverzicht.py --schrijf      # pagina opnieuw maken
    python scripts/ui_testoverzicht.py --controleer   # faalt als de pagina verouderd is
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
REGISTER = REPO / "tests" / "ui" / "knoppen.py"
DOEL = REPO / "content-source" / "handleiding" / "ci" / "ui-tests.md"

KOP = """---
title: "UI-tests: welke knoppen worden getest"
linkTitle: "UI-tests"
weight: 20
---

<!-- Deze pagina wordt gemaakt door scripts/ui_testoverzicht.py uit tests/ui/knoppen.py.
     Niet met de hand wijzigen: pas het register aan en draai het script opnieuw. -->

# UI-tests: welke knoppen worden getest

De UI-tests openen de gebouwde site in een echte browser (Chromium, zonder
beeldscherm) en bedienen de knoppen zoals een koorlid dat doet. Zo merkt de CI
op dat een wijziging in de site een knop heeft stukgemaakt, ook als de
bouw zelf slaagt. De tests staan in de map `tests\\ui`.

Hieronder staat per knop, of per groep knoppen, wat er gecontroleerd wordt.
Staat er op de site een knop die niet in deze lijst voorkomt, dan faalt de test
`test_dekking.py`. Een nieuwe knop kan dus niet ongemerkt buiten de tests blijven.

Naast deze knoppen controleert een algemene test of elke pagina laadt zonder
foutmeldingen in de browser, zonder kapotte afbeeldingen en zonder dat de
pagina breder wordt dan het scherm. Die test draait op een laptopscherm en op
een telefoonscherm.

## Welke knoppen worden getest

| Knop | Waar op de site | Wat wordt gecontroleerd | Testbestand |
| --- | --- | --- | --- |
"""

VOET = """
## Combinaties

De tests bedienen niet alleen elke knop los, maar ook combinaties. De
transliteratieknop kent vier standen; de tests gaan door alle vier de standen en
alle overgangen daartussen, controleren dat de gekozen stand blijft staan na
verversen en op een andere pagina, en dat de downloadknop en de Coria-link bij
de gekozen stand horen. De schermstand (Standaard SVG, Noten, Noten + VSA) en de
weergave (VSA of Partituur) worden gecombineerd met elke transliteratiestand.
De inzetregel wordt gecombineerd met de transliteratie. Bij de downloadknop
wordt echt een bestand binnengehaald en gecontroleerd dat het een PDF is.

## Zelf draaien

Hoe de CI deze tests in GitHub draait, staat op de pagina [Wat doet de CI](../). Lokaal draai je de tests
met de opdrachten die in `tests\\ui\\conftest.py` bovenaan staan.
"""


def _laad():
    spec = importlib.util.spec_from_file_location("knoppen", REGISTER)
    mod = importlib.util.module_from_spec(spec)
    sys.modules.setdefault("knoppen", mod)
    spec.loader.exec_module(mod)
    return mod.KNOPPEN


def _cel(tekst: str) -> str:
    return tekst.replace("|", "\\|").replace("\n", " ")


def maak() -> str:
    rijen = []
    for k in _laad():
        bestanden = sorted({t.split("::")[0] for t in k.testen})
        rijen.append(
            f"| {_cel(k.naam)} | {_cel(k.waar)} | {_cel(k.combinaties[0].upper() + k.combinaties[1:])}. "
            f"| {', '.join('`' + b + '`' for b in bestanden)} |"
        )
    return KOP + "\n".join(rijen) + "\n" + VOET


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--schrijf", action="store_true")
    g.add_argument("--controleer", action="store_true")
    a = ap.parse_args(argv)
    nieuw = maak()
    if a.schrijf:
        DOEL.parent.mkdir(parents=True, exist_ok=True)
        DOEL.write_text(nieuw, encoding="utf-8", newline="\n")
        print(f"Geschreven: {DOEL.relative_to(REPO)}")
        return 0
    if not DOEL.is_file() or DOEL.read_text(encoding="utf-8") != nieuw:
        print(
            "UI-TESTOVERZICHT-VEROUDERD\n"
            "  De handleidingpagina over de UI-tests komt niet overeen met tests/ui/knoppen.py.\n"
            "  Oplossing: draai `python scripts\\ui_testoverzicht.py --schrijf` en neem de pagina mee."
        )
        return 1
    return 0


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="ui_testoverzicht"))
