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
