"""Pagina-PDF: lange regels breken af, ``###`` valt op, ``--proef`` opent plaatje."""

from pathlib import Path

import pymupdf

import index_md_pdf as pdf
import pdf_proef


def test_lange_regel_breekt_af_binnen_de_breedte():
    font_reg, _ = pdf._title_font_files()
    regel = "woord " * 60
    regels = pdf._breek_af(regel.strip(), font_reg, 11.0, 300.0)
    assert len(regels) > 1
    assert " ".join(regels) == regel.strip()
    meet = pymupdf.Font(fontfile=str(font_reg))
    assert all(meet.text_length(r, fontsize=11.0) <= 300.0 for r in regels)


def test_kop_klein_zit_tussen_tekst_en_middel():
    groottes = pdf._KOP_FONT_PT
    assert pdf._PROSE_PT < groottes["klein"] < groottes["middel"]


def test_openen_in_vs_code(monkeypatch):
    opdrachten = []

    class Klaar:
        returncode = 0

    monkeypatch.setenv("TERM_PROGRAM", "vscode")
    monkeypatch.setattr(pdf_proef.shutil, "which", lambda naam: "code.cmd")
    monkeypatch.setattr(
        pdf_proef.subprocess,
        "run",
        lambda args, **kw: opdrachten.append(args) or Klaar(),
    )
    pdf_proef.openen(Path("proef.png"))
    assert opdrachten == [["code.cmd", "-r", "proef.png"]]
