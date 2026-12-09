"""Proef pdf_proef: variantnamen, tabel en waarschuwingen."""

from __future__ import annotations

from pathlib import Path

import pdf_proef as pp


def _v(naam, paginas=1, letters=13.8, stukken=()):
    return pp.Variant(naam, Path(naam), paginas, letters, list(stukken))


def _s(stuk, systemen, breedte=1150.0, compact=False):
    return {"stuk": stuk, "systemen": systemen, "breedte": breedte, "compact": compact, "dest": "x", "schaal": 0.4}


def test_variantnamen():
    assert pp.variantnaam(Path("index.md.pdf")) == "gewoon"
    assert pp.variantnaam(Path("index.md.translit-beide.pdf")) == "translit-beide"
    assert pp.variantnaam(Path("index.md.weergave-musescore.translit-latn.pdf")) == "weergave-musescore translit-latn"


def test_varianten_zonder_oude_en_zonder_weergaven(tmp_path):
    md = tmp_path / "index.md"
    md.write_text("x")
    for n in (
        "index.md.pdf",
        "index.md.translit-latn.pdf",
        "index.md.translit-ksl.pdf",
        "index.md.weergave-musescore.pdf",
    ):
        (tmp_path / n).write_bytes(b"x")
    assert [p.name for p in pp.varianten(md)] == ["index.md.pdf", "index.md.translit-latn.pdf"]
    assert [p.name for p in pp.varianten(md, alle=True)][-1] == "index.md.weergave-musescore.pdf"


def test_waarschuwing_bij_wisselende_indeling():
    vs = [
        _v("gewoon", stukken=[_s("a", 3)]),
        _v("translit-beide", stukken=[_s("a", 2, 1270.0)]),
    ]
    w = pp.waarschuwingen(vs, bijelkaar=True)
    assert len(w) == 1 and "verschilt" in w[0] and "Oplossing" in w[0]


def test_waarschuwing_kleine_letters_en_te_veel_bladen():
    vs = [_v("gewoon", paginas=2, letters=9.2, stukken=[_s("a", 2)])]
    w = pp.waarschuwingen(vs, bijelkaar=True)
    assert any("9,2 pt" in x for x in w)
    assert any("pdf-bijelkaar" in x and "2 bladzijden" in x for x in w)


def test_geen_waarschuwing_als_alles_gelijk():
    vs = [_v("gewoon", stukken=[_s("a", 2)]), _v("translit-latn", stukken=[_s("a", 2)])]
    assert pp.waarschuwingen(vs, bijelkaar=False) == []


def test_tabel_toont_systemen_en_breedte():
    t = pp.tabel([_v("gewoon", stukken=[_s("a", 3)])])
    assert "3 sys @1150" in t and "13,8 pt" in t and "1 = a" in t
