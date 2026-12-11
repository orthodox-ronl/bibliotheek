"""Unit tests voor index_md_pdf parsing (geen MuseScore)."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

import index_md_pdf as pp


def test_parse_vredeslitanie_bijelkaar() -> None:
    text = """---
title: "Vredeslitanie"
---

{{< pdf-bijelkaar >}}

{{< kop >}}(1a) Vredeslitanie{{< /kop >}}

{{< bieb id="ektinia/vrede/hemelum" >}}

{{< muziek >}}

{{< /bieb >}}

{{< bieb id="ektinia/vrede/hemelum-ksl" >}}

{{< muziek >}}

{{< /bieb >}}

{{< /pdf-bijelkaar >}}
"""
    flows = pp.parse_page_flows(text)
    assert len(flows) == 1
    assert flows[0].any_compact
    assert [i.text for i in flows[0].items if isinstance(i, pp.TitleItem)] == [
        "(1a) Vredeslitanie"
    ]
    assert flows[0].music_ids == [
        "ektinia/vrede/hemelum",
        "ektinia/vrede/hemelum-ksl",
    ]
    assert all(
        isinstance(i, pp.MusicItem) and i.compact
        for i in flows[0].items
        if isinstance(i, pp.MusicItem)
    )


def test_pdf_pagina_splits_flows() -> None:
    text = """
{{< bieb id="a/b/c" >}}
{{< muziek >}}
{{< /bieb >}}
{{< pdf-pagina >}}
{{< bieb id="d/e/f" muziek />}}
"""
    flows = pp.parse_page_flows(text)
    assert len(flows) == 2
    assert flows[0].music_ids == ["a/b/c"]
    assert flows[1].music_ids == ["d/e/f"]
    assert not flows[0].any_compact


def test_alleluia_twee_bijelkaar_flows() -> None:
    """Elk pdf-bijelkaar = eigen bladgroep; kop buiten blok alleen op eerste blad."""
    text = """---
title: "9b Alleluia"
---

{{< kop >}}(9b) Alleluia{{< /kop >}}

{{< pdf-bijelkaar >}}

{{< kop links middel >}}Toon 1{{< /kop >}}

{{< bieb id="alleluia/toon-1-kiev/groningen" />}}

{{< kop links middel >}}Toon 2{{< /kop >}}

{{< bieb id="alleluia/toon-2-kiev/groningen" />}}

{{< /pdf-bijelkaar >}}

{{< pdf-bijelkaar >}}

{{< kop links middel >}}Toon 5{{< /kop >}}

{{< bieb id="alleluia/toon-5-kiev/groningen" />}}

{{< /pdf-bijelkaar >}}
"""
    flows = pp.parse_page_flows(text)
    assert len(flows) == 2
    assert all(f.any_compact for f in flows)

    assert flows[0].music_ids == [
        "alleluia/toon-1-kiev/groningen",
        "alleluia/toon-2-kiev/groningen",
    ]
    assert flows[1].music_ids == ["alleluia/toon-5-kiev/groningen"]

    t0 = [i for i in flows[0].items if isinstance(i, pp.TitleItem)]
    assert [(i.text, i.prominent) for i in t0] == [
        ("(9b) Alleluia", True),
        ("Toon 1", False),
        ("Toon 2", False),
    ]
    t1 = [i for i in flows[1].items if isinstance(i, pp.TitleItem)]
    assert [(i.text, i.prominent) for i in t1] == [
        ("Toon 5", False),
    ]


def test_legacy_h1_and_hash_titles_still_parsed() -> None:
    """Legacy HTML-h1 en Markdown-``#`` blijven leesbaar (veel slots gebruiken ``#``)."""
    text = """
{{< pdf-bijelkaar >}}
<h1 style="text-align: center">(1a) Oud</h1>
{{< bieb id="a/b/c" />}}
{{< /pdf-bijelkaar >}}
"""
    flows = pp.parse_page_flows(text)
    titles = [(i.text, i.prominent) for i in flows[0].items if isinstance(i, pp.TitleItem)]
    assert titles == [("(1a) Oud", True)]

    text_md = """
# Bladtitel uit hekje
{{< bieb id="x/y/z" />}}
"""
    flows_md = pp.parse_page_flows(text_md)
    assert [(i.text, i.prominent) for i in flows_md[0].items if isinstance(i, pp.TitleItem)] == [
        ("Bladtitel uit hekje", True)
    ]


def test_witruimte_between_music() -> None:
    text = """
{{< pdf-bijelkaar >}}
{{< bieb id="a/b/c" />}}
{{< witruimte groot >}}
{{< bieb id="d/e/f" />}}
{{< /pdf-bijelkaar >}}
"""
    flows = pp.parse_page_flows(text)
    assert len(flows) == 1
    kinds = [type(i).__name__ for i in flows[0].items]
    assert kinds == ["MusicItem", "SpaceItem", "MusicItem"]
    space = flows[0].items[1]
    assert isinstance(space, pp.SpaceItem)
    assert space.points == pp._WITRUIMTE_PT["groot"]


def test_kop_param_reads_frontmatter_title() -> None:
    """``param`` in ``kop`` komt uit de frontmatter (koormap-paginataal §6)."""
    text = """---
title: "Kondak H. Nikolas van Myra (toon 3)"
linkTitle: "Nikolas"
weight: 40
params:
  noot: "toon 3"
---

{{< kop >}}{{< param title >}}{{< /kop >}}

{{< bieb id="kondak/nikolaas-van-myra-toon-3/hemelum" />}}

{{< kop links middel >}}(1a) {{< param "linkTitle" >}}{{< /kop >}}

{{< kop midden klein >}}{{% param noot %}}{{< /kop >}}
"""
    flows = pp.parse_page_flows(text)
    titles = [i for i in flows[0].items if isinstance(i, pp.TitleItem)]
    assert [(t.text, t.size, t.align) for t in titles] == [
        ("Kondak H. Nikolas van Myra (toon 3)", "groot", "midden"),
        ("(1a) Nikolas", "middel", "links"),
        ("toon 3", "klein", "midden"),
    ]


def test_kop_param_unknown_field_errors() -> None:
    text = """---
title: "Vredeslitanie"
---

{{< kop >}}{{< param ontbreekt >}}{{< /kop >}}
"""
    try:
        pp.parse_page_flows(text)
    except ValueError as exc:
        assert "ontbreekt" in str(exc)
    else:
        raise AssertionError("verwacht ValueError voor onbekend param-veld")


