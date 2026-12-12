"""Proef pdf_opruimen: welke blad-PDF's zijn verouderd."""

from __future__ import annotations

from pathlib import Path

import pdf_opruimen as op

VERWACHT = {"index.md", "index.md.weergave-musescore"}


def test_verwachte_pdfs_blijven():
    for naam in (
        "index.md.pdf",
        "index.md.translit-latn.pdf",
        "index.md.translit-cyrl.pdf",
        "index.md.translit-beide.pdf",
        "index.md.weergave-musescore.pdf",
        "index.md.weergave-musescore.translit-beide.pdf",
    ):
        assert not op.is_verouderd(naam, VERWACHT), naam


def test_oude_transliteraties_en_weergaven_gaan_weg():
    for naam in (
        "index.md.translit-ksl.pdf",
        "index.md.translit-nls.pdf",
        "index.md.weergave-p.pdf",
        "index.md.weergave-p.translit-latn.pdf",
        "index.md.weergave-musescore.translit-ksl.pdf",
    ):
        assert op.is_verouderd(naam, VERWACHT), naam


def test_vreemde_namen_blijven_met_rust():
    assert not op.is_verouderd("index.md.txt", VERWACHT)


def test_pdf_zonder_blad(tmp_path: Path):
    (tmp_path / "weg").mkdir()
    (tmp_path / "weg" / "index.md.pdf").write_bytes(b"x")
    (tmp_path / "blijft").mkdir()
    (tmp_path / "blijft" / "index.md").write_text("x")
    (tmp_path / "blijft" / "index.md.pdf").write_bytes(b"x")
    (tmp_path / "input").mkdir()
    (tmp_path / "input" / "index.md.pdf").write_bytes(b"x")
    assert op.zonder_blad(tmp_path) == [tmp_path / "weg" / "index.md.pdf"]
