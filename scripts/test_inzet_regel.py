"""Inzetregel op de blad-PDF (schermpartituur §2.5)."""

from pathlib import Path

import pytest

import inzet_regel as m


def test_alleen_bij_vsa(tmp_path: Path) -> None:
    assert m.inzet_bron(tmp_path / "a.mvsa") is None
    assert m.inzet_bron(tmp_path / "a.vsa.mvsa") is None
    assert m.inzet_bron(tmp_path / "a.mscz") is None


def test_zelfde_bronkeuze_als_op_het_scherm(tmp_path: Path) -> None:
    vsa = tmp_path / "a.vsa"
    assert m.inzet_bron(vsa) == vsa  # alleen melodie
    for naam in ("a.vsa.mvsa.from-ir.musicxml", "b.mvsa.translit.from-ir.musicxml",
                 "b.mvsa@x.from-ir.musicxml"):
        (tmp_path / naam).write_text("", encoding="utf-8")
    assert m.inzet_bron(vsa).name == "a.vsa.mvsa.from-ir.musicxml"
    (tmp_path / "z.mvsa.from-ir.musicxml").write_text("", encoding="utf-8")
    assert m.inzet_bron(vsa).name == "z.mvsa.from-ir.musicxml"


def test_ascii_tekens_en_toonsoort() -> None:
    assert [m._naam(n) for n in ("C", "Bes", "Es", "As", "Fis", "Eses", "Fisis")] == [
        "C", "Bb", "Eb", "Ab", "F#", "Ebb", "F##",
    ]
    assert m._toonsoort_tekst("Bes majeur") == "Bb Dur"
    assert m._toonsoort_tekst("Fis mineur") == "f# moll"


def test_regel(tmp_path: Path) -> None:
    pytest.importorskip("vsa.beginnoten")
    vsa = tmp_path / "a.vsa"
    vsa.write_text("---\ndo: F4\n---\n\\==ligt{Heer}\n", encoding="utf-8")
    # toonsoort alleen met VSA-tooling die die al kent
    kent = hasattr(m.beginnoten, "toonsoort_uit_vsa")
    toon = "F Dur:  " if kent else ""
    assert m.inzet_regel(vsa) == f"{toon}F  (do)"
    leaf = (
        Path(__file__).resolve().parents[1] / "content-source" / "catalogus"
        / "communievers" / "looft-de-heer-in-de-hemelen" / "groningen"
    )
    # octaaftekens alleen met VSA-tooling die het octaaf al kent
    min_ = "-" if "octaaf" in m.beginnoten.Beginnoot.__dataclass_fields__ else ""
    # S, A, T, B vooraan; een tweede bas (B2) van dit stuk komt erachteraan.
    regel = m.inzet_regel(leaf / "x.vsa")
    assert regel.startswith(f"{toon}A,F,C{min_},F{min_}")
    assert f"(mi,do,so{min_},do{min_}" in regel