def test_koormap_two_kops_keep_document_order() -> None:
    """Koormap-paginataal §6/§10: elke ``kop`` blijft vóór zijn ``bieb``.

    Regressie: groot-koppen buiten ``pdf-bijelkaar`` werden gebundeld vóór
    alle muziek → NL-titel + KSL-titel, daarna beide partituren.
    """
    text = """---
title: "Eerste Kleine Litanie"
---

{{< kop >}}1e Kleine Ektinia{{< /kop >}}

{{< bieb id="ektinia/eerste-kleine/hemelum" />}}

{{< witruimte groot >}}

{{< kop >}}Малая ектения{{< /kop >}}

{{< bieb id="ektinia/eerste-kleine/hemelum-ksl" />}}
"""
    flows = pp.parse_page_flows(text)
    assert len(flows) == 1
    kinds = [
        (
            type(i).__name__,
            getattr(i, "text", None) or getattr(i, "uv_id", None) or getattr(i, "points", None),
        )
        for i in flows[0].items
    ]
    assert kinds == [
        ("TitleItem", "1e Kleine Ektinia"),
        ("MusicItem", "ektinia/eerste-kleine/hemelum"),
        ("SpaceItem", pp._WITRUIMTE_PT["groot"]),
        ("TitleItem", "Малая ектения"),
        ("MusicItem", "ektinia/eerste-kleine/hemelum-ksl"),
    ]


def test_find_notation_source_prefers_mvsa(tmp_path, monkeypatch) -> None:
    leaf = tmp_path / "catalogus" / "a" / "b" / "c"
    leaf.mkdir(parents=True)
    (leaf / "x.vsa").write_text("L: a\n", encoding="utf-8")
    mvsa = leaf / "x.mvsa"
    mvsa.write_text("@do C4\nL: a |\nS: c |\n", encoding="utf-8")
    monkeypatch.setattr(pp, "CATALOGUS", tmp_path / "catalogus")
    assert pp.find_notation_source("a/b/c") == mvsa


def test_svg_page_index_order() -> None:
    paths = [
        Path("lied-10.svg"),
        Path("lied-2.svg"),
        Path("lied-1.svg"),
    ]
    assert sorted(paths, key=pp._svg_page_index)[0].name == "lied-1.svg"
    assert sorted(paths, key=pp._svg_page_index)[-1].name == "lied-10.svg"


def test_cyrillic_kop_in_composed_pdf(tmp_path: Path) -> None:
    """Koppen gebruiken Unicode-font; Cyrillisch mag geen '?' worden."""
    import pymupdf

    dest = tmp_path / "titel.pdf"
    flow = pp.PageFlow(
        items=[pp.TitleItem("Малая ектения", size="groot", align="midden")]
    )
    pp._compose_flow_svg(flow, dest, work=tmp_path / "work")
    doc = pymupdf.open(dest)
    try:
        extracted = doc[0].get_text()
    finally:
        doc.close()
    assert "Малая" in extracted
    assert "ектения" in extracted
    assert "?????" not in extracted


def test_parse_prose_and_bieb_copyright(tmp_path, monkeypatch) -> None:
    """Proza tussen shortcodes + ``bieb copyright`` horen in de flow."""
    cat = tmp_path / "catalogus"
    leaf = cat / "vriendelijk-licht" / "default" / "x"
    leaf.mkdir(parents=True)
    (leaf / "lied.mvsa").write_text(
        '@do C4\n@copyright "CC BY-SA 4.0 — zie colofon"\nL: a |\nS: c |\n',
        encoding="utf-8",
    )
    monkeypatch.setattr(pp, "CATALOGUS", cat)
    text = """---
title: "Demo"
---

{{< kop >}}Vriendelijk Licht{{< /kop >}}

bron: Groningen

{{< bieb id="vriendelijk-licht/default/x" />}}

{{< bieb id="vriendelijk-licht/default/x" copyright />}}
"""
    flows = pp.parse_page_flows(text)
    assert len(flows) == 1
    kinds = [type(i).__name__ for i in flows[0].items]
    assert kinds == ["TitleItem", "TextItem", "MusicItem", "TextItem"]
    assert flows[0].items[0].text == "Vriendelijk Licht"
    assert flows[0].items[0].align == "midden"
    assert flows[0].items[0].size == "groot"
    assert flows[0].items[1].text == "bron: Groningen"
    assert "CC BY-SA" in flows[0].items[3].text


def test_markdown_heading_and_prose_are_left_aligned() -> None:
    text = """
{{< kop links middel >}}Rubriek{{< /kop >}}

## Markdown tussenkop

gewone alinea links
"""
    flows = pp.parse_page_flows(text)
    items = flows[0].items
    assert isinstance(items[0], pp.TitleItem)
    assert items[0].align == "links" and items[0].size == "middel"
    assert isinstance(items[1], pp.TitleItem)
    assert items[1].text == "Markdown tussenkop"
    assert items[1].align == "links" and items[1].size == "middel"
    assert isinstance(items[2], pp.TextItem)
    assert items[2].text == "gewone alinea links"


def test_parse_inline_vsa_fence_between_prose() -> None:
    """``::: vsa`` / ``::: vsa-notatie`` worden muziek, niet proza-regels."""
    text = """---
title: "Demo"
---

{{< kop >}}Blad{{< /kop >}}

{{< bieb id="a/b/c" />}}

***Eer aan de Vader ...***

### Tropaar

::: vsa
<!-- commentaar -->
[:] {/Hei_}{/lig_} is de Heer. [//:]
:::

***Nu en altijd ...***

::: vsa-notatie
[:] Amen. [//:]
:::
"""
    flows = pp.parse_page_flows(text)
    assert len(flows) == 1
    kinds = [type(i).__name__ for i in flows[0].items]
    assert kinds == [
        "TitleItem",
        "MusicItem",
        "TextItem",
        "TitleItem",
        "InlineVsaItem",
        "TextItem",
        "InlineVsaItem",
    ]
    first = flows[0].items[4]
    assert isinstance(first, pp.InlineVsaItem)
    assert first.key == "inline-vsa-1"
    assert "Hei_" in first.body
    assert "::: vsa" not in first.body
    assert not first.compact
    second = flows[0].items[6]
    assert isinstance(second, pp.InlineVsaItem)
    assert second.key == "inline-vsa-2"
    assert "Amen" in second.body
    assert flows[0].has_music
    assert flows[0].music_ids == ["a/b/c"]


def test_parse_inline_vsa_inside_bijelkaar_is_compact() -> None:
    text = """
{{< pdf-bijelkaar >}}

::: vsa
[:] {/Hei_}{/lig_}. [//:]
:::

{{< /pdf-bijelkaar >}}
"""
    flows = pp.parse_page_flows(text)
    assert len(flows) == 1
    item = flows[0].items[0]
    assert isinstance(item, pp.InlineVsaItem)
    assert item.compact
    assert flows[0].any_compact


def test_parse_unclosed_inline_vsa_raises() -> None:
    text = """
::: vsa
[:] {/Hei_}{/lig_}. [//:]
"""
    with pytest.raises(ValueError, match="sluitende"):
        pp.parse_page_flows(text)


def test_build_colofon_when_missing_vbox(tmp_path, monkeypatch) -> None:
    cat = tmp_path / "catalogus"
    leaf = cat / "a" / "b" / "c"
    leaf.mkdir(parents=True)
    (leaf / "x.mvsa").write_text(
        '@do C4\n@copyright "CC BY-SA 4.0 — zie colofon"\n'
        '@bron "Groningen"\nL: a |\nS: c |\n',
        encoding="utf-8",
    )
    monkeypatch.setattr(pp, "CATALOGUS", cat)
    text = pp.resolve_bieb_onderdeel("a/b/c", "colofon")
    assert text.startswith("Colofon")
    assert "CC BY-SA 4.0" in text
    assert "Bibliotheek-id: a/b/c" in text
    assert "Bron: Groningen" in text


