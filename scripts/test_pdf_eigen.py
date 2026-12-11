"""Blad-PDF met de eigen muziekrenderer (schermpartituur.md §2.2)."""

from __future__ import annotations

from pathlib import Path

import pytest

import index_md_pdf as pdf
import pdf_eigen
import weergave
from pdf_systemen import system_cut_points_pdf

MVSA = """---
titel: Proef
taal: nl
---

@do F4
@mode major
@sectie a
L: Heer_ ont_ferm_ ||
S: do    re  mi   ||
A: do    re  mi   ||
T: do    re  mi   ||
B: do    re  mi   ||
"""


def _bron(tmp_path: Path, naam: str = "lied.mvsa") -> Path:
    bron = tmp_path / naam
    bron.write_text(MVSA, encoding="utf-8")
    return bron


@pytest.mark.parametrize(
    ("naam", "eigen"),
    [("lied.mvsa", True), ("lied.vsa.mvsa", True), ("lied.mscz.mvsa", False), ("lied.vsa", False)],
)
def test_welke_bron_tekent_de_eigen_renderer(tmp_path, naam, eigen):
    assert pdf_eigen.is_eigen(_bron(tmp_path, naam)) is eigen


def test_map_met_print_blad_niet_zelf_tekenen(tmp_path):
    bron = _bron(tmp_path)
    (tmp_path / "lied.print.mscz.svg").write_text("<svg/>", encoding="utf-8")
    assert not pdf_eigen.is_eigen(bron)


def test_namen_van_de_standen(tmp_path):
    md = tmp_path / "index.md"
    namen = [
        weergave.variant_pad(md, keuzes, stand).name
        for keuzes in (None, ["partituur"])
        for stand in (pdf_eigen.STANDAARD, *pdf_eigen.STANDEN)
    ]
    assert namen == [
        "index.md.pdf",
        "index.md.weergave-noten.pdf",
        "index.md.weergave-vsanoten.pdf",
        "index.md.weergave-musescore.pdf",
        "index.md.weergave-p.pdf",
        "index.md.weergave-p-noten.pdf",
        "index.md.weergave-p-vsanoten.pdf",
        "index.md.weergave-p-musescore.pdf",
    ]


@pytest.mark.parametrize(
    ("waarde", "soort", "stand"),
    [
        ("vsa", "vsa", "noten"),
        ("partituur", "partituur", "noten"),
        ("Noten-VSA", "partituur", "vsanoten"),
        ("musescore", "partituur", "musescore"),
    ],
)
def test_waarden_van_weergave(waarde, soort, stand):
    gelezen = weergave.controleer(waarde, "proef")
    assert weergave.soort(gelezen) == soort
    assert weergave.stand(gelezen) == stand


def test_blad_dat_anders_opent_krijgt_ook_een_noten_pdf(tmp_path):
    bron = _bron(tmp_path)
    md = tmp_path / "index.md"
    for waarde, extra in ((None, False), ("musescore", True), ("noten-vsa", True)):
        item = pdf.MusicItem("x/y", compact=False, source=bron, weergave=waarde)
        namen = [
            dest.name
            for dest, _blad, _stand in pdf.blad_varianten(
                md, [pdf.PageFlow(items=[item])], []
            )
        ]
        assert ("index.md.weergave-noten.pdf" in namen) is extra, (waarde, namen)
        assert namen[0] == "index.md.pdf"


@pytest.mark.parametrize("stand", [pdf_eigen.NOTEN, pdf_eigen.VSANOTEN])
def test_stuk_wordt_getekend_en_alleen_tussen_systemen_gesneden(tmp_path, stand):
    svg = pdf_eigen.plaatje(
        _bron(tmp_path), None, stand, None, pdf_eigen.BREEDTE, pytest.fail
    )
    assert svg and "Source Sans 3" in svg.read_text(encoding="utf-8")
    sneden = system_cut_points_pdf(svg, 1000.0)
    assert sneden[-1] == 1000.0


def test_blad_pdf_bevat_de_tekst_van_de_eigen_renderer(tmp_path):
    pymupdf = pytest.importorskip("pymupdf")
    bron = _bron(tmp_path)
    flow = pdf.PageFlow(items=[pdf.MusicItem("x/y", compact=True, source=bron)])
    uit = tmp_path / "blad.pdf"
    pdf._compose_flow_svg(flow, uit, work=tmp_path / "w")
    with pymupdf.open(uit) as doc:
        assert len(doc) == 1
        assert "Heer" in doc[0].get_text()


VSA = """---
titel: Proef
taal: nl
do: F4
mode: major
---

[/:] {Heer_} {/ont}{/ferm_} [:]
"""


def _vsa(tmp_path: Path) -> Path:
    bron = tmp_path / "lied.vsa"
    bron.write_text(VSA, encoding="utf-8")
    return bron


def test_vsa_zonder_mvsa_tekent_alleen_in_noten_standen(tmp_path):
    bron = _vsa(tmp_path)
    assert pdf_eigen.tekent_vsa(bron)
    assert not pdf_eigen.is_eigen(bron)
    (tmp_path / "lied.vsa.mvsa").write_text(MVSA, encoding="utf-8")
    assert not pdf_eigen.tekent_vsa(bron)


def test_vsa_met_print_blad_niet_zelf_tekenen(tmp_path):
    bron = _vsa(tmp_path)
    (tmp_path / "lied.print.mscz.svg").write_text("<svg/>", encoding="utf-8")
    assert not pdf_eigen.tekent_vsa(bron)


def test_vsa_blad_krijgt_noten_pdfs(tmp_path):
    bron = _vsa(tmp_path)
    md = tmp_path / "index.md"
    item = pdf.MusicItem("x/y", compact=False, source=bron)
    namen = [
        dest.name
        for dest, _blad, _stand in pdf.blad_varianten(md, [pdf.PageFlow(items=[item])], [])
    ]
    assert namen == [
        "index.md.pdf",
        "index.md.weergave-vsanoten.pdf",
        "index.md.weergave-musescore.pdf",
        "index.md.weergave-noten.pdf",
    ]


@pytest.mark.parametrize("stand", [pdf_eigen.NOTEN, pdf_eigen.VSANOTEN])
def test_vsa_wordt_getekend(tmp_path, stand):
    svg = pdf_eigen.plaatje(_vsa(tmp_path), None, stand, None, pdf_eigen.BREEDTE, pytest.fail)
    tekst = svg.read_text(encoding="utf-8")
    assert 'class="system"' in tekst and "Heer" in tekst


def test_blad_pdf_vsa_in_stand_noten_is_partituur(tmp_path):
    pymupdf = pytest.importorskip("pymupdf")
    bron = _vsa(tmp_path)
    flow = pdf.PageFlow(items=[pdf.MusicItem("x/y", compact=True, source=bron)])
    uit = tmp_path / "blad.pdf"
    pdf._compose_flow_svg(flow, uit, work=tmp_path / "w", stand=pdf_eigen.NOTEN)
    with pymupdf.open(uit) as doc:
        assert "Heer" in doc[0].get_text()
        # Een partituur heeft lijnen (notenbalk); de VSA-notatie niet.
        assert len(doc[0].get_drawings()) > 5
