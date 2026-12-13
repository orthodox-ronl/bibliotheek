"""Unit tests voor translit-SVG productnamen en moduskeuze."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest import mock

import translit_svg_products as tsp


class NamingTests(unittest.TestCase):
    def test_product_names(self) -> None:
        vsa = Path("a/lied.vsa")
        self.assertEqual(
            tsp.product_translit_svg(vsa, "latn").name,
            "lied.vsa.translit-latn.svg",
        )
        self.assertEqual(
            tsp.product_translit_svg(vsa, "cyrl").name,
            "lied.vsa.translit-cyrl.svg",
        )
        self.assertEqual(
            tsp.product_translit_svg(vsa, "both").name,
            "lied.vsa.translit.svg",
        )
        self.assertEqual(
            tsp.product_translit_svg(vsa, "beide").name,
            "lied.vsa.translit.svg",
        )
        mvsa = Path("b/score.mvsa")
        self.assertEqual(
            tsp.product_translit_svg(mvsa, "latn").name,
            "score.mvsa.translit-latn.svg",
        )

    def test_meta_keys(self) -> None:
        self.assertEqual(tsp.meta_key_for_modus("latn"), "svg-translit-latn")
        self.assertEqual(tsp.meta_key_for_modus("cyrl"), "svg-translit-cyrl")
        self.assertEqual(tsp.meta_key_for_modus("both"), "svg-translit-beide")


class SourceTests(unittest.TestCase):
    MVSA = (
        '@title "t"\n@do F4\n@mode major\n'
        "L: Гос-по_-ди_ ||\nS: a - - ||\nA: f - - ||\n"
        "T: c - - ||\nB: f - - ||\n"
    )

    def test_voice_lines_do_not_make_hybrid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "lied.mvsa"
            source.write_text(self.MVSA, encoding="utf-8")
            self.assertEqual(tsp.translit_modi_for_source(source), ("latn",))

    def test_obsolete_siblings_are_removed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "lied.mvsa"
            source.write_text(self.MVSA, encoding="utf-8")
            names = [
                "lied.mvsa.translit-latn.svg",
                "lied.mvsa.translit-cyrl.svg",
                "lied.mvsa.translit.svg",
                "lied.mvsa@deel.translit-cyrl.svg",
                "lied.mvsa.translit.mxl",
            ]
            for name in names:
                (Path(tmp) / name).write_text("x", encoding="utf-8")
            tsp.remove_obsolete_translit(source)
            self.assertEqual(
                sorted(p.name for p in Path(tmp).glob("*translit*")),
                ["lied.mvsa.translit-latn.svg", "lied.mvsa.translit.mxl"],
            )


class ModiTests(unittest.TestCase):
    def test_pure_latin_needs_ksl(self) -> None:
        self.assertEqual(tsp.translit_modi_for_text("Amen Heer."), ("cyrl",))

    def test_pure_cyrillic_needs_nls(self) -> None:
        self.assertEqual(tsp.translit_modi_for_text("Аминь Господи."), ("latn",))

    def test_hybrid_needs_nls_ksl_and_both(self) -> None:
        self.assertEqual(
            tsp.translit_modi_for_text("Amen и Аминь"),
            ("latn", "cyrl", "both"),
        )

    def test_empty_or_digits_only(self) -> None:
        self.assertEqual(tsp.translit_modi_for_text(""), ())
        self.assertEqual(tsp.translit_modi_for_text("123"), ())


class PagePdfNamingTests(unittest.TestCase):
    def test_pagina_translit_pdf_path(self) -> None:
        md = Path("content-source/catalogus/x/index.md")
        self.assertEqual(
            tsp.pagina_translit_pdf_path(md, "latn").name,
            "index.md.translit-latn.pdf",
        )
        self.assertEqual(
            tsp.pagina_translit_pdf_path(md, "cyrl").name,
            "index.md.translit-cyrl.pdf",
        )
        self.assertEqual(
            tsp.pagina_translit_pdf_path(md, "beide").name,
            "index.md.translit-beide.pdf",
        )

    def test_page_translit_modi_union(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            nl = root / "nl.vsa"
            ksl = root / "ksl.vsa"
            nl.write_text("[:] Amen. [:]\n", encoding="utf-8")
            ksl.write_text("[:] Аминь. [:]\n", encoding="utf-8")
            self.assertEqual(tsp.page_translit_modi([nl]), ("cyrl",))
            self.assertEqual(tsp.page_translit_modi([ksl]), ("latn",))
            self.assertEqual(tsp.page_translit_modi([nl, ksl]), ("latn", "cyrl"))
            self.assertFalse(tsp.page_needs_beide_pdf([nl]))
            self.assertFalse(tsp.page_needs_beide_pdf([ksl]))
            self.assertTrue(tsp.page_needs_beide_pdf([nl, ksl]))
            self.assertEqual(tsp.beide_modus_for_source(nl), "cyrl")
            self.assertEqual(tsp.beide_modus_for_source(ksl), "latn")
            hybrid = root / "hybride.mvsa"
            hybrid.write_text("L: Amen и Аминь ||\nS: a - - - ||\n", encoding="utf-8")
            self.assertEqual(
                tsp.translit_modi_for_source(hybrid),
                ("latn", "cyrl", "both"),
            )
            self.assertEqual(tsp.beide_modus_for_source(hybrid), "both")
            self.assertTrue(tsp.page_needs_beide_pdf([hybrid]))
            mscz = root / "x.mscz"
            mscz.write_bytes(b"PK")
            self.assertEqual(tsp.page_translit_modi([mscz]), ())


class TranslitMxlNamingTests(unittest.TestCase):
    def test_product_translit_mxl_name(self) -> None:
        mvsa = Path("a/lied.mvsa")
        self.assertEqual(
            tsp.product_translit_mxl(mvsa).name, "lied.mvsa.translit.mxl"
        )

    def test_expects_only_mvsa_with_script(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mvsa = root / "nl.mvsa"
            mvsa.write_text("L: Amen ||\nS: a - ||\n", encoding="utf-8")
            self.assertTrue(tsp.expects_translit_mxl(mvsa))
            vsa = root / "x.vsa"
            vsa.write_text("[:] Amen. [:]\n", encoding="utf-8")
            self.assertFalse(tsp.expects_translit_mxl(vsa))


class SyncTranslitMxlTests(unittest.TestCase):
    def test_sync_exports_and_merges_meta(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mvsa = root / "lied.mvsa"
            mvsa.write_text("L: Amen ||\nS: a - ||\n", encoding="utf-8")
            dest = tsp.product_translit_mxl(mvsa)

            def fake_export(source: Path) -> Path:
                self.assertEqual(source, mvsa)
                dest.write_bytes(b"PK\x03\x04fake")
                return dest

            with (
                mock.patch.object(tsp, "REPO_ROOT", root),
                mock.patch.object(
                    tsp, "export_one_translit_mxl", side_effect=fake_export
                ),
                mock.patch.object(tsp, "_stamp_translit_mxl_file"),
                mock.patch.object(tsp, "write_products_meta") as write_meta,
            ):
                out = tsp.sync_translit_mxl(mvsa, dry_run=False, force=True)

            self.assertEqual(out, {"mxl-translit": dest})
            write_meta.assert_called_once_with(
                mvsa, {"mxl-translit": dest}, merge=True
            )


class SyncTranslitTests(unittest.TestCase):
    def test_sync_exports_and_merges_meta(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            vsa = root / "lied.vsa"
            vsa.write_text("[:] Amen. [:]\n", encoding="utf-8")
            dest = tsp.product_translit_svg(vsa, "cyrl")

            def fake_export(source: Path, modus: str) -> Path:
                self.assertEqual(source, vsa)
                self.assertEqual(modus, "cyrl")
                dest.write_text(
                    '<?xml version="1.0"?>\n<svg xmlns="http://www.w3.org/2000/svg"/>\n',
                    encoding="utf-8",
                )
                return dest

            with (
                mock.patch.object(tsp, "REPO_ROOT", root),
                mock.patch.object(
                    tsp, "export_one_translit_svg", side_effect=fake_export
                ),
                mock.patch.object(tsp, "write_products_meta") as write_meta,
            ):
                out = tsp.sync_translit_svgs(vsa, dry_run=False, force=True)

            self.assertEqual(out, {"svg-translit-cyrl": dest})
            write_meta.assert_called_once_with(
                vsa, {"svg-translit-cyrl": dest}, merge=True
            )
            self.assertTrue(dest.is_file())


if __name__ == "__main__":
    unittest.main()


def test_sync_translit_mxl_vult_alleen_meta_aan_als_bestand_vers_is(tmp_path, monkeypatch) -> None:
    """Vers translit-mxl zonder meta-sleutel: meta bijwerken, niets opnieuw exporteren."""
    import street_meta

    bron = tmp_path / "lied.mvsa"
    bron.write_text("L: a\n", encoding="utf-8")
    dest = tsp.product_translit_mxl(bron)
    dest.write_bytes(b"PK")
    geschreven: list[dict] = []
    monkeypatch.setattr(tsp, "expects_translit_mxl", lambda s: True)
    monkeypatch.setattr(tsp, "_stamp_ok_translit_mxl", lambda p, d: True)
    monkeypatch.setattr(
        street_meta, "meta_status", lambda *a, **k: ("missing", "mxl-translit ontbreekt")
    )
    monkeypatch.setattr(
        tsp, "write_products_meta", lambda b, products, **k: geschreven.append(products)
    )
    monkeypatch.setattr(
        tsp, "export_one_translit_mxl", lambda s: (_ for _ in ()).throw(AssertionError("export"))
    )

    tsp.sync_translit_mxl(bron)

    assert geschreven == [{tsp.META_KEY_MXL: dest}]