def test_copyright_falls_back_to_mscz_metatag(tmp_path, monkeypatch) -> None:
    """Geïmporteerde sketch zonder ``@copyright``: lees MuseScore-metaTag."""
    import zipfile

    cat = tmp_path / "catalogus"
    leaf = cat / "a" / "b" / "c"
    leaf.mkdir(parents=True)
    (leaf / "a.mscz.mvsa").write_text("@do C4\nL: a |\nS: c |\n", encoding="utf-8")
    mscx = (
        '<?xml version="1.0"?>\n<museScore>\n'
        '<metaTag name="copyright">CC BY-SA 4.0 — zie colofon</metaTag>\n'
        "</museScore>\n"
    )
    mscz = leaf / "a.mscz"
    with zipfile.ZipFile(mscz, "w") as zf:
        zf.writestr("score.mscx", mscx)
    monkeypatch.setattr(pp, "CATALOGUS", cat)
    assert "CC BY-SA" in pp.resolve_bieb_onderdeel("a/b/c", "copyright")


def test_expand_pagina_md_path_directory(tmp_path, monkeypatch) -> None:
    """Map → recursief index.md (bestand-of-map)."""
    slot = tmp_path / "koormappen" / "x" / "slot"
    slot.mkdir(parents=True)
    idx = slot / "index.md"
    other = slot / "notes.md"
    idx.write_text("---\ntitle: X\n---\n", encoding="utf-8")
    other.write_text("# n\n", encoding="utf-8")
    monkeypatch.setattr(pp, "ROOT", tmp_path)
    monkeypatch.setattr(pp, "CONTENT", tmp_path)
    got = pp.expand_pagina_md_path(tmp_path / "koormappen")
    assert got == [idx.resolve()]


