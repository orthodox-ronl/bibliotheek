"""Tests voor de koormap-pagina's uit ``onderdelen`` (scripts/onderdelen.py)."""

from __future__ import annotations

import pytest

import bladen
import onderdelen

LIJST = """---
title: "Map"
onderdelen:
  - map: 07d-dialoog
    volgorde: 74
    nummer: "7d"
    titel: "Dialoog"
    blad: koor/a
---
"""


@pytest.fixture
def koormap(tmp_path, monkeypatch):
    monkeypatch.setattr(bladen, "BLADEN", tmp_path / "bladen")
    (tmp_path / "bladen" / "koor").mkdir(parents=True)
    (tmp_path / "bladen" / "koor" / "a.md").write_text("Tekst\n", encoding="utf-8")
    koor = tmp_path / "koormappen" / "liturgie"
    koor.mkdir(parents=True)
    (koor / "_index.md").write_text(LIJST, encoding="utf-8")
    return koor


def test_maakt_pagina_met_nummer_op_het_blad(koormap):
    assert onderdelen.maak(koormap.parent) == (1, 0)
    tekst = (koormap / "07d-dialoog" / "index.md").read_text(encoding="utf-8")
    assert 'title: "(7d) Dialoog"' in tekst
    assert "weight: 74" in tekst
    assert "{{< kop >}}{{< param title >}}{{< /kop >}}" in tekst
    assert '{{< blad "koor/a" >}}' in tekst
    assert (koormap / "07d-dialoog" / ".gitignore").read_text() == "*\n"


def test_nummer_van_het_blad_houden(koormap):
    index = koormap / "_index.md"
    index.write_text(
        LIJST.replace("koor/a", "koor/a\n    nummer_op_blad: false"), encoding="utf-8"
    )
    onderdelen.maak(koormap.parent)
    tekst = (koormap / "07d-dialoog" / "index.md").read_text(encoding="utf-8")
    assert 'title: "(7d) Dialoog"' in tekst
    assert 'titel: "Dialoog"' in tekst
    assert "{{< param titel >}}" in tekst


def test_vervallen_regel_ruimt_op(koormap):
    onderdelen.maak(koormap.parent)
    (koormap / "_index.md").write_text('---\ntitle: "Map"\n---\n', encoding="utf-8")
    assert onderdelen.maak(koormap.parent) == (0, 1)
    assert not (koormap / "07d-dialoog").exists()


def test_overschrijft_geen_gewone_pagina(koormap):
    (koormap / "07d-dialoog").mkdir()
    eigen = koormap / "07d-dialoog" / "index.md"
    eigen.write_text("van de beheerder\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Oplossing"):
        onderdelen.maak(koormap.parent)
    assert eigen.read_text(encoding="utf-8") == "van de beheerder\n"


def test_onbekend_blad_geeft_oplossing(koormap):
    (koormap / "_index.md").write_text(LIJST.replace("koor/a", "koor/weg"), encoding="utf-8")
    with pytest.raises(ValueError, match="bestaat niet"):
        onderdelen.maak(koormap.parent)


def test_kop_opmaak_en_toevoeging(koormap):
    (koormap / "_index.md").write_text(
        LIJST.replace(
            "koor/a",
            'koor/a\n    kop_opmaak: groot\n    kop_toevoeging: " / Ектения"',
        ),
        encoding="utf-8",
    )
    onderdelen.maak(koormap.parent)
    tekst = (koormap / "07d-dialoog" / "index.md").read_text(encoding="utf-8")
    assert "{{< kop groot >}}{{< param title >}} / Ектения{{< /kop >}}" in tekst
