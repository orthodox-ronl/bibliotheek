from __future__ import annotations

import zipfile
from pathlib import Path

import pytest

pytest.importorskip("vsa")

from build_inzet_melodie import (  # noqa: E402
    beginnoot,
    melodie_bron,
    pak_musicxml,
    partituur_bron,
)

VSA = "---\ndo: F4\nmode: major\n---\n\n[//:] Ik {zal_} [//:]\n"


def test_alleen_vsa_zonder_vier_stemmen(tmp_path: Path) -> None:
    bron = tmp_path / "stuk.vsa"
    bron.write_text(VSA, encoding="utf-8")
    assert melodie_bron(tmp_path) == bron
    # [//:] begint twee tonen boven do (F): A
    assert beginnoot(bron) == {
        "midi": 69, "noot": "A,0,4", "do": "F,0,4", "mode": "majeur",
    }


def test_geen_melodie_bij_vier_stemmen_of_andere_bron(tmp_path: Path) -> None:
    (tmp_path / "stuk.vsa").write_text(VSA, encoding="utf-8")
    ir = tmp_path / "stuk.vsa.mvsa.from-ir.musicxml"
    ir.write_text("<x/>", encoding="utf-8")
    assert melodie_bron(tmp_path) is None
    ir.unlink()
    (tmp_path / "stuk.mscz").write_bytes(b"")
    assert melodie_bron(tmp_path) is None


def test_partituur_xml_uit_mxl(tmp_path: Path) -> None:
    assert partituur_bron(tmp_path) is None
    mxl = tmp_path / "stuk.mscz.mxl"
    with zipfile.ZipFile(mxl, "w") as zf:
        zf.writestr(
            "META-INF/container.xml",
            '<container><rootfiles><rootfile full-path="score.xml"/></rootfiles></container>',
        )
        zf.writestr("score.xml", "<score-partwise/>")
    assert partituur_bron(tmp_path) == mxl
    assert pak_musicxml(mxl) == b"<score-partwise/>"
    (tmp_path / "a.from-ir.musicxml").write_text("<x/>", encoding="utf-8")
    assert partituur_bron(tmp_path) is None
