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
    [
        ("lied.mvsa", "lied.mvsa"),
        ("lied.vsa.mvsa", "lied.vsa.mvsa"),
        ("lied.mscz.mvsa", "lied.mscz.mvsa"),
        ("lied.vsa", "lied.vsa"),
        ("lied.syl.vsa", None),
    ],
)
def test_welke_bron_tekent_de_eigen_renderer(tmp_path, naam, eigen):
    gevonden = pdf_eigen.noten_bron(_bron(tmp_path, naam))
    assert (gevonden.name if gevonden else None) == eigen


def test_vsa_met_vsa_mvsa_tekent_uit_de_mvsa(tmp_path):
    bron = _vsa(tmp_path)
    (tmp_path / "lied.vsa.mvsa").write_text(MVSA, encoding="utf-8")
    assert pdf_eigen.noten_bron(bron) == tmp_path / "lied.vsa.mvsa"


def test_mscz_tekent_uit_de_import(tmp_path):
    mscz = tmp_path / "lied.mscz"
    mscz.write_bytes(b"x")
    assert pdf_eigen.noten_bron(mscz) is None
    _bron(tmp_path, "lied.mscz.mvsa")
    assert pdf_eigen.noten_bron(mscz) == tmp_path / "lied.mscz.mvsa"


def test_vsa_op_verzoek_tekent_uit_de_mvsa(tmp_path):
    mvsa = _bron(tmp_path)
    op_verzoek = tmp_path / "lied.mvsa.vsa"
    op_verzoek.write_text(VSA, encoding="utf-8")
    assert pdf_eigen.noten_bron(op_verzoek) == mvsa


def test_map_met_print_blad_niet_zelf_tekenen(tmp_path):
    bron = _bron(tmp_path)
    (tmp_path / "lied.print.mscz.svg").write_text("<svg/>", encoding="utf-8")
    assert pdf_eigen.noten_bron(bron) is None


def test_namen_van_de_standen(tmp_path):
    md = tmp_path / "index.md"
    namen = [
        weergave.variant_pad(md, stand).name
        for stand in (pdf_eigen.STANDAARD, *pdf_eigen.STANDEN)
    ]
    assert namen == [
        "index.md.pdf",
        "index.md.weergave-vsa.pdf",
        "index.md.weergave-noten.pdf",
        "index.md.weergave-vsanoten.pdf",
    ]


@pytest.mark.parametrize(
    ("waarde", "stand"),
    [
        ("vsa", "vsa"),
        ("partituur", "noten"),
        ("Noten-VSA", "vsanoten"),
        ("musescore", "noten"),
    ],
)
def test_waarden_van_weergave(waarde, stand):
    assert weergave.stand(weergave.controleer(waarde, "proef")) == stand


def _namen(md, *items):
    return [
        dest.name
        for dest, _blad, _stand in pdf.blad_varianten(md, [pdf.PageFlow(items=list(items))])
    ]


def test_mvsa_blad_krijgt_een_pdf_per_andere_stand(tmp_path):
    bron = _bron(tmp_path)
    md = tmp_path / "index.md"
    for waarde, extra in (
        (None, "index.md.weergave-vsanoten.pdf"),
        ("musescore", "index.md.weergave-vsanoten.pdf"),
        ("noten-vsa", "index.md.weergave-noten.pdf"),
    ):
        item = pdf.MusicItem("x/y", compact=False, source=bron, weergave=waarde)
        assert _namen(md, item) == ["index.md.pdf", extra], waarde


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


def test_vsa_opent_in_vsa_en_heeft_drie_standen(tmp_path):
    item = pdf.MusicItem("x/y", compact=False, source=_vsa(tmp_path))
    assert pdf.standen(item) == ("vsa", ("vsa", "noten", "vsanoten"))
    item = pdf.MusicItem("x/y", compact=False, source=_vsa(tmp_path), weergave="partituur")
    assert pdf.standen(item)[0] == "noten"


def test_vsa_met_print_blad_niet_zelf_tekenen(tmp_path):
    bron = _vsa(tmp_path)
    (tmp_path / "lied.print.mscz.svg").write_text("<svg/>", encoding="utf-8")
    assert pdf_eigen.noten_bron(bron) is None
    assert pdf.standen(pdf.MusicItem("x/y", compact=False, source=bron)) == ("vsa", ("vsa",))


def test_vsa_blad_krijgt_noten_pdfs(tmp_path):
    md = tmp_path / "index.md"
    item = pdf.MusicItem("x/y", compact=False, source=_vsa(tmp_path))
    assert _namen(md, item) == [
        "index.md.pdf",
        "index.md.weergave-noten.pdf",
        "index.md.weergave-vsanoten.pdf",
    ]


def test_gemengd_blad_krijgt_ook_een_vsa_pdf(tmp_path):
    md = tmp_path / "index.md"
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    vsa = pdf.MusicItem("x/a", compact=False, source=_vsa(tmp_path / "a"), weergave="partituur")
    mvsa = pdf.MusicItem("x/b", compact=False, source=_bron(tmp_path / "b"))
    assert _namen(md, vsa, mvsa) == [
        "index.md.pdf",
        "index.md.weergave-vsa.pdf",
        "index.md.weergave-vsanoten.pdf",
    ]
    assert pdf.tekenstand(mvsa, "vsa") == "noten"
    assert pdf.tekenstand(vsa, "vsa") == "vsa"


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
