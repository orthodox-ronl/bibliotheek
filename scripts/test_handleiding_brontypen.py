"""Handleiding per brontype: structuur, niveau-blokken, links en naslag.

Zie PLAN-handleiding-brontypen.md (map orthodox-ronl). Alleen lezen, schrijft niets.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
HANDLEIDING = REPO / "content-source" / "handleiding"

#: Brontype-secties (map onder handleiding/).
SECTIES = ("vsa", "mvsa", "mscz", "mxl", "handmatig", "tekstblad")

#: Secties die al het volledige skelet hebben; de rest heeft voorlopig alleen _index.md.
VOLLEDIG = ("vsa", "mscz", "mvsa", "mxl", "handmatig", "tekstblad")

#: Vaste pagina's van het skelet. Voor vsa heet de eerste pagina nog maken-en-wijzigen
#: (adres bleef gelijk). Voorgenomen: in de laatste PR van PLAN-handleiding-brontypen.md
#: hernoemen naar maken-en-wijzigen (met alias en alle verwijzingen); dan vervalt deze uitzondering.
SKELET = (
    "maken-en-wijzigen",
    "binnenhalen",
    "omzetten",
    "opnemen-en-publiceren",
    "als-het-misgaat",
    "naslag",
)
#: Oudere, uitgebreide stappenpagina's van mscz (mogen nog een programma als voorbeeld noemen).
OUDE_MSCZ_STAPPEN = frozenset(
    {
        "ruw-materiaal-binnenhalen",
        "opkuisen",
        "standaard-mscz",
        "reviewen",
        "pdf-en-coria",
        "afgeleiden",
        "print-mscz",
    }
)

#: Pagina's waarvan alle relatieve links gecontroleerd worden.
LINKGECONTROLEERD = ["welk-brontype.md", "omzetten.md"] + [
    f"{s}/_index.md" for s in SECTIES
]

NIVEAU_OPEN = re.compile(r"\{\{<\s*niveau\s+(\S+?)\s*>\}\}")
NIVEAU_DICHT = re.compile(r"\{\{<\s*/niveau\s*>\}\}")
LINK = re.compile(r"\]\(([^)\s]+)\)")


def _pagina(sectie: str, naam: str) -> Path:
    return HANDLEIDING / sectie / f"{naam}.md"


def _paginas_met_links() -> list[Path]:
    paden = [HANDLEIDING / p for p in LINKGECONTROLEERD]
    for sectie in VOLLEDIG:
        paden += sorted((HANDLEIDING / sectie).glob("*.md"))
    return paden


def test_elke_sectie_heeft_een_index() -> None:
    for sectie in SECTIES:
        assert (HANDLEIDING / sectie / "_index.md").is_file(), sectie


@pytest.mark.parametrize("sectie", VOLLEDIG)
def test_volledige_secties_hebben_het_vaste_skelet(sectie: str) -> None:
    ontbreekt = [n for n in SKELET if not _pagina(sectie, n).is_file()]
    assert not ontbreekt, f"{sectie}: ontbrekende pagina's {ontbreekt}"


def test_niveau_blokken_zijn_gesloten_en_gebruiken_stap_of_opties() -> None:
    for pad in HANDLEIDING.rglob("*.md"):
        tekst = pad.read_text(encoding="utf-8-sig")
        open_ = NIVEAU_OPEN.findall(tekst)
        if not open_:
            continue
        naam = pad.relative_to(HANDLEIDING)
        assert len(open_) == len(NIVEAU_DICHT.findall(tekst)), (
            f"{naam}: niveau niet gesloten"
        )
        assert set(open_) <= {"stap", "opties"}, f"{naam}: onbekend niveau {set(open_)}"
        assert {"stap", "opties"} <= set(open_), f"{naam}: beide niveaus nodig"


def _bestaat(pagina: Path, doel: str) -> bool:
    doel = doel.split("#", 1)[0].split("?", 1)[0]
    if not doel or re.match(r"^[a-z][a-z0-9+.-]*:", doel):
        return True  # leeg (alleen anker) of extern
    if doel.startswith("/handleiding/"):
        basis = HANDLEIDING / doel[len("/handleiding/") :].strip("/")
    elif doel.startswith("/"):
        return True  # buiten de handleiding
    else:
        basis = (
            (pagina.parent / doel).resolve()
            if doel.endswith("/")
            else pagina.parent / doel
        )
        basis = Path(str(basis).rstrip("/\\"))
        if pagina.name != "_index.md":
            # een gewone pagina staat op <naam>/, relatieve links beginnen daar
            basis = (pagina.parent / pagina.stem / doel).resolve()
            basis = Path(str(basis).rstrip("/\\"))
    if (
        HANDLEIDING.resolve() not in Path(basis).resolve().parents
        and Path(basis).resolve() != HANDLEIDING.resolve()
    ):
        return True  # wijst buiten de handleiding: niet hier gecontroleerd
    kandidaten = [
        basis,
        basis.with_suffix(".md"),
        basis / "_index.md",
        basis / "index.md",
    ]
    return any(k.exists() for k in kandidaten)


def test_relatieve_links_in_nieuwe_pagina_s_wijzen_naar_bestaande_pagina_s() -> None:
    kapot = []
    for pad in _paginas_met_links():
        tekst = pad.read_text(encoding="utf-8-sig")
        tekst = re.sub(r"```.*?```", "", tekst, flags=re.S)
        for doel in LINK.findall(tekst):
            if not _bestaat(pad, doel):
                kapot.append(f"{pad.relative_to(HANDLEIDING)}: {doel}")
    assert not kapot, "kapotte links:\n" + "\n".join(kapot)


def test_naslag_noemt_elke_frontmattersleutel_van_het_schema() -> None:
    schema = (REPO / "docs" / "specs" / "vsa-frontmatter.md").read_text(
        encoding="utf-8"
    )
    sleutels = re.findall(r"^### `([a-z_-]+)`", schema, flags=re.M)
    assert sleutels, "geen sleutels gevonden in vsa-frontmatter.md"
    naslag = _pagina("vsa", "naslag").read_text(encoding="utf-8-sig")
    # `afspelen` is toekomstig en `soorten`/`gelegenheden` staan elk in de tabel;
    # alleen sleutels zonder naam in de tabel zijn een gat.
    ontbreekt = [s for s in sleutels if f"`{s}" not in naslag and s != "afspelen"]
    assert not ontbreekt, f"naslag mist sleutels: {ontbreekt}"


# ---- Begrippen en brononafhankelijke teksten -------------------------------

BEGRIP = re.compile(r"\{\{<\s*begrip\s+\"([^\"]+)\"")


def _nieuwe_paginas() -> list[Path]:
    paden = [HANDLEIDING / "welk-brontype.md", HANDLEIDING / "omzetten.md"]
    for sectie in VOLLEDIG:
        for pad in sorted((HANDLEIDING / sectie).glob("*.md")):
            if sectie == "mscz" and pad.stem in OUDE_MSCZ_STAPPEN:
                continue
            paden.append(pad)
    return paden


def test_begrippen_verwijzen_naar_bestaande_woorden() -> None:
    import yaml

    data = yaml.safe_load(
        (REPO / "data" / "begrippen.yaml").read_text(encoding="utf-8")
    )
    for sleutel, b in data.items():
        assert b.get("term") and b.get("uitleg"), sleutel
    for pad in _nieuwe_paginas():
        for sleutel in BEGRIP.findall(pad.read_text(encoding="utf-8")):
            assert sleutel in data, (
                f"{pad.name}: begrip {sleutel!r} ontbreekt in data/begrippen.yaml"
            )


def test_geen_enkel_programma_als_standaardherkomst() -> None:
    """De pagina's gaan niet uit van een bepaald programma als herkomst (zoals Capella)."""
    for pad in _nieuwe_paginas():
        tekst = pad.read_text(encoding="utf-8")
        assert "Capella" not in tekst, pad.name


