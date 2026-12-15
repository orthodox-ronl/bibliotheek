"""Een wijziging in elk deel van de muziekrenderer maakt de blad-PDF verouderd."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pdf_eigen  # noqa: E402


def test_alle_renderer_modules_tellen_mee() -> None:
    eigen_svg = pytest.importorskip("vsa.eigen_svg")
    pakket = Path(eigen_svg.__file__).parent
    namen = {p.name for p in pdf_eigen.renderer_bestanden()}
    assert {p.name for p in pakket.glob("eigen_*.py")} <= namen
    assert "bravura_glyphs.py" in namen
