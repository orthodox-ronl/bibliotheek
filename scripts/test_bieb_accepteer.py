"""Tests voor bieb_accepteer (classificatie + dry-run + interactieve prompts)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import bieb_accepteer as ba
from catalogus_root import CATALOGUS_ROOT, stem


class ClassifyTests(unittest.TestCase):
    def test_print_vs_partituur(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            basispartituur = root / "x.mscz"
            basispartituur.write_bytes(b"PK")
            print_mscz = root / "x.print.mscz"
            print_mscz.write_bytes(b"PK")
            vsa = root / "x.vsa"
            vsa.write_text("t\n", encoding="utf-8")
            self.assertEqual(ba.classify_source(basispartituur), "partituur_mscz")
            self.assertEqual(ba.classify_source(print_mscz), "print_mscz")
            self.assertEqual(ba.classify_source(vsa), "vsa")

    def test_kale_mscz_geweigerd_zonder_manueel(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mscz = Path(tmp) / "x.mscz"
            mscz.write_bytes(b"PK")
            fouten = ba.early_validate_sources([mscz], skip_vsa_validate=True)
            self.assertEqual(len(fouten), 1)
            self.assertIn("import-mvsa", fouten[0])
            self.assertEqual(
                ba.early_validate_sources(
                    [mscz], skip_vsa_validate=True, manueel=True
                ),
                [],
            )

    def test_tekstblad_md(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "x.tekstblad.md"
            md.write_text("# hi\n", encoding="utf-8")
            plain = Path(tmp) / "x.md"
            plain.write_text("# hi\n", encoding="utf-8")
            self.assertEqual(ba.classify_source(md), "tekstblad")
            self.assertTrue(ba.classify_source(plain).startswith("refuse:"))
            ident = "eniggeboren-zoon/default/hemelum"
            self.assertEqual(
                ba.target_name("tekstblad", ident, with_vsa=False),
                f"{stem(ident)}.tekstblad.md",
            )
            self.assertEqual(
                ba.target_name("pdf", ident, with_vsa=False, with_mscz=True),
                f"{stem(ident)}.mscz.pdf",
            )
            self.assertEqual(
                ba.target_name("mxl", ident, with_vsa=False, with_mscz=True),
                f"{stem(ident)}.mscz.mxl",
            )

    def test_refuse_capella(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cap = Path(tmp) / "ruw.capx"
            cap.write_bytes(b"x")
            kind = ba.classify_source(cap)
            self.assertTrue(kind.startswith("refuse:"))

    def test_target_names(self) -> None:
        ident = "eniggeboren-zoon/default/hemelum"
        self.assertEqual(
            ba.target_name("partituur_mscz", ident, with_vsa=False),
            f"{stem(ident)}.mscz",
        )
        self.assertEqual(
            ba.target_name("mxl", ident, with_vsa=True),
            f"{stem(ident)}.vsa.mxl",
        )


class AcceptDryRunTests(unittest.TestCase):
    def test_dry_run_stub_ok(self) -> None:
        code = ba.accept(
            "zz-test-accepteer/default/hemelum",
            [],
            title="Test",
            status="voorzien",
            stub=True,
            move=False,
            force=False,
            dry_run=True,
            skip_vsa_validate=True,
            manueel=False,
        )
        self.assertEqual(code, 0)
        leaf = CATALOGUS_ROOT / "zz-test-accepteer" / "default" / "hemelum"
        self.assertFalse(leaf.exists())

    def test_refuse_bare_mxl(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mxl = Path(tmp) / "alleen.mxl"
            mxl.write_bytes(b"PK")
            code = ba.accept(
                "zz-test-accepteer/default/hemelum",
                [mxl],
                title=None,
                status=None,
                stub=False,
                move=False,
                force=False,
                dry_run=True,
                skip_vsa_validate=True,
                manueel=False,
            )
            self.assertEqual(code, 1)


class PromptTests(unittest.TestCase):
    def test_resolve_ident_from_cli(self) -> None:
        self.assertEqual(
            ba.resolve_ident("eniggeboren-zoon/default/hemelum"),
            "eniggeboren-zoon/default/hemelum",
        )

    def test_resolve_ident_asks_after_question_mark(self) -> None:
        answers = iter(["eniggeboren-zoon/default/hemelum"])
        with patch("bieb_accepteer.prompt_line", side_effect=lambda _m: next(answers)):
            self.assertEqual(
                ba.resolve_ident("?"),
                "eniggeboren-zoon/default/hemelum",
            )

    def test_resolve_ident_rejects_then_accepts(self) -> None:
        answers = iter(["niet-geldig", "eniggeboren-zoon/default/hemelum"])
        with patch("bieb_accepteer.prompt_line", side_effect=lambda _m: next(answers)):
            self.assertEqual(
                ba.resolve_ident(None),
                "eniggeboren-zoon/default/hemelum",
            )

    def test_resolve_bestand_stub(self) -> None:
        answers = iter(["stub"])
        with patch("bieb_accepteer.prompt_line", side_effect=lambda _m: next(answers)):
            got = ba.resolve_bestanden_en_stub([], stub=False)
        self.assertEqual(got, ([], True))

    def test_resolve_bestand_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            mscz = Path(tmp) / "x.mscz"
            mscz.write_bytes(b"PK")
            answers = iter([str(mscz), ""])
            with patch(
                "bieb_accepteer.prompt_line",
                side_effect=lambda _m: next(answers),
            ):
                got = ba.resolve_bestanden_en_stub([], stub=False)
            self.assertIsNotNone(got)
            assert got is not None
            paths, stub = got
            self.assertFalse(stub)
            self.assertEqual(len(paths), 1)
            self.assertEqual(paths[0].resolve(), mscz.resolve())

    def test_main_interactive_stub_dry_run(self) -> None:
        # Bestand eerst (stub), daarna id.
        answers = iter(
            [
                "stub",
                "zz-test-accepteer/default/hemelum",
            ]
        )
        with patch("bieb_accepteer.prompt_line", side_effect=lambda _m: next(answers)):
            code = ba.main(["--dry-run"])
        self.assertEqual(code, 0)

    def test_default_title_and_link(self) -> None:
        ident = "kondak/johannes-de-theoloog-toon-2/liturgikon"
        self.assertEqual(
            ba.default_title(ident),
            "Kondak Johannes De Theoloog Toon 2 (Liturgikon)",
        )
        self.assertEqual(ba.default_link_title(ident), "Liturgikon")

    def test_id_from_stem_known(self) -> None:
        from catalogus_root import id_from_publication_stem

        self.assertEqual(
            id_from_publication_stem(
                "kondak-johannes-de-theoloog-toon-2-liturgikon"
            ),
            "kondak/johannes-de-theoloog-toon-2/liturgikon",
        )

    def test_stem_mismatch_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vsa = Path(tmp) / "verkeerde-naam-hemelum.vsa"
            vsa.write_text("---\nsoort: tropaar\n---\n[/:] a [:]\n", encoding="utf-8")
            code = ba.accept(
                "tropaar/johannes-de-theoloog-toon-2/liturgikon",
                [vsa],
                title=None,
                status=None,
                stub=False,
                move=False,
                force=False,
                dry_run=True,
                skip_vsa_validate=True,
                manueel=False,
            )
            self.assertEqual(code, 1)

    def test_cli_file_first_normalizes(self) -> None:
        ident, files = ba._normalize_cli_positionals(
            "kondak-x-liturgikon.vsa",
            [],
        )
        self.assertIsNone(ident)
        self.assertEqual(len(files), 1)

    def test_expand_source_jobs_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a = root / "a-default-hemelum.vsa"
            b = root / "sub" / "b-default-hemelum.mvsa"
            b.parent.mkdir()
            a.write_text("t\n", encoding="utf-8")
            b.write_text("t\n", encoding="utf-8")
            (root / "readme.md").write_text("# x\n", encoding="utf-8")
            jobs = ba.expand_source_jobs([root])
            self.assertEqual(len(jobs), 2)
            flat = {p.name for job in jobs for p in job}
            self.assertEqual(flat, {a.name, b.name})


if __name__ == "__main__":
    unittest.main()