def test_vsa_paginas_zeggen_waar_het_bestand_hoort() -> None:
    """Een pagina die ervan uitgaat dat de .vsa in de catalogus staat, zegt dat en linkt."""
    for sectie, naam in (
        [("vsa", "maken-en-wijzigen")]
        + [
            (s, n)
            for s in ("vsa", "mscz")
            for n in ("omzetten", "opnemen-en-publiceren", "binnenhalen")
        ]
        + [("mscz", "maken-en-wijzigen")]
    ):
        tekst = (HANDLEIDING / sectie / f"{naam}.md").read_text(encoding="utf-8")
        assert "Dit gaat ervan uit dat" in tekst, (sectie, naam)


def test_formaten_en_begrippen_hebben_alle_velden():
    import yaml

    formaten = yaml.safe_load(
        (REPO / "data" / "formaten.yaml").read_text(encoding="utf-8")
    )
    for ident, f in formaten.items():
        assert f.get("naam") and f.get("uitleg") and f.get("doc"), ident
    begrippen = yaml.safe_load(
        (REPO / "data" / "begrippen.yaml").read_text(encoding="utf-8")
    )
    for ident, b in begrippen.items():
        assert b.get("term") and b.get("uitleg"), ident


def test_formaat_en_begrip_verwijzingen_bestaan():
    import re

    formaten = __import__("yaml").safe_load(
        (REPO / "data" / "formaten.yaml").read_text(encoding="utf-8")
    )
    pad = REPO / "content-source" / "handleiding"
    for md in pad.rglob("*.md"):
        for m in re.finditer(
            r'\{\{<\s*formaat\s+"([^"]+)"', md.read_text(encoding="utf-8")
        ):
            assert m.group(1) in formaten, f"{md}: formaat {m.group(1)}"
