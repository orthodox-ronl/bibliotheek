"""Vaste maten op insteekbladen (map ``Diensten``), koormap-paginataal §6.5."""

from pathlib import Path

import index_md_pdf as m
import pymupdf


def test_alleen_diensten_is_insteekblad():
    assert m.is_insteekblad(Path("content-source/koormappen/hemelum/Diensten/x/index.md"))
    assert not m.is_insteekblad(Path("content-source/koormappen/hemelum/liturgie/index.md"))
    assert not m.is_insteekblad(Path("content-source/catalogus/diensten/index.md"))


def test_maten_en_schuine_tussenregel(tmp_path):
    blad = (
        "{{< kop >}}Bladkop{{< /kop >}}\n"
        "## Rubriek\n"
        "::: vsa\nHei-li-ge God *\n:::\n"
        "{{< tussenregel >}}Eer aan de Vader{{< /tussenregel >}}\n"
    )
    uit = tmp_path / "blad.pdf"
    flow = m.parse_page_flows(blad)[0]
    m._compose_flow_svg(flow, uit, work=tmp_path / "w", insteek=True)

    with pymupdf.open(uit) as doc:
        spans = {
            "".join(s["text"] for s in regel["spans"]).split()[0]: regel["spans"][0]
            for blok in doc[0].get_text("dict")["blocks"]
            for regel in blok.get("lines", [])
        }
    assert round(spans["Bladkop"]["size"], 1) == 21.0
    assert round(spans["Rubriek"]["size"], 1) == 18.0
    assert round(spans["Eer"]["size"], 1) == 17.0
    assert round(spans["Heilige"]["size"], 1) == 16.0
    naam = spans["Eer"]["font"]  # PDF kort de naam in ("Bold Ita")
    assert "Ita" in naam or "Obl" in naam


def test_kop_en_stuk_blijven_samen(tmp_path):
    regels = "Hei-li-ge God *\n" * 14
    blad = "".join(f"## Stuk {n}\n::: vsa\n{regels}:::\n" for n in (1, 2, 3))
    uit = tmp_path / "blad.pdf"
    flow = m.parse_page_flows(blad)[0]
    m._compose_flow_svg(flow, uit, work=tmp_path / "w", insteek=True)

    with pymupdf.open(uit) as doc:
        assert len(doc) > 1
        for pagina in doc:
            tekst = pagina.get_text()
            assert tekst.count("Stuk") * 14 == tekst.count("Heilige")


def test_bijelkaar_vult_het_blad(tmp_path):
    regels = "Hei-li-ge God *\n" * 12
    blad = "{{< pdf-bijelkaar >}}\n" + "".join(
        f"## Stuk {n}\n::: vsa\n{regels}:::\n" for n in (1, 2, 3)
    ) + "{{< /pdf-bijelkaar >}}\n"
    uit = tmp_path / "blad.pdf"
    flow = m.parse_page_flows(blad)[0]
    m._compose_flow_svg(flow, uit, work=tmp_path / "w", insteek=True)

    with pymupdf.open(uit) as doc:
        assert len(doc) == 1
        onder = max(b[3] for b in doc[0].get_text("blocks"))
        assert onder > doc[0].rect.height - m._MARGIN - 40
