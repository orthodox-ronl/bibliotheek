"""``serve`` overleeft een Hugo-crash, en de fingerprints geven weinig onrust."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import fingerprint_coria_mxl as fp  # noqa: E402


def test_serve_start_opnieuw_na_hugo_crash() -> None:
    serve = (ROOT / "scripts" / "serve.cmd").read_text(encoding="utf-8")
    assert "\n:server\n" in serve
    assert 'if not "%RC%"=="2" exit /b %RC%' in serve
    assert "goto server" in serve


def test_fingerprints_laten_ongewijzigde_bestanden_staan(
    tmp_path: Path, monkeypatch
) -> None:
    content = tmp_path / "content-source" / "catalogus"
    content.mkdir(parents=True)
    (content / "a.musicxml").write_text("<a/>", encoding="utf-8")
    dest = tmp_path / "static" / "mxl" / "c"
    monkeypatch.setattr(fp, "CONTENT_SOURCE", content.parent)
    monkeypatch.setattr(fp, "PROEF_CONTENT", tmp_path / "geen")
    monkeypatch.setattr(fp, "SOURCE_TREES", ())
    monkeypatch.setattr(fp, "DEST_ROOT", dest)
    monkeypatch.setattr(fp, "DATA_FILE", tmp_path / "coria-fp.json")
    monkeypatch.setattr(fp, "write_public_base", lambda: "x")

    assert fp.main() == 0
    eerste = next(dest.iterdir())
    tijd = eerste.stat().st_mtime_ns
    (dest / "oud.musicxml").write_text("<oud/>", encoding="utf-8")

    assert fp.main() == 0
    assert [p.name for p in dest.iterdir()] == [eerste.name]
    assert eerste.stat().st_mtime_ns == tijd
