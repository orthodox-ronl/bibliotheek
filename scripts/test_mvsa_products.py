"""Tests voor mvsa-products collect/stamp (zonder MuseScore)."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import product_meta as pm
import sync_mvsa_products as sync


class CollectTests(unittest.TestCase):
    def test_skips_import_sibling(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            canon = root / "lied.mvsa"
            imp = root / "lied.mscz.mvsa"
            canon.write_text("L: a\n", encoding="utf-8")
            imp.write_text("L: a\n", encoding="utf-8")
            found = sync.collect_mvsa(root)
            self.assertEqual(found, [canon])

    def test_product_names(self) -> None:
        mvsa = Path("a/b/lied.mvsa")
        self.assertEqual(sync.product_mxl_for_mvsa(mvsa).name, "lied.mvsa.mxl")
        self.assertEqual(sync.product_pdf_for_mvsa(mvsa).name, "lied.mvsa.pdf")
        self.assertEqual(
            sync.product_from_ir_musicxml_for_mvsa(mvsa).name,
            "lied.mvsa.from-ir.musicxml",
        )


class SyncCallsToolingProductsTests(unittest.TestCase):
    def test_sync_one_mxl_en_from_ir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mvsa = root / "lied.mvsa"
            mvsa.write_text("L: a\nS: a\nA: a\nT: a\nB: a\n", encoding="utf-8")
            mxl = sync.product_mxl_for_mvsa(mvsa)
            from_ir = sync.product_from_ir_musicxml_for_mvsa(mvsa)
            calls: list[str] = []

            def fake_mxl(path: Path) -> None:
                calls.append("mxl")
                mxl.write_bytes(b"PK\x03\x04fake")

            def fake_ir(path: Path) -> None:
                calls.append("ir")
                from_ir.write_text(
                    '<?xml version="1.0"?>\n<score-partwise/>\n',
                    encoding="utf-8",
                )

            with (
                mock.patch.object(sync, "REPO_ROOT", root),
                mock.patch.object(sync, "_run_mvsa_mxl", side_effect=fake_mxl),
                mock.patch.object(sync, "_run_mvsa_from_ir", side_effect=fake_ir),
                mock.patch.object(sync, "write_products_meta") as write_meta,
                mock.patch.object(sync, "sync_translit_mxl") as sync_translit_mxl,
            ):
                sync.sync_one(
                    mvsa,
                    need_mxl=True,
                    need_pdf=False,
                    need_from_ir=True,
                    dry_run=False,
                )

            self.assertEqual(calls, ["mxl", "ir"])
            write_meta.assert_called_once_with(
                mvsa,
                {"mxl": mxl, "from-ir": from_ir},
                merge=True,
            )
            sync_translit_mxl.assert_called_once_with(mvsa, dry_run=False, force=True)



class StampOkTests(unittest.TestCase):
    def test_stale_without_products(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mvsa = Path(tmp) / "x.mvsa"
            mvsa.write_text("L: a\n", encoding="utf-8")
            need_mxl, need_from = sync.is_stale(mvsa)
            self.assertTrue(need_mxl)
            self.assertTrue(need_from)

    def test_ok_with_stamps(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mvsa = Path(tmp) / "x.mvsa"
            mvsa.write_text("L: a\n", encoding="utf-8")
            digest = pm.source_sha256(mvsa)
            with mock.patch.object(sync, "_stamp_ok_mxl", return_value=True), mock.patch.object(
                sync, "_stamp_ok_from_ir", return_value=True
            ):
                need_mxl, need_from = sync.is_stale(mvsa)
            self.assertFalse(need_mxl)
            self.assertFalse(need_from)
            self.assertTrue(digest)



    def test_from_ir_stamp_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mxl = Path(tmp) / "x.mvsa.from-ir.musicxml"
            mxl.write_text(
                '<?xml version="1.0"?>\n<score-partwise/>\n',
                encoding="utf-8",
            )
            pm.stamp_from_ir_musicxml(
                mxl,
                source_hash="abc123",
                source_kind=pm.SOURCE_KIND_MVSA,
                generated_at="2026-01-01T00:00:00+00:00",
                generator=pm.GENERATOR_MVSA,
            )
            self.assertTrue(sync._stamp_ok_from_ir(mxl, "abc123"))
            self.assertFalse(sync._stamp_ok_from_ir(mxl, "other"))

    def test_sectie_ir_gets_bibliotheek_stamp(self) -> None:
        """Na sectie score-ir: from-ir moet gestempeld zijn."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            content = root / "content-source"
            leaf = content / "catalogus" / "z" / "v" / "u"
            leaf.mkdir(parents=True)
            mvsa = leaf / "lied.mvsa"
            mvsa.write_text("@sectie a\nL: x |\nS: do |\n", encoding="utf-8")
            (content / "koormappen").mkdir(parents=True)
            (content / "koormappen" / "blad.md").write_text(
                '{{< bieb id="z/v/u@a" >}}\n',
                encoding="utf-8",
            )
            digest = pm.source_sha256(mvsa)
            from_ir = leaf / "lied.mvsa@a.from-ir.musicxml"

            def fake_ir(path: Path, section: str) -> None:
                self.assertEqual(section, "a")
                from_ir.write_text(
                    '<?xml version="1.0"?>\n<score-partwise/>\n',
                    encoding="utf-8",
                )

            with (
                mock.patch.object(sync, "REPO_ROOT", root),
                mock.patch.object(
                    sync, "_run_mvsa_score_ir_section", side_effect=fake_ir
                ),
            ):
                n = sync.sync_referenced_sectie_products(
                    content / "catalogus", dry_run=False
                )
            self.assertGreaterEqual(n, 1)
            self.assertTrue(sync._stamp_ok_from_ir(from_ir, digest))

    def test_sectie_ir_restores_whole_piece_meta(self) -> None:
        """Sectie-export mag meta from-ir niet op @sectie laten staan."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            content = root / "content-source"
            leaf = content / "catalogus" / "z" / "v" / "u"
            leaf.mkdir(parents=True)
            mvsa = leaf / "lied.mvsa"
            mvsa.write_text("@sectie a\nL: x |\nS: do |\n", encoding="utf-8")
            (content / "koormappen").mkdir(parents=True)
            (content / "koormappen" / "blad.md").write_text(
                '{{< bieb id="z/v/u@a" >}}\n',
                encoding="utf-8",
            )
            whole_from = sync.product_from_ir_musicxml_for_mvsa(mvsa)
            whole_from.write_text(
                '<?xml version="1.0"?>\n<score-partwise id="whole"/>\n',
                encoding="utf-8",
            )
            # Meta alsof tooling die al naar @sectie wees.
            sync.write_products_meta(
                mvsa,
                {
                    "from-ir": leaf / "lied.mvsa@a.from-ir.musicxml",
                },
                merge=False,
            )

            def fake_ir(path: Path, section: str) -> None:
                (leaf / f"lied.mvsa@{section}.from-ir.musicxml").write_text(
                    '<?xml version="1.0"?>\n<score-partwise/>\n',
                    encoding="utf-8",
                )
                sync.write_products_meta(
                    mvsa,
                    {
                        "from-ir": leaf / f"lied.mvsa@{section}.from-ir.musicxml",
                    },
                    merge=True,
                )

            with (
                mock.patch.object(sync, "REPO_ROOT", root),
                mock.patch.object(
                    sync, "_run_mvsa_score_ir_section", side_effect=fake_ir
                ),
            ):
                sync.sync_referenced_sectie_products(
                    content / "catalogus", dry_run=False
                )

            meta = json.loads(
                (leaf / "lied.mvsa.products-meta.json").read_text(encoding="utf-8")
            )
            self.assertNotIn("score-ir", meta["products"])
            self.assertEqual(meta["products"]["from-ir"]["file"], whole_from.name)

    def test_sectie_sync_blijft_binnen_map_en_herschrijft_niets(self) -> None:
        """Buiten de opgegeven map niets doen; zonder export meta niet aanraken."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            content = root / "content-source"
            leaf = content / "catalogus" / "z" / "v" / "u"
            anders = content / "catalogus" / "tropaar" / "x"
            leaf.mkdir(parents=True)
            anders.mkdir(parents=True)
            (leaf / "lied.mvsa").write_text("@sectie a\n", encoding="utf-8")
            (content / "koormappen").mkdir(parents=True)
            (content / "koormappen" / "blad.md").write_text(
                '{{< bieb id="z/v/u@a" >}}\n', encoding="utf-8"
            )
            with (
                mock.patch.object(sync, "REPO_ROOT", root),
                mock.patch.object(sync, "_restore_whole_piece_ir_meta") as ir,
            ):
                self.assertEqual(
                    sync.sync_referenced_sectie_products(anders, dry_run=False), 0
                )
                # Wel in bereik, maar alles al vers: niets schrijven.
                with (
                    mock.patch.object(sync, "_stamp_ok_from_ir", return_value=True),
                ):
                    for scope in (leaf, leaf / "lied.mvsa", content / "catalogus"):
                        self.assertEqual(
                            sync.sync_referenced_sectie_products(scope), 0
                        )
            ir.assert_not_called()


if __name__ == "__main__":
    unittest.main()
