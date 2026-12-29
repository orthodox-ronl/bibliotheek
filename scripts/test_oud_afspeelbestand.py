from pathlib import Path

import oud_afspeelbestand as oud


def test_verwijder_haalt_oude_mxl_weg(tmp_path: Path) -> None:
    bron = tmp_path / "lied.mvsa"
    bron.write_text("x", encoding="utf-8")
    (tmp_path / "lied.mvsa.mxl").write_text("x", encoding="utf-8")
    (tmp_path / "lied.mvsa.translit.mxl").write_text("x", encoding="utf-8")
    (tmp_path / "lied.mvsa.from-ir.musicxml").write_text("x", encoding="utf-8")
    assert len(oud.bestanden(bron)) == 2
    oud.verwijder(bron, dry_run=True)
    assert len(oud.bestanden(bron)) == 2
    oud.verwijder(bron)
    assert oud.bestanden(bron) == []
    assert (tmp_path / "lied.mvsa.from-ir.musicxml").is_file()
