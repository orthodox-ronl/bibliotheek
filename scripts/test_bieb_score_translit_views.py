"""Regressie: hybride UV-translit-views (nls/ksl/beide).

Contract: docs/specs/schermpartituur.md (hybride uitvoeringsvorm).
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PARTIAL = REPO / "layouts" / "partials" / "bieb-score.html"


def _view_block(html: str, modus: str) -> str:
    if modus == "beide":
        m = re.search(
            r'data-translit-for-modus="beide"[^>]*>(.*?)</div>\s*'
            r'</div>\s*\{\{-\s*end\s*-\}\}\s*\{\{-\s*range \(slice \(dict "scherm" "noten"',
            html,
            flags=re.S,
        )
    else:
        nxt = "beide" if modus == "cyrl" else "cyrl"
        m = re.search(
            rf'data-translit-for-modus="{modus}"[^>]*>(.*?)</div>\s*'
            rf'<div data-translit-view="aan" data-translit-for-modus="{nxt}"',
            html,
            flags=re.S,
        )
    if not m:
        raise AssertionError(f"{modus} translit-view-blok niet gevonden")
    return m.group(1)


class HybridTranslitViewTests(unittest.TestCase):
    def test_ksl_view_uses_ksl_svg_even_when_nls_sibling_exists(self) -> None:
        html = PARTIAL.read_text(encoding="utf-8")
        block = _view_block(html, "cyrl")
        self.assertIn("$musicSvgsTranslitCyrl", block)
        self.assertNotRegex(
            block,
            r"and\s+\$musicSvgsTranslitCyrl\s+\(not\s+\$musicSvgsTranslitLatn\)",
            msg=(
                "Hybride UV: Nls→Кирл moet .translit-cyrl.svg tonen ook als "
                ".translit-latn.svg bestaat (schermpartituur § Translit)."
            ),
        )
        self.assertRegex(
            block,
            r"if and \$musicSvgsTranslitCyrl \$musicSvgs",
        )

    def test_beide_view_prefers_translit_beide_svg(self) -> None:
        html = PARTIAL.read_text(encoding="utf-8")
        block = _view_block(html, "beide")
        self.assertIn("$musicSvgsTranslitBeide", block)
        self.assertIn('"modus" "beide"', block)
        partial = (REPO / "layouts" / "partials" / "score-translit-svgs.html").read_text(
            encoding="utf-8"
        )
        self.assertIn(
            'slice ".translit.svg" ".translit-latn.svg" ".translit-cyrl.svg"',
            partial,
            msg="Beide knoppen: eerst .translit.svg, dan latn, dan cyrl",
        )

    def test_blad_zonder_translit_plaatje_blijft_zichtbaar(self) -> None:
        """Een handmatig .print.mscz.svg naast een .vsa.svg met translit verdwijnt niet."""
        html = PARTIAL.read_text(encoding="utf-8")
        for modus in ("latn", "cyrl", "beide"):
            self.assertIn(f'"svgs" $musicSvgs "modus" "{modus}"', html)
        partial = (REPO / "layouts" / "partials" / "score-translit-svgs.html").read_text(
            encoding="utf-8"
        )
        self.assertIn("$gekozen := .", partial)  # standaard: het kale plaatje zelf

    def test_noten_paneel_alleen_met_plaatje(self) -> None:
        """Geen leeg Noten-paneel (bv. handmatig print-blad): standaard-SVG blijft staan."""
        html = PARTIAL.read_text(encoding="utf-8")
        self.assertRegex(
            html,
            r'\{\{-\s*if \$kaal -\}\}\n<div class="score-scherm score-scherm--\{\{ \.scherm \}\}"',
        )
        self.assertNotIn("score-scherm-missing\">{{ .leeg }}", html)

    def test_translit_svg_not_classified_as_nls(self) -> None:
        """``.translit.svg`` mag niet in de nls-lijst belanden (HasSuffix-val)."""
        html = PARTIAL.read_text(encoding="utf-8")
        self.assertNotRegex(
            html,
            r"translit-latn\.svg\"\)\s+\(strings\.HasSuffix \$n \"\.translit\.svg\"\)",
        )
        self.assertIn("$musicSvgsTranslitBeide", html)
        self.assertIn('HasSuffix $n ".translit.svg"', html)


if __name__ == "__main__":
    unittest.main()