def test_expand_pagina_md_path_short_catalogus(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Kort pad t.o.v. catalogus via resolve_user_path."""
    leaf = (
        tmp_path
        / "content-source"
        / "catalogus"
        / "tweede-antifoon"
        / "weekdagen"
        / "hemelum"
    )
    leaf.mkdir(parents=True)
    idx = leaf / "index.md"
    idx.write_text("---\ntitle: X\n---\n", encoding="utf-8")
    monkeypatch.setattr(pp, "ROOT", tmp_path)
    monkeypatch.chdir(tmp_path)
    got = pp.expand_pagina_md_path(Path("tweede-antifoon/weekdagen/hemelum"))
    assert got == [idx.resolve()]


def test_catalogus_leaf_id(tmp_path, monkeypatch) -> None:
    cat = tmp_path / "catalogus"
    leaf = cat / "tropaar" / "zondag-toon-1" / "groningen"
    leaf.mkdir(parents=True)
    md = leaf / "index.md"
    md.write_text("{{< bieb id=\"tropaar/zondag-toon-1/groningen\" />}}\n", encoding="utf-8")
    monkeypatch.setattr(pp, "CATALOGUS", cat)
    assert pp.catalogus_leaf_id(md) == "tropaar/zondag-toon-1/groningen"
    koor = tmp_path / "koormappen" / "x" / "index.md"
    koor.parent.mkdir(parents=True)
    koor.write_text("x\n", encoding="utf-8")
    assert pp.catalogus_leaf_id(koor) is None


def test_ensure_catalogus_derived_titles_injects(tmp_path, monkeypatch) -> None:
    cat = tmp_path / "catalogus"
    leaf = cat / "tropaar" / "zondag-toon-1" / "groningen"
    leaf.mkdir(parents=True)
    (leaf / "x.vsa").write_text(
        "---\ntitel: Tropaar zondag toon 1\nsoort: tropaar\n---\nL: a\n",
        encoding="utf-8",
    )
    md = leaf / "index.md"
    md.write_text(
        '{{< bieb id="tropaar/zondag-toon-1/groningen" />}}\n',
        encoding="utf-8",
    )
    monkeypatch.setattr(pp, "CATALOGUS", cat)
    flows = pp.parse_page_flows(md.read_text(encoding="utf-8"))
    assert not any(
        isinstance(i, pp.TitleItem) for i in flows[0].items
    )
    flows = pp.ensure_catalogus_derived_titles(flows, md)
    titles = [i.text for i in flows[0].items if isinstance(i, pp.TitleItem)]
    assert len(titles) == 1
    assert "Tropaar" in titles[0]
    assert "Groningen" in titles[0]


def test_ensure_catalogus_derived_titles_skips_existing_hash(
    tmp_path, monkeypatch
) -> None:
    cat = tmp_path / "catalogus"
    leaf = cat / "a" / "b" / "c"
    leaf.mkdir(parents=True)
    md = leaf / "index.md"
    md.write_text("# Handmatig\n{{< bieb id=\"a/b/c\" />}}\n", encoding="utf-8")
    monkeypatch.setattr(pp, "CATALOGUS", cat)
    flows = pp.parse_page_flows(md.read_text(encoding="utf-8"))
    flows = pp.ensure_catalogus_derived_titles(flows, md)
    titles = [i.text for i in flows[0].items if isinstance(i, pp.TitleItem)]
    assert titles == ["Handmatig"]


def test_ensure_catalogus_derived_titles_skips_koormap(
    tmp_path, monkeypatch
) -> None:
    cat = tmp_path / "catalogus"
    cat.mkdir()
    monkeypatch.setattr(pp, "CATALOGUS", cat)
    md = tmp_path / "koormappen" / "slot" / "index.md"
    md.parent.mkdir(parents=True)
    md.write_text('{{< bieb id="a/b/c" />}}\n', encoding="utf-8")
    flows = pp.parse_page_flows(md.read_text(encoding="utf-8"))
    flows = pp.ensure_catalogus_derived_titles(flows, md)
    assert not any(isinstance(i, pp.TitleItem) for i in flows[0].items)


def test_compose_voorzien_pdf_contains_marker(tmp_path: Path) -> None:
    import pymupdf

    dest = tmp_path / "index.md.pdf"
    pp.compose_voorzien_pdf(dest, title="Prokimen Test (Groningen)")
    doc = pymupdf.open(dest)
    try:
        text = doc[0].get_text()
    finally:
        doc.close()
    assert "Voorzien" in text
    assert "gereserveerd" in text
    assert "Prokimen" in text


def test_prose_notes_from_catalogus_md() -> None:
    text = """---
title: X
---

Dit is alleen van toepassing in een Liturgie waarin ook een Diaken deelneemt.

{{< bieb id="dialoog-met-diaken/default/hemelum" />}}
"""
    assert pp.prose_notes_from_catalogus_md(text) == [
        "Dit is alleen van toepassing in een Liturgie waarin ook een Diaken deelneemt."
    ]


def test_md_inline_plain_and_style() -> None:
    assert pp._md_inline_plain_and_style("***vet cursief***") == (
        "vet cursief",
        "bolditalic",
    )
    assert pp._md_inline_plain_and_style("**vet**") == ("vet", "bold")
    assert pp._md_inline_plain_and_style("*cursief*") == ("cursief", "italic")
    assert pp._md_inline_plain_and_style("gewoon") == ("gewoon", "normal")


def test_compose_tekstblad_pagina_pdf_trims_and_titles(tmp_path: Path) -> None:
    import pymupdf

    src_path = tmp_path / "x.tekstblad.pdf"
    src = pymupdf.open()
    sp = src.new_page(width=595, height=842)
    sp.insert_text((50, 80), "D: Laat ons de Here bidden", fontsize=12)
    sp.insert_text((50, 120), "P: Want heilig zijt Gij", fontsize=12)
    src.save(src_path)
    src.close()

    dest = tmp_path / "index.md.pdf"
    pp.compose_tekstblad_pagina_pdf_from_body(
        dest,
        title="(7d) Dialoog met Diaken",
        notes=[
            "***Dit is alleen van toepassing in een Liturgie waarin ook een Diaken deelneemt.***"
        ],
        body_pdf=src_path,
    )
    doc = pymupdf.open(dest)
    try:
        assert len(doc) == 1
        text = doc[0].get_text().replace("\xa0", " ")
    finally:
        doc.close()
    assert "(7d) Dialoog met Diaken" in text
    assert "Diaken deelneemt" in text
    assert "***" not in text
    assert "Laat ons de Here bidden" in text


def test_resolve_svgs_translit_uses_sibling(tmp_path, monkeypatch) -> None:
    source = tmp_path / "lied.vsa"
    source.write_text("[:] Amen. [:]\n", encoding="utf-8")
    tsvg = tmp_path / "lied.vsa.translit-cyrl.svg"
    tsvg.write_text(
        '<?xml version="1.0"?>\n<svg xmlns="http://www.w3.org/2000/svg"/>\n',
        encoding="utf-8",
    )
    pp.stamp_sibling_svg(source, tsvg)
    monkeypatch.setattr(pp, "ROOT", tmp_path)
    outs = pp.resolve_svgs_for_pdf(source, translit_modus="cyrl")
    assert outs == [tsvg]


def test_resolve_svgs_translit_falls_back_when_modus_niet_van_toepassing(
    tmp_path, monkeypatch
) -> None:
    source = tmp_path / "lied.vsa"
    source.write_text("[:] Amen. [:]\n", encoding="utf-8")
    base = tmp_path / "lied.vsa.svg"
    base.write_text(
        '<?xml version="1.0"?>\n<svg xmlns="http://www.w3.org/2000/svg"/>\n',
        encoding="utf-8",
    )
    pp.stamp_sibling_svg(source, base)
    monkeypatch.setattr(pp, "ROOT", tmp_path)
    # nls hoort niet bij puur Latijn → kale SVG
    outs = pp.resolve_svgs_for_pdf(source, translit_modus="latn")
    assert outs == [base]


def test_pagina_translit_pdf_out_path() -> None:
    md = Path("x/index.md")
    assert pp._pagina_translit_pdf_out_path(md, "latn").name == (
        "index.md.translit-latn.pdf"
    )
    assert pp._pagina_translit_pdf_out_path(md, "beide").name == (
        "index.md.translit-beide.pdf"
    )


def test_build_one_voorzien_without_bieb(tmp_path, monkeypatch) -> None:
    cat = tmp_path / "catalogus"
    leaf = cat / "prokimen" / "x" / "groningen"
    leaf.mkdir(parents=True)
    md = leaf / "index.md"
    md.write_text(
        "---\npublicatiestatus: voorzien\nautomatische_inhoud: false\n---\n\n"
        "Nog geen bron.\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(pp, "CATALOGUS", cat)
    monkeypatch.setattr(pp, "ROOT", tmp_path)
    out = pp.build_one(md, force=True)
    assert out is not None
    assert out.name == "index.md.pdf"
    import pymupdf

    assert "Voorzien" in pymupdf.open(out)[0].get_text()


def test_export_blad_svgs_mscz_uses_mscz_cli(tmp_path, monkeypatch) -> None:
    source = tmp_path / "lied.mscz"
    source.write_bytes(b"fake")
    dest = tmp_path / "out.svg"
    calls: list[list[str]] = []

    def fake_call(cmd: list[str], cwd: str | None = None) -> None:
        calls.append(list(cmd))
        dest.write_text("<svg/>", encoding="utf-8")

    monkeypatch.setattr(pp, "_mscz_cli", lambda: ["mscz"])
    monkeypatch.setattr(pp.subprocess, "check_call", fake_call)
    pages = pp.export_blad_svgs(source, dest)
    assert pages == [dest]
    assert calls[0][:2] == ["mscz", "svg"]
    assert str(source) in calls[0]


def test_export_blad_svgs_mvsa_uses_mvsa_cli(tmp_path, monkeypatch) -> None:
    source = tmp_path / "lied.mvsa"
    source.write_text("x", encoding="utf-8")
    dest = tmp_path / "out.svg"
    calls: list[list[str]] = []

    def fake_call(cmd: list[str], cwd: str | None = None) -> None:
        calls.append(list(cmd))
        dest.write_text("<svg/>", encoding="utf-8")

    monkeypatch.setattr(pp, "_mvsa_cli", lambda: ["mvsa"])
    monkeypatch.setattr(pp.subprocess, "check_call", fake_call)
    pp.export_blad_svgs(source, dest, compact=True)
    assert calls[0][:2] == ["mvsa", "svg"]
    assert "--compact" in calls[0]


def test_resolve_svgs_prefers_product(tmp_path: Path) -> None:
    source = tmp_path / "lied.mscz"
    source.write_bytes(b"fake")
    product = tmp_path / "lied.mscz.svg"
    product.write_text("<svg/>", encoding="utf-8")
    pp.stamp_sibling_svg(source, product)
    work = tmp_path / "work"
    work.mkdir()
    paths = pp.resolve_svgs_for_pdf(source, work, uv_id="a/b")
    assert paths == [product]


def test_resolve_svgs_uses_legacy_bladreeks(tmp_path: Path) -> None:
    source = tmp_path / "lied.mscz"
    source.write_bytes(b"fake")
    p1 = tmp_path / "lied.mscz-1.svg"
    p2 = tmp_path / "lied.mscz-2.svg"
    p1.write_text("<svg>1</svg>", encoding="utf-8")
    p2.write_text("<svg>2</svg>", encoding="utf-8")
    work = tmp_path / "work"
    work.mkdir()
    paths = pp.resolve_svgs_for_pdf(source, work, uv_id="a/b")
    assert paths == [p1, p2]


def test_resolve_svgs_exports_when_missing(tmp_path, monkeypatch) -> None:
    source = tmp_path / "lied.mscz"
    source.write_bytes(b"fake")
    work = tmp_path / "work"
    work.mkdir()
    exported: list[Path] = []
    meta_calls: list[tuple] = []

    def fake_export(
        src: Path, dest: Path, *, compact: bool = False, section: str | None = None
    ):
        exported.append(dest)
        dest.write_text("<svg/>", encoding="utf-8")
        return [dest]

    def fake_meta(src: Path, paths: list):
        meta_calls.append((src, list(paths)))

    monkeypatch.setattr(pp, "export_blad_svgs", fake_export)
    monkeypatch.setattr(pp, "refresh_svg_products_meta", fake_meta)
    paths = pp.resolve_svgs_for_pdf(source, work, uv_id="x/y")
    assert paths == [tmp_path / "lied.mscz.svg"]
    assert exported == [paths[0]]
    assert pp.product_svg_stamp_ok(source, paths[0])
    assert meta_calls == [(source, paths)]


def test_resolve_svgs_exports_when_stale(tmp_path, monkeypatch) -> None:
    source = tmp_path / "lied.vsa"
    source.write_text("[:] Amen. [:]\n", encoding="utf-8")
    product = tmp_path / "lied.vsa.svg"
    product.write_text("<svg>oud</svg>", encoding="utf-8")
    # Stempel hoort bij andere inhoud → verouderd.
    import product_meta as pm

    pm.stamp_svg(
        product,
        source_hash="niet-de-echte-hash",
        source_kind=pm.SOURCE_KIND_VSA,
        generated_at="2026-01-01T00:00:00+00:00",
        generator=pm.GENERATOR_VSA_PDF,
    )
    exported: list[Path] = []

    def fake_export(
        src: Path, dest: Path, *, compact: bool = False, section: str | None = None
    ):
        exported.append(dest)
        dest.write_text("<svg>nieuw</svg>", encoding="utf-8")
        return [dest]

    monkeypatch.setattr(pp, "export_blad_svgs", fake_export)
    monkeypatch.setattr(pp, "refresh_svg_products_meta", lambda *a, **k: None)
    paths = pp.resolve_svgs_for_pdf(source, uv_id="x/y")
    assert paths == [product]
    assert exported == [product]
    assert pp.product_svg_stamp_ok(source, product)


def test_svg_zonder_stempel_telt_als_vers_via_products_meta(tmp_path) -> None:
    """CI-SVG zonder stempel maar met kloppende meta: geen MuseScore-export."""
    from street_meta import write_products_meta

    source = tmp_path / "lied.mvsa"
    source.write_text("[:] Amen. [:]\n", encoding="utf-8")
    svg = tmp_path / "lied.mvsa.svg"
    svg.write_text("<svg>ci</svg>", encoding="utf-8")
    assert not pp.product_svg_stamp_ok(source, svg)  # nog geen meta
    write_products_meta(source, {"svg": svg})
    assert pp.product_svg_stamp_ok(source, svg)
    # Bron verandert -> meta verouderd -> opnieuw exporteren.
    source.write_text("[:] Amen, amen. [:]\n", encoding="utf-8")
    assert not pp.product_svg_stamp_ok(source, svg)


def test_system_cut_points_between_staff_clusters(tmp_path: Path) -> None:
    """Snijpunten vallen in de gap tussen systemen, niet midden in een balk."""
    # Twee systemen: staflijnen ~100–140 en ~400–440 (gap > 200)
    svg = tmp_path / "tall.svg"
    svg.write_text(
        """<?xml version="1.0"?>
<svg xmlns="http://www.w3.org/2000/svg" width="100" height="500"
     viewBox="0 0 100 500">
  <polyline class="StaffLines" points="0,100 100,100"/>
  <polyline class="StaffLines" points="0,110 100,110"/>
  <polyline class="StaffLines" points="0,120 100,120"/>
  <polyline class="StaffLines" points="0,130 100,130"/>
  <polyline class="StaffLines" points="0,140 100,140"/>
  <polyline class="StaffLines" points="0,400 100,400"/>
  <polyline class="StaffLines" points="0,410 100,410"/>
  <polyline class="StaffLines" points="0,420 100,420"/>
  <polyline class="StaffLines" points="0,430 100,430"/>
  <polyline class="StaffLines" points="0,440 100,440"/>
</svg>
""",
        encoding="utf-8",
    )
    pdf_h = 500.0
    cuts = pp.system_cut_points_pdf(svg, pdf_h)
    assert cuts[-1] == pdf_h
    assert len(cuts) == 2
    # Middelste snede ≈ (140+400)/2 = 270
    assert 250.0 < cuts[0] < 290.0
    systems = pp._cluster_systems(pp._staff_line_ys(svg.read_text(encoding="utf-8")))
    assert len(systems) == 2


def test_system_cut_keeps_bracketed_staves_together(tmp_path: Path) -> None:
    """Accolade (Bracket) over twee balken = één systeem; geen snede ertussen.

    Koormap-paginataal §8a. Zonder Bracket blijft elke balk een systeem
    (zie test_system_cut_points_between_staff_clusters).
    """
    svg = tmp_path / "grand.svg"
    svg.write_text(
        """<?xml version="1.0"?>
<svg xmlns="http://www.w3.org/2000/svg" width="100" height="500"
     viewBox="0 0 100 500">
  <polyline class="StaffLines" points="0,100 100,100"/>
  <polyline class="StaffLines" points="0,140 100,140"/>
  <polyline class="StaffLines" points="0,400 100,400"/>
  <polyline class="StaffLines" points="0,440 100,440"/>
  <path class="Bracket" transform="matrix(1,0,0,1,0,0)" d="M0,90 L8,90 L8,450 L0,450"/>
</svg>
""",
        encoding="utf-8",
    )
    text = svg.read_text(encoding="utf-8")
    staves = pp._cluster_systems(pp._staff_line_ys(text))
    assert len(staves) == 2
    systems = pp._score_systems(text)
    assert len(systems) == 1
    cuts = pp.system_cut_points_pdf(svg, 500.0)
    assert cuts == [500.0]


def test_system_cut_uses_bracket_polyline_not_each_staff(tmp_path: Path) -> None:
    """Geloofsbelijdenis-achtig: accolade is een polyline over twee balken."""
    svg = tmp_path / "poly.svg"
    svg.write_text(
        """<?xml version="1.0"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 900">
  <polyline class="StaffLines" points="10,100 90,100"/>
  <polyline class="StaffLines" points="10,140 90,140"/>
  <polyline class="StaffLines" points="10,400 90,400"/>
  <polyline class="StaffLines" points="10,440 90,440"/>
  <polyline class="StaffLines" points="10,700 90,700"/>
  <polyline class="StaffLines" points="10,740 90,740"/>
  <polyline class="Bracket" points="4,90 4,450"/>
  <polyline class="Bracket" points="4,690 4,750"/>
</svg>
""",
        encoding="utf-8",
    )
    systems = pp._score_systems(svg.read_text(encoding="utf-8"))
    assert len(systems) == 2
    cuts = pp.system_cut_points_pdf(svg, 900.0)
    assert len(cuts) == 2
    assert 500.0 < cuts[0] < 650.0


def test_system_cut_points_between_vsa_lines(tmp_path: Path) -> None:
    """Pure .vsa.svg: snede tussen vsa-line-groepen (geen StaffLines)."""
    svg = tmp_path / "vsa.svg"
    svg.write_text(
        """<?xml version="1.0"?>
<svg class="vsa-svg" xmlns="http://www.w3.org/2000/svg" width="100" height="200"
     viewBox="0 0 100 200">
  <g class="vsa-score">
    <g class="vsa-line" data-vsa-line="1">
      <text class="vsa-text" x="10" y="40">regel een</text>
      <line x1="10" y1="45" x2="90" y2="45"/>
    </g>
    <g class="vsa-line" data-vsa-line="2">
      <text class="vsa-text" x="10" y="140">regel twee</text>
      <line x1="10" y1="145" x2="90" y2="145"/>
    </g>
  </g>
</svg>
""",
        encoding="utf-8",
    )
    pdf_h = 200.0
    assert pp._staff_line_ys(svg.read_text(encoding="utf-8")) == []
    systems = pp._vsa_line_systems(svg.read_text(encoding="utf-8"))
    assert len(systems) == 2
    assert systems[0] == (40.0, 40.0)
    assert systems[1] == (140.0, 140.0)
    cuts = pp.system_cut_points_pdf(svg, pdf_h)
    assert cuts[-1] == pdf_h
    assert len(cuts) == 2
    # Mid tussen tekst y=40 en y=140 → 90 (glyph-lijnen tellen niet mee).
    assert 80.0 < cuts[0] < 110.0


def test_system_cut_points_translit_ignores_overlapping_glyph_paths(
    tmp_path: Path,
) -> None:
    """Vorm A: EHM/ELM-paden mogen in y overlappen; snede volgt tekst+translit."""
    svg = tmp_path / "translit.svg"
    # Opzettelijk: path van regel 1 eindigt onder start van path regel 2
    # (zoals echte translit-SVG’s) — snede mag niet door de letters.
    svg.write_text(
        """<?xml version="1.0"?>
<svg class="vsa-svg" xmlns="http://www.w3.org/2000/svg" width="200" height="300"
     viewBox="0 0 200 300">
  <g class="vsa-score">
    <g class="vsa-line" data-vsa-line="1">
      <path d="M10 20 L10 95"/>
      <text class="vsa-text" x="20" y="40">Heer</text>
      <text class="vsa-text vsa-translit-text" x="20" y="61">Хиир</text>
      <path d="M20 70 L40 70"/>
    </g>
    <g class="vsa-line" data-vsa-line="2">
      <path d="M10 90 L10 160"/>
      <text class="vsa-text" x="20" y="120">God</text>
      <text class="vsa-text vsa-translit-text" x="20" y="141">Ход</text>
    </g>
  </g>
</svg>
""",
        encoding="utf-8",
    )
    systems = pp._vsa_line_systems(svg.read_text(encoding="utf-8"))
    assert systems == [(40.0, 61.0), (120.0, 141.0)]
    assert systems[0][1] < systems[1][0]
    cuts = pp.system_cut_points_pdf(svg, 300.0)
    assert cuts[-1] == 300.0
    # Mid tussen 61 en 120 → ≈90,5 — buiten beide tekstbanden.
    assert 70.0 < cuts[0] < 110.0
    assert not (40.0 <= cuts[0] <= 61.0)
    assert not (120.0 <= cuts[0] <= 141.0)


def test_system_cut_points_real_hemelum_deel2_vsa() -> None:
    """Catalogus-leaf hemelum-deel-2: snede tussen vsa-line, nooit erdoor."""
    svg = (
        pp.CATALOGUS
        / "geloofsbelijdenis"
        / "default"
        / "hemelum-deel-2"
        / "geloofsbelijdenis-default-hemelum-deel-2.vsa.svg"
    )
    if not svg.is_file():
        return
    text = svg.read_text(encoding="utf-8")
    assert pp._staff_line_ys(text) == []
    systems = pp._score_systems(text)
    assert len(systems) >= 20
    pdf_h = 968.0
    cuts = pp.system_cut_points_pdf(svg, pdf_h)
    assert cuts[-1] == pdf_h
    assert len(cuts) == len(systems)
    vb = [float(x) for x in re.search(r'viewBox="([^"]+)"', text).group(1).split()]
    min_y, vb_h = vb[1], vb[3]

    def to_svg(pdf_y: float) -> float:
        return min_y + pdf_y / pdf_h * vb_h

    for cut in cuts[:-1]:
        y = to_svg(cut)
        inside = [sys for sys in systems if sys[0] + 0.5 < y < sys[1] - 0.5]
        assert inside == []


def test_system_cut_real_eerste_antifoon_hemelum_keeps_grand_staff() -> None:
    """Eerste antifoon zondag Hemelum: 10 systemen (accolade), niet 20 balken."""
    svg = (
        pp.CATALOGUS
        / "eerste-antifoon"
        / "zondag"
        / "hemelum"
        / "eerste-antifoon-zondag-hemelum.mscz.svg"
    )
    if not svg.is_file():
        return
    text = svg.read_text(encoding="utf-8")
    staves = pp._cluster_systems(pp._staff_line_ys(text))
    systems = pp._score_systems(text)
    assert len(staves) == 20
    assert len(systems) == 10
    pdf_h = 1384.0384521484375
    cuts = pp.system_cut_points_pdf(svg, pdf_h)
    assert len(cuts) == 10
    vb = [float(x) for x in re.search(r'viewBox="([^"]+)"', text).group(1).split()]
    min_y, vb_h = vb[1], vb[3]

    def to_svg(pdf_y: float) -> float:
        return min_y + pdf_y / pdf_h * vb_h

    for cut in cuts[:-1]:
        y = to_svg(cut)
        inside = [sys for sys in systems if sys[0] - 1 <= y <= sys[1] + 1]
        assert inside == []

def test_open_svg_as_pdf_uses_dejavu_not_times(tmp_path: Path) -> None:
    """VSA-SVG-tekst moet DejaVu houden (geen Times-substitutie van MuPDF)."""

    font = pp._notation_font_file("DejaVu Sans")
    if font is None:
        import pytest

        pytest.skip("DejaVu Sans TTF niet gevonden (VSA-tooling assets)")

    svg = tmp_path / "sample.vsa.svg"
    svg.write_text(
        """<?xml version="1.0"?>
<svg xmlns="http://www.w3.org/2000/svg" width="200" height="80"
     viewBox="0 0 200 80">
  <text class="vsa-text" x="10.00" y="40.00" xml:space="preserve"
        font-family="DejaVu Sans" font-size="20.00">Laat</text>
  <text class="vsa-text" x="60.00" y="40.00" xml:space="preserve"
        font-family="DejaVu Sans" font-size="20.00">ons</text>
</svg>
""",
        encoding="utf-8",
    )
    doc = pp.open_svg_as_pdf(svg)
    try:
        fonts = " ".join(f[3] for f in doc[0].get_fonts())
        assert "DejaVu" in fonts
        assert "Times" not in fonts
        assert "Nimbus" not in fonts
        spans = []
        for block in doc[0].get_text("dict")["blocks"]:
            if block.get("type") != 0:
                continue
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    if span["text"].strip():
                        spans.append((span["text"], span["font"], span["bbox"][0]))
        assert spans[0][0] == "Laat"
        assert "DejaVu" in spans[0][1] or "dejavu" in spans[0][1].lower()
        assert abs(spans[0][2] - 10.0) < 0.1
        assert abs(spans[1][2] - 60.0) < 0.1
    finally:
        doc.close()


def test_main_accepts_yes_flag() -> None:
    """fix plakt -y op pdf.cmd; argparse mag niet crashen (exit 2)."""
    with pytest.raises(SystemExit) as ei:
        pp.main(["-y"])
    assert ei.value.code != 2
    with pytest.raises(SystemExit) as ei:
        pp.main(["--yes"])
    assert ei.value.code != 2


def test_notatiebron_is_vsa_niet_afgeleide_vsa_mvsa(monkeypatch, tmp_path) -> None:
    """``x.vsa.mvsa`` is afgeleid: de pdf gebruikt ``x.vsa`` (dus ``x.vsa.svg``)."""
    import index_md_pdf as m

    leaf = tmp_path / "kondak" / "x" / "hemelum"
    leaf.mkdir(parents=True)
    vsa = leaf / "kondak-x-hemelum.vsa"
    vsa.write_text("v", encoding="utf-8")
    (leaf / "kondak-x-hemelum.vsa.mvsa").write_text("m", encoding="utf-8")
    monkeypatch.setattr(m, "CATALOGUS", tmp_path)

    assert m.try_find_notation_source("kondak/x/hemelum") == vsa
    assert m.product_svg_path(vsa).name == "kondak-x-hemelum.vsa.svg"

    # Een echte (enkelvoudige) .mvsa-bron wint wel van de .vsa.
    mvsa = leaf / "kondak-x-hemelum.mvsa"
    mvsa.write_text("m", encoding="utf-8")
    assert m.try_find_notation_source("kondak/x/hemelum") == mvsa
    mvsa.unlink()

    # Met @sectie telt de afgeleide schets mee (secties bestaan alleen in MVSA).
    assert (
        m.try_find_notation_source("kondak/x/hemelum@cyclus-1").name
        == "kondak-x-hemelum.vsa.mvsa"
    )


def test_parse_uitlijning_op_bieb_en_muziek(tmp_path, monkeypatch) -> None:
    """``uitlijning="links|midden|rechts"`` op bieb/muziek; default midden."""
    cat = tmp_path / "catalogus"
    for uv in ("a/b/c", "a/b/d", "a/b/e"):
        leaf = cat.joinpath(*uv.split("/"))
        leaf.mkdir(parents=True)
        (leaf / "x.mvsa").write_text("@do C4\nL: a |\nS: c |\n", encoding="utf-8")
    monkeypatch.setattr(pp, "CATALOGUS", cat)
    text = """---
title: "Demo"
---

{{< bieb id="a/b/c" uitlijning="links" />}}

{{< bieb id="a/b/d" />}}

{{< bieb id="a/b/e" uitlijning="rechts" >}}
{{< muziek >}}
{{< muziek uitlijning="links" >}}
{{< /bieb >}}
"""
    flows = pp.parse_page_flows(text)
    music = [i for f in flows for i in f.items if isinstance(i, pp.MusicItem)]
    assert [(m.uv_id, m.align) for m in music] == [
        ("a/b/c", "links"),
        ("a/b/d", "links"),
        ("a/b/e", "rechts"),  # blok-uitlijning geldt voor muziek zonder eigen waarde
        ("a/b/e", "links"),  # eigen waarde wint
    ]


def test_parse_uitlijning_ongeldig_geeft_fout(tmp_path, monkeypatch) -> None:
    cat = tmp_path / "catalogus"
    leaf = cat / "a" / "b" / "c"
    leaf.mkdir(parents=True)
    (leaf / "x.mvsa").write_text("@do C4\nL: a |\nS: c |\n", encoding="utf-8")
    monkeypatch.setattr(pp, "CATALOGUS", cat)
    text = '{{< bieb id="a/b/c" uitlijning="diagonaal" />}}\n'
    with pytest.raises(ValueError, match="uitlijning"):
        pp.parse_page_flows(text)


def test_muziek_uitlijning_in_pdf(tmp_path, monkeypatch) -> None:
    """Een smalle SVG staat links/midden/rechts op de pagina."""
    import pymupdf

    svg = tmp_path / "lied.mvsa.svg"
    svg.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="60" '
        'viewBox="0 0 200 60"><text x="0" y="30" font-size="20" '
        'font-family="DejaVu Sans">KLANK</text></svg>',
        encoding="utf-8",
    )
    monkeypatch.setattr(pp, "find_notation_source", lambda _uv: tmp_path / "lied.mvsa")
    monkeypatch.setattr(pp, "resolve_svgs_for_pdf", lambda *a, **k: [svg])

    def x_of(align: str) -> float:
        dest = tmp_path / f"{align}.pdf"
        flow = pp.PageFlow(items=[pp.MusicItem("a/b/c", compact=False, align=align)])
        pp._compose_flow_svg(flow, dest, work=tmp_path / f"w-{align}")
        doc = pymupdf.open(dest)
        try:
            words = [w for w in doc[0].get_text("words") if "KLANK" in w[4]]
        finally:
            doc.close()
        assert words, "tekst uit de SVG ontbreekt in de pdf"
        return float(words[0][0])

    links, midden, rechts = x_of("links"), x_of("midden"), x_of("rechts")
    assert links < midden < rechts
    assert abs(links - pp._MARGIN) < 3.0
    assert rechts > pp._A4_W - pp._MARGIN - 200 - 3.0


def _vsa_leaf(cat: Path, uv: str) -> Path:
    """Uitvoeringsvorm met .vsa- én partituurplaatje (dus normaal wisselbaar)."""
    leaf = cat.joinpath(*uv.split("/"))
    leaf.mkdir(parents=True)
    (leaf / "x.vsa").write_text("---\ntaal: nl\n---\nHeer\n", encoding="utf-8")
    (leaf / "x.vsa.svg").write_text("<svg/>", encoding="utf-8")
    (leaf / "x.vsa.mvsa").write_text("@do C4\nL: Heer |\nS: c |\n", encoding="utf-8")
    (leaf / "x.vsa.mvsa.svg").write_text("<svg/>", encoding="utf-8")
    return leaf


def _muziek(text: str):
    flows = pp.parse_page_flows(text)
    return flows, [i for f in flows for i in f.items if isinstance(i, pp.MusicItem)]


def test_schrift_kiest_vsa_en_is_niet_wisselbaar(tmp_path, monkeypatch) -> None:
    cat = tmp_path / "catalogus"
    leaf = _vsa_leaf(cat, "a/b/c")
    monkeypatch.setattr(pp, "CATALOGUS", cat)
    flows, music = _muziek(
        '{{< bieb id="a/b/c" />}}\n\n{{< bieb id="a/b/c" schrift="cyrl" />}}\n'
    )
    assert [m.schrift for m in music] == [None, "cyrl"]
    assert music[0].key != music[1].key
    assert music[1].bron() == leaf / "x.vsa"
    assert len(pp.wisselbare_stukken(flows)) == 1
    assert pp._vaste_schrift_svgs(flows) == [leaf / "x.vsa.translit-cyrl.svg"]
    gekozen = pp.flows_met_keuzes(flows, ["partituur"])
    bronnen = [i.bron().name for f in gekozen for i in f.items]
    assert bronnen == ["x.vsa.mvsa", "x.vsa"]


def test_schrift_erft_van_blok(tmp_path, monkeypatch) -> None:
    cat = tmp_path / "catalogus"
    _vsa_leaf(cat, "a/b/c")
    monkeypatch.setattr(pp, "CATALOGUS", cat)
    _flows, music = _muziek(
        '{{< bieb id="a/b/c" schrift="cyrl" >}}\n{{< muziek >}}\n'
        '{{< muziek schrift="latn" >}}\n{{< /bieb >}}\n'
    )
    assert [m.schrift for m in music] == ["cyrl", "latn"]


@pytest.mark.parametrize(
    "params", ['schrift="grieks"', 'schrift="cyrl" weergave="partituur"']
)
def test_schrift_fouten(tmp_path, monkeypatch, params) -> None:
    cat = tmp_path / "catalogus"
    _vsa_leaf(cat, "a/b/c")
    monkeypatch.setattr(pp, "CATALOGUS", cat)
    with pytest.raises(ValueError, match="schrift"):
        pp.parse_page_flows(f'{{{{< bieb id="a/b/c" {params} />}}}}\n')


def test_parse_regelbreedte_en_systemen(tmp_path, monkeypatch) -> None:
    """``regelbreedte=``/``systemen=`` op bieb/muziek; blokwaarde wordt geërfd."""
    cat = tmp_path / "catalogus"
    for uv in ("a/b/c", "a/b/d", "a/b/e"):
        leaf = cat.joinpath(*uv.split("/"))
        leaf.mkdir(parents=True)
        (leaf / "x.mvsa").write_text("@do C4\nL: a |\nS: c |\n", encoding="utf-8")
    monkeypatch.setattr(pp, "CATALOGUS", cat)
    text = """---
title: "Demo"
---

{{< bieb id="a/b/c" regelbreedte="1300" />}}

{{< bieb id="a/b/d" systemen="2" />}}

{{< bieb id="a/b/e" systemen="3" >}}
{{< muziek >}}
{{< muziek systemen="1" >}}
{{< /bieb >}}
"""
    flows = pp.parse_page_flows(text)
    music = [i for f in flows for i in f.items if isinstance(i, pp.MusicItem)]
    assert [(m.breedte, m.systemen) for m in music] == [
        (1300.0, None),
        (None, 2),
        (None, 3),
        (None, 1),
    ]


def test_regelbreedte_en_systemen_samen_geeft_fout(tmp_path, monkeypatch) -> None:
    cat = tmp_path / "catalogus"
    leaf = cat / "a" / "b" / "c"
    leaf.mkdir(parents=True)
    (leaf / "x.mvsa").write_text("@do C4\nL: a |\nS: c |\n", encoding="utf-8")
    monkeypatch.setattr(pp, "CATALOGUS", cat)
    text = '{{< bieb id="a/b/c" regelbreedte="1300" systemen="2" />}}\n'
    with pytest.raises(ValueError, match="allebei"):
        pp.parse_page_flows(text)


def test_regelbreedte_en_systemen_buiten_bereik() -> None:
    with pytest.raises(ValueError, match="regelbreedte"):
        pp._parse_regelbreedte('regelbreedte="50"')
    with pytest.raises(ValueError, match="systemen"):
        pp._parse_systemen('systemen="0"')
    assert pp._parse_regelbreedte('regelbreedte="1300,5"') == 1300.5
    assert pp._parse_regelbreedte("id=x") is None


def test_vsa_blok_opties_uitlijning_en_regelbreedte() -> None:
    text = (
        "# T\n\n"
        '::: vsa uitlijning="midden" regelbreedte="500"\n[:] een [:]\n:::\n\n'
        "::: vsa\n[:] twee [:]\n:::\n"
    )
    items = [
        i
        for f in pp.parse_page_flows(text)
        for i in f.items
        if isinstance(i, pp.InlineVsaItem)
    ]
    assert [(i.align, i.breedte) for i in items] == [("midden", 500.0), ("links", None)]


def _vsa_svg(tmp_path, ys):
    regels = "".join(
        f'<g class="vsa-line"><text x="0" y="{y}">a</text></g>' for y in ys
    )
    svg = tmp_path / "v.svg"
    svg.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 400">{regels}</svg>',
        encoding="utf-8",
    )
    return svg


def test_vsa_snijdt_niet_tussen_regels_van_een_stichos(tmp_path) -> None:
    """Accenttekens staan boven hun regel: alleen snijden bij een lege regel."""
    # paren (30,64), (132,166), (234,268): afstand 34 binnen, 68 ertussen
    svg = _vsa_svg(tmp_path, [30, 64, 132, 166, 234, 268])
    cuts = pp.system_cut_points_pdf(svg, 400.0)
    assert cuts == [98.0, 200.0, 400.0]


def test_vsa_zonder_lege_regels_snijdt_overal(tmp_path) -> None:
    svg = _vsa_svg(tmp_path, [30, 64, 98, 132])
    cuts = pp.system_cut_points_pdf(svg, 400.0)
    assert cuts[:3] == [47.0, 81.0, 115.0]


def test_tussenruimte_op_pdf_bijelkaar(tmp_path, monkeypatch) -> None:
    cat = tmp_path / "catalogus" / "a" / "b" / "c"
    cat.mkdir(parents=True)
    (cat / "x.mvsa").write_text("@do C4\nL: a |\nS: c |\n", encoding="utf-8")
    monkeypatch.setattr(pp, "CATALOGUS", tmp_path / "catalogus")
    text = """---
title: "Demo"
---

{{< pdf-bijelkaar tussenruimte="40%" >}}
{{< bieb id="a/b/c" />}}
{{< /pdf-bijelkaar >}}

{{< pdf-bijelkaar >}}
{{< bieb id="a/b/c" />}}
{{< /pdf-bijelkaar >}}
"""
    flows = pp.parse_page_flows(text)
    assert [f.tussenruimte for f in flows] == [0.4, 1.0]


def test_tussenruimte_buiten_bereik() -> None:
    with pytest.raises(ValueError, match="tussenruimte"):
        pp._parse_tussenruimte('tussenruimte="150"')
    assert pp._parse_tussenruimte('tussenruimte="0"') == 0.0
    assert pp._parse_tussenruimte("x") is None
