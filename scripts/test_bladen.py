"""Tests voor ``{{< blad >}}`` (scripts/bladen.py)."""

from __future__ import annotations

import pytest

import bladen


@pytest.fixture
def map_bladen(tmp_path, monkeypatch):
    monkeypatch.setattr(bladen, "BLADEN", tmp_path)
    (tmp_path / "koor").mkdir()
    return tmp_path / "koor"


def test_uitklappen_zet_inhoud_op_de_plek(map_bladen):
    (map_bladen / "a.md").write_text(
        '---\ntitle: "A"\n---\n\nTekst\n\n{{< bieb id="x/y/z" />}}\n',
        encoding="utf-8",
    )
    tekst = 'voor\n{{< blad "koor/a" >}}\nna\n'
    assert bladen.uitklappen(tekst) == (
        'voor\nTekst\n\n{{< bieb id="x/y/z" />}}\nna\n'
    )
    assert bladen.bestanden(tekst) == [map_bladen / "a.md"]


def test_onbekend_blad_geeft_oplossing(map_bladen):
    with pytest.raises(ValueError, match="Oplossing"):
        bladen.uitklappen('{{< blad "koor/weg" >}}')


def test_blad_in_blad_mag_niet(map_bladen):
    (map_bladen / "a.md").write_text('{{< blad "koor/a" >}}\n', encoding="utf-8")
    with pytest.raises(ValueError, match="verwijst zelf"):
        bladen.uitklappen('{{< blad "koor/a" >}}')


def test_alle_verwijzingen_in_de_site_bestaan():
    content = bladen.ROOT / "content-source" / "koormappen"
    for md in content.rglob("*.md"):
        bladen.uitklappen(md.read_text(encoding="utf-8-sig"))
