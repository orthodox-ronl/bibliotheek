"""Regressie: schermplaatjes van de eigen muziekrenderer (build_scherm_svg)."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_scherm_svg as b  # noqa: E402


class SchermSvgTests(unittest.TestCase):
    def test_doel_pad_kaal_en_sectie(self) -> None:
        mvsa = b.CATALOGUS / "a" / "b" / "c" / "x.mvsa"
        kaal = b.doel_pad(mvsa, "notes", None)
        self.assertEqual(kaal, b.UITVOER / "catalogus" / "a" / "b" / "c" / "x.mvsa.eigen-notes.svg")
        sec = b.doel_pad(mvsa, "vsa-notes", "vrede")
        self.assertEqual(sec.name, "x.mvsa@vrede.eigen-vsa-notes.svg")

    def test_stempel_rondreis(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.svg"
            p.write_text('<?xml version="1.0"?>\n<svg xmlns="http://www.w3.org/2000/svg"/>\n', encoding="utf-8")
            self.assertFalse(b.is_actueel(p, "a" * 64, "b" * 64))
            b.schrijf_met_stempel(p, "a" * 64, "b" * 64)
            self.assertTrue(b.is_actueel(p, "a" * 64, "b" * 64))
            self.assertFalse(b.is_actueel(p, "c" * 64, "b" * 64))
            self.assertIn("<svg", p.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()


class TranslitEnBronnenTests(unittest.TestCase):
    def test_doel_pad_translit(self) -> None:
        mvsa = b.CONTENT / "catalogus" / "x" / "y" / "z" / "lied.mvsa"
        self.assertEqual(
            b.doel_pad(mvsa, "notes", None, "cyrl").name,
            "lied.mvsa.eigen-notes.translit-cyrl.svg",
        )
        self.assertEqual(
            b.doel_pad(mvsa, "vsa-notes", None, "both").name,
            "lied.mvsa.eigen-vsa-notes.translit-beide.svg",
        )

    def test_import_mvsa_plaatje_heet_naar_de_mscz(self) -> None:
        imp = b.CONTENT / "catalogus" / "x" / "y" / "z" / "lied.print.mscz.mvsa"
        self.assertEqual(b.plaat_naam(imp), "lied.print.mscz")
        self.assertEqual(
            b.doel_pad(imp, "notes", None).name, "lied.print.mscz.eigen-notes.svg"
        )

    def test_vsa_en_import_bronnen(self) -> None:
        import tempfile
        from unittest import mock

        with tempfile.TemporaryDirectory() as tmp:
            cat = Path(tmp) / "catalogus"
            (cat / "a").mkdir(parents=True)
            (cat / "b").mkdir()
            (cat / "c").mkdir()
            (cat / "a" / "lied.vsa").write_text("x", encoding="utf-8")
            (cat / "a" / "lied.syl.vsa").write_text("x", encoding="utf-8")
            (cat / "b" / "lied.mscz.mvsa").write_text("x", encoding="utf-8")
            (cat / "b" / "lied.vsa").write_text("x", encoding="utf-8")
            (cat / "c" / "los.vsa").write_text("x", encoding="utf-8")
            canoniek = [cat / "c" / "los.mvsa"]
            with mock.patch.object(b, "CATALOGUS", cat):
                namen = [p.relative_to(cat).as_posix() for p in b.extra_bronnen(canoniek)]
        # a: alleen .vsa (geen .syl.vsa); b: import wint van .vsa; c: heeft al een .mvsa.
        self.assertEqual(namen, ["a/lied.vsa", "b/lied.mscz.mvsa"])


def test_print_bronnen_worden_nooit_getekend() -> None:
    """``*.print.*`` is handmatig werk: de build maakt er geen eigen plaatje van."""
    import build_scherm_svg as b

    assert b.is_print(Path("x/kleine-intocht-zo-wk-mg-hemelum.print.mscz.mvsa"))
    assert b.is_print(Path("x/a.PRINT.mscz"))
    assert not b.is_print(Path("x/kleine-intocht-hemelum.mvsa"))
    assert not b.is_print(Path("x/blueprint.mvsa"))


def test_wezen_worden_verwijderd(tmp_path: Path, monkeypatch) -> None:
    """Een plaatje zonder bron mag niet via de CI-cache op de site blijven."""
    monkeypatch.setattr(b, "UITVOER", tmp_path)
    houden = tmp_path / "catalogus" / "a" / "x.mvsa.eigen-notes.svg"
    wees = tmp_path / "catalogus" / "b" / "oud.mvsa.eigen-notes.svg"
    for p in (houden, wees):
        p.parent.mkdir(parents=True)
        p.write_text("<svg/>", encoding="utf-8")
    assert b.ruim_wezen_op({houden}) == 1
    assert houden.is_file() and not wees.exists()
