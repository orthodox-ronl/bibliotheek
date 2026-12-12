"""Tests voor afgeleide catalogus-titels (docs/catalogus-titels.md)."""

from __future__ import annotations

from pathlib import Path

from catalogus_root import (
    UITVOERINGSVORM_LINK_TITLES,
    derived_leaf_link_title,
    derived_leaf_title,
    derived_leaf_title_from_id,
    section_title,
    title_hint_from_source,
    words_title,
)
from check_catalogus_leaf_titles import find_issues, naam_issues


def test_words_and_section_title() -> None:
    assert words_title("johannes-de-theoloog") == "Johannes De Theoloog"
    assert section_title("default") == ""
    assert section_title("zondag-toon-1") == "Zondag Toon 1"


def test_derived_leaf_from_id() -> None:
    ident = "kondak/johannes-de-theoloog-toon-2/liturgikon"
    assert derived_leaf_link_title(ident) == "Liturgikon"
    assert derived_leaf_title_from_id(ident) == (
        "Kondak Johannes De Theoloog Toon 2 (Liturgikon)"
    )


def test_default_variant_has_no_label(tmp_path: Path) -> None:
    ident = "geloofsbelijdenis/default/hemelum"
    assert derived_leaf_link_title(ident) == "Hemelum"
    assert derived_leaf_title_from_id(ident) == "Geloofsbelijdenis (Hemelum)"
    assert derived_leaf_title(ident) == "Geloofsbelijdenis (Hemelum)"


def test_default_uitvoeringsvorm_has_no_label(tmp_path: Path) -> None:
    ident = "alleluia/communievers/default"
    assert derived_leaf_link_title(ident) == "Communievers"
    assert derived_leaf_title_from_id(ident) == "Alleluia Communievers"
    vsa = tmp_path / "x.vsa"
    vsa.write_text("---\ntitel: Alleluia\n---\n[/:] a [:]\n", encoding="utf-8")
    assert derived_leaf_title(ident, source_paths=[vsa]) == "Alleluia"


def test_derived_leaf_from_source(tmp_path: Path) -> None:
    vsa = tmp_path / "x.vsa"
    vsa.write_text(
        "---\nsoort: tropaar\ntitel: Opgestane Heer\n---\n[/:] a [:]\n",
        encoding="utf-8",
    )
    ident = "tropaar/zondag-toon-1/hemelum"
    assert title_hint_from_source(vsa) == "Tropaar — Opgestane Heer"
    assert derived_leaf_title(ident, source_paths=[vsa]) == (
        "Tropaar — Opgestane Heer (Hemelum)"
    )


def test_uv_data_file_matches_python() -> None:
    assert find_issues() == []
    assert "hemelum" in UITVOERINGSVORM_LINK_TITLES


def test_publicatiestam_zonder_intern_default():
    from catalogus_root import slash_to_stem, stem

    assert stem("onze-vader/default/hemelum-ksl") == "onze-vader-hemelum-ksl"
    assert stem("trisagion/gewoon/groningen") == "trisagion-gewoon-groningen"
    assert slash_to_stem("onze-vader/default/hemelum") == "onze-vader-hemelum"
    assert slash_to_stem("trisagion/gewoon") == "trisagion-gewoon"


def test_uiterlijke_vorm_zonder_default():
    from catalogus_root import (
        inwendig_id,
        parse_id,
        uiterlijk_id,
        uiterlijk_pad,
        zet_leaf_url,
    )

    assert uiterlijk_id("onze-vader/default/hemelum") == "onze-vader/hemelum"
    assert inwendig_id("onze-vader/hemelum") == "onze-vader/default/hemelum"
    assert parse_id("onze-vader/hemelum") == ("onze-vader", "default", "hemelum")
    assert (
        uiterlijk_pad("catalogus/onze-vader/default/hemelum/index.md.pdf")
        == "catalogus/onze-vader/hemelum/index.md.pdf"
    )
    tekst = zet_leaf_url("---\ntitle: x\n---\nbody\n", "onze-vader/default/hemelum")
    assert tekst == "---\nurl: /catalogus/onze-vader/hemelum/\ntitle: x\n---\nbody\n"
    assert zet_leaf_url(tekst, "a/gewoon/b") == "---\ntitle: x\n---\nbody\n"


def test_bewaking_bestandsnaam_met_default() -> None:
    assert naam_issues(["content-source/catalogus/z/default/uv/z-uv.mscz"]) == []
    assert len(naam_issues(["content-source/catalogus/z/default/uv/z-default-uv.mscz"])) == 1
