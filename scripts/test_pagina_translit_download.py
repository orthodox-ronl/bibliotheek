"""Regressie: pagina-download volgt de translit-knoppen, ook zonder lokale PDF's.

Op de gebouwde site staan blad-PDF's alleen op R2. De koppeling naar de
translit-PDF's mag daarom niet van lokale bestanden afhangen.
Contract: docs/specs/schermpartituur.md §1.
"""

from __future__ import annotations

import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PARTIALS = REPO / "layouts" / "partials"


class PaginaTranslitDownloadTests(unittest.TestCase):
    def test_score_registers_translit_directions(self) -> None:
        text = (PARTIALS / "bieb-score.html").read_text(encoding="utf-8")
        for stand in ("latn", "cyrl"):
            self.assertIn(f'.Store.Add "translitPdf" (slice "{stand}")', text)

    def test_score_registers_directions_of_own_notes_renderer(self) -> None:
        """Een stuk met alleen een .mvsa (geen .vsa-plaatje) heeft ook translit-PDF's."""
        text = (PARTIALS / "bieb-score.html").read_text(encoding="utf-8")
        self.assertIn('"beeld" "notes" "modus" $richting', text)
        self.assertIn('.Store.Add "translitPdf" (slice $richting)', text)

    def test_buttons_follow_page_content(self) -> None:
        """Een richting die niets doet, is een doorgestreepte knop (§2.2)."""
        text = (PARTIALS / "pagina-acties.html").read_text(encoding="utf-8")
        for stuk in ('data-translit-beschikbaar=', 'data-translit-nvt="latn"',
                     'data-translit-nvt="cyrl"', 'data-translit-nvt="geen"'):
            self.assertIn(stuk, text)

    def test_download_links_follow_page_content(self) -> None:
        text = (PARTIALS / "pagina-acties.html").read_text(encoding="utf-8")
        self.assertIn("if or $paginaPdfLatn $metLatn", text)
        self.assertIn("if or $paginaPdfCyrl $metCyrl", text)
        self.assertIn("if or $paginaPdfBeide (and $metLatn $metCyrl)", text)
        self.assertLess(
            text.index("$_ := .Content"), text.index('.Store.Get "translitPdf"')
        )


if __name__ == "__main__":
    unittest.main()
