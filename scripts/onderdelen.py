"""Maak de koormap-pagina's uit de lijst ``onderdelen`` in een ``_index.md``.

Een koormap hoeft voor een onderdeel dat uit een blad komt geen eigen map in git
te hebben: een regel in de lijst is genoeg::

    onderdelen:
      - map: 07d-dialoog-met-diaken      # wordt het webadres
        volgorde: 74
        nummer: "7d"                     # mag weg
        titel: "Dialoog met de Diaken"
        blad: hemelum/dialoog-met-diaken
        nummer_op_blad: true             # false: blad toont alleen de titel
        kop_opmaak: groot                # mag weg: opmaak van de kop
        kop_toevoeging: " / Ектения"     # mag weg: tekst achter de titel

Dit script schrijft per regel ``<map>/index.md``, zodat de site, de PDF's en de
controles er een gewone pagina aan hebben. Zo'n map staat niet in git (hij heeft
een ``.gitignore`` met ``*``) en wordt opgeruimd als de regel verdwijnt.

Voorbeeld (PowerShell):  python scripts\\onderdelen.py
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import yaml

import bladen
from cli_help import make_parser

ROOT = Path(__file__).resolve().parent.parent
KOORMAPPEN = ROOT / "content-source" / "koormappen"
MERK = "# Gemaakt uit de lijst 'onderdelen' in ../_index.md: hier niets wijzigen."

_FRONTMATTER = re.compile(r"\A﻿?---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)
_MAPNAAM = re.compile(r"[a-z0-9][a-z0-9-]*")
_VERPLICHT = ("map", "volgorde", "titel", "blad")
_BEKEND = {
    *_VERPLICHT,
    "nummer",
    "nummer_op_blad",
    "weergave",
    "publicatiestatus",
    "kop_opmaak",
    "kop_toevoeging",
}


def _fout(waar: Path, wat: str, oplossing: str) -> ValueError:
    return ValueError(f"{waar}: {wat}\n  Oplossing: {oplossing}")


def regels(index: Path) -> list[dict]:
    """De gecontroleerde lijst ``onderdelen`` van een ``_index.md``."""
    gevonden = _FRONTMATTER.match(index.read_text(encoding="utf-8"))
    if not gevonden:
        return []
    lijst = (yaml.safe_load(gevonden.group(1)) or {}).get("onderdelen") or []
    namen: set[str] = set()
    for regel in lijst:
        if not isinstance(regel, dict):
            raise _fout(index, "een regel onder onderdelen is geen blok.",
                        "begin elke regel met '- map:'.")
        mist = [k for k in _VERPLICHT if k not in regel]
        onbekend = sorted(set(regel) - _BEKEND)
        if mist or onbekend:
            raise _fout(index, f"onderdeel {regel.get('map', '?')}: "
                        f"ontbreekt {mist}, onbekend {onbekend}.",
                        f"gebruik alleen {sorted(_BEKEND)}.")
        naam = str(regel["map"])
        if not _MAPNAAM.fullmatch(naam) or naam in namen:
            raise _fout(index, f"map '{naam}' is dubbel of ongeldig.",
                        "gebruik kleine letters, cijfers en streepjes; elke naam een keer.")
        namen.add(naam)
        if not bladen.bestand(str(regel["blad"])).is_file():
            raise _fout(index, f"blad '{regel['blad']}' bestaat niet.",
                        f"maak content-source/bladen/{regel['blad']}.md of verbeter de naam.")
    return lijst


def _yaml_tekst(waarde: str) -> str:
    return json.dumps(waarde, ensure_ascii=False)


def _datum(bestanden: list[Path]) -> str:
    """Datum (JJJJ-MM-DD) van de laatste commit op *bestanden*, of leeg.

    Zonder dit zou de site bij een pagina die niet in git staat de bouwdag als
    "Bijgewerkt" tonen.
    """
    try:
        uit = subprocess.run(
            ["git", "log", "-1", "--format=%as", "--", *[str(b.resolve()) for b in bestanden]],
            cwd=bestanden[0].parent,
            capture_output=True,
            text=True,
        )
    except OSError:
        return ""
    return uit.stdout.strip() if uit.returncode == 0 else ""


def pagina(regel: dict, datum: str = "") -> str:
    """De tekst van ``index.md`` voor een regel uit de lijst."""
    nummer = regel.get("nummer")
    titel = str(regel["titel"])
    volledig = f"({nummer}) {titel}" if nummer else titel
    op_blad = regel.get("nummer_op_blad", True)
    kop = [
        "---",
        MERK,
        f"title: {_yaml_tekst(volledig)}",
        f"weight: {int(regel['volgorde'])}",
        f"publicatiestatus: {regel.get('publicatiestatus', 'reviewable')}",
        "automatische_inhoud: false",
    ]
    if regel.get("weergave"):
        kop.append(f"weergave: {regel['weergave']}")
    if datum:
        # Geen lastmod: Hugo ziet een datum van vandaag soms als toekomst.
        kop.append(f"git_date: {_yaml_tekst(datum)}")
    param = "title"
    opmaak = f" {regel['kop_opmaak']}" if regel.get("kop_opmaak") else ""
    toevoeging = regel.get("kop_toevoeging", "")
    if nummer and not op_blad:
        kop.append(f"titel: {_yaml_tekst(titel)}")
        param = "titel"
    return "\n".join(
        [
            *kop,
            "---",
            "",
            f"{{{{< kop{opmaak} >}}}}{{{{< param {param} >}}}}{toevoeging}{{{{< /kop >}}}}",
            "",
            f'{{{{< blad "{regel["blad"]}" >}}}}',
            "",
        ]
    )


def _gemaakt(index_md: Path) -> bool:
    return index_md.is_file() and MERK in index_md.read_text(encoding="utf-8")


def maak(koormappen: Path = KOORMAPPEN) -> tuple[int, int]:
    """Schrijf de pagina's; ruim vervallen op. Geeft (aantal, opgeruimd)."""
    gewenst: dict[Path, str] = {}
    for index in sorted(koormappen.rglob("_index.md")):
        for regel in regels(index):
            doel = index.parent / str(regel["map"]) / "index.md"
            if doel.is_file() and not _gemaakt(doel):
                raise _fout(index, f"{doel.parent.name}/index.md bestaat al als gewone pagina.",
                            "verwijder die map uit git, of haal de regel uit de lijst.")
            gewenst[doel] = pagina(regel, _datum([index, bladen.bestand(str(regel["blad"]))]))
    opgeruimd = 0
    for oud in sorted(koormappen.rglob("index.md")):
        if oud not in gewenst and _gemaakt(oud):
            shutil.rmtree(oud.parent)
            opgeruimd += 1
    for doel, tekst in gewenst.items():
        doel.parent.mkdir(exist_ok=True)
        (doel.parent / ".gitignore").write_text("*\n", encoding="utf-8", newline="\n")
        # Alleen schrijven bij verschil, anders herbouwt hugo server onnodig.
        if not doel.is_file() or doel.read_text(encoding="utf-8") != tekst:
            doel.write_text(tekst, encoding="utf-8", newline="\n")
    return len(gewenst), opgeruimd


def main(argv: list[str] | None = None) -> int:
    make_parser(prog="onderdelen", description=__doc__.splitlines()[0]).parse_args(argv)
    try:
        aantal, opgeruimd = maak()
    except (ValueError, yaml.YAMLError) as exc:
        print(f"FOUT: {exc}")
        return 1
    print(f"Onderdelen: {aantal} pagina's uit lijsten, {opgeruimd} opgeruimd")
    return 0


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="onderdelen"))
