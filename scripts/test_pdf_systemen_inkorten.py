"""inkort_stroken: lege ruimte tussen VSA-regels inkorten."""

from __future__ import annotations

import pytest

from pdf_systemen import inkort_stroken


def test_gewone_afstand_blijft_en_lege_regel_wordt_ingekort():
    # paren op afstand 34, tussen de paren 68 (een lege regel)
    pos = [30.0, 64.0, 132.0, 166.0]
    stroken, weg = inkort_stroken(pos, 200.0, 0.5)
    assert weg == pytest.approx(17.0)  # (68-34) * 0.5
    assert sum(b - a for a, b in stroken) == pytest.approx(200.0 - 17.0)
    assert len(stroken) == 2


def test_behoud_volledig_verandert_niets():
    stroken, weg = inkort_stroken([30.0, 64.0, 132.0], 200.0, 1.0)
    assert weg == 0.0
    assert sum(b - a for a, b in stroken) == pytest.approx(200.0)


def test_behoud_nul_laat_alleen_de_gewone_afstand():
    stroken, weg = inkort_stroken([0.0, 34.0, 102.0, 136.0], 150.0, 0.0)
    assert weg == pytest.approx(34.0)
    # alleen lege ruimte midden tussen twee regels vervalt
    assert stroken[0][1] == pytest.approx(68.0 - 17.0)
    assert stroken[1][0] == pytest.approx(68.0 + 17.0)
