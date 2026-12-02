"""Unit tests voor product_kind.run_kind (geen MuseScore)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Sequence

import pytest

from input_paths import InputPathError
from product_kind import (
    KindFailure,
    ProductSlot,
    collect_failures,
    resolve_root,
    run_kind,
)
from product_regen import RegenPolicy


@dataclass
class FakeKind:
    id: str = "fake"
    label: str = "Fake-producten"
    source_noun: str = " bronnen"
    fix_cmd: str = r"scripts\fake-products.cmd"
    sources: list[Path] = field(default_factory=list)
    slots: dict[Path, list[ProductSlot]] = field(default_factory=dict)
    synced: list[tuple[Path, tuple[bool, ...]]] = field(default_factory=list)

    def collect(self, root: Path) -> list[Path]:
        if root.is_file():
            return [p for p in self.sources if p.resolve() == root.resolve()]
        return list(self.sources)

    def slots_for(self, source: Path, policy: RegenPolicy) -> list[ProductSlot]:
        return list(self.slots.get(source, []))

    def sync(self, source: Path, *, need: Sequence[bool], dry_run: bool) -> None:
        self.synced.append((source, tuple(need)))


def test_skip_when_file_has_no_sources(tmp_path: Path) -> None:
    other = tmp_path / "x.mvsa"
    other.write_text("x", encoding="utf-8")
    kind = FakeKind(sources=[])
    assert run_kind(kind, other, RegenPolicy(), dry_run=True) == 0
    assert kind.synced == []


def test_empty_dir_up_to_date(tmp_path: Path) -> None:
    kind = FakeKind(sources=[])
    assert run_kind(kind, tmp_path, RegenPolicy(), dry_run=True) == 0


def test_up_to_date_when_stamp_ok(tmp_path: Path) -> None:
    src = tmp_path / "a.vsa"
    src.write_text("a", encoding="utf-8")
    prod = tmp_path / "a.vsa.pdf"
    prod.write_bytes(b"%PDF")
    kind = FakeKind(
        sources=[src],
        slots={
            src: [
                ProductSlot(
                    path=prod, exists=True, stamp_ok=True, contract_ok=None
                )
            ]
        },
    )
    assert run_kind(kind, tmp_path, RegenPolicy(), dry_run=True) == 0
    assert kind.synced == []


def test_sync_when_missing(tmp_path: Path) -> None:
    src = tmp_path / "a.vsa"
    src.write_text("a", encoding="utf-8")
    prod = tmp_path / "a.vsa.pdf"
    kind = FakeKind(
        sources=[src],
        slots={
            src: [
                ProductSlot(
                    path=prod, exists=False, stamp_ok=False, contract_ok=None
                )
            ]
        },
    )
    assert run_kind(kind, tmp_path, RegenPolicy(), dry_run=True) == 0
    assert kind.synced == [(src, (True,))]


def test_musescore_gate_drops_ms_slots_ci(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setenv("CI", "true")
    src = tmp_path / "a.mscz"
    src.write_bytes(b"PK")
    pdf = tmp_path / "a.mscz.pdf"
    mxl = tmp_path / "a.mscz.mxl"
    kind = FakeKind(
        sources=[src],
        slots={
            src: [
                ProductSlot(
                    path=pdf,
                    exists=False,
                    stamp_ok=False,
                    needs_musescore=True,
                ),
                ProductSlot(
                    path=mxl,
                    exists=False,
                    stamp_ok=False,
                    needs_musescore=False,
                ),
            ]
        },
    )
    code = run_kind(
        kind,
        tmp_path,
        RegenPolicy(),
        dry_run=True,
        find_musescore=lambda: None,
    )
    assert code == 0
    assert kind.synced == [(src, (False, True))]


def test_musescore_gate_fails_locally_when_only_ms(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.delenv("CI", raising=False)
    src = tmp_path / "a.mscz"
    src.write_bytes(b"PK")
    pdf = tmp_path / "a.mscz.pdf"
    kind = FakeKind(
        sources=[src],
        slots={
            src: [
                ProductSlot(
                    path=pdf,
                    exists=False,
                    stamp_ok=False,
                    needs_musescore=True,
                )
            ]
        },
    )
    code = run_kind(
        kind,
        tmp_path,
        RegenPolicy(),
        dry_run=True,
        find_musescore=lambda: None,
    )
    assert code == 1
    assert kind.synced == []


def test_sync_failure_explained_and_collected(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import product_kind as pk

    monkeypatch.setattr(pk.time, "sleep", lambda _s: None)
    src = tmp_path / "a.mscz"
    src.write_bytes(b"PK")
    prod = tmp_path / "a.mscz.mxl"

    class BoomKind(FakeKind):
        calls: int = 0

        def sync(self, source, *, need, dry_run):  # noqa: ANN001
            self.calls += 1
            raise RuntimeError(
                "a.mscz: ERROR: [WinError 32] door een ander proces wordt gebruikt"
            )

    kind = BoomKind(
        id="mscz",
        sources=[src],
        slots={
            src: [
                ProductSlot(
                    path=prod, exists=False, stamp_ok=False, contract_ok=None
                )
            ]
        },
    )
    rows: list[KindFailure] = []
    with collect_failures(rows):
        code = run_kind(
            kind,
            tmp_path,
            RegenPolicy(),
            dry_run=True,
            yes=True,
            already_confirmed=True,
            repo_root=tmp_path,
        )
    assert code == 1
    assert len(rows) == 1
    assert "a.mscz" in rows[0].path.replace("\\", "/")
    assert rows[0].solution.startswith("Oplossing:")
    # Eerste poging + LOCK_RETRY_PASSES herhalingen.
    assert kind.calls == 1 + pk.LOCK_RETRY_PASSES


def test_lock_retry_then_ok(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import product_kind as pk

    monkeypatch.setattr(pk.time, "sleep", lambda _s: None)
    src = tmp_path / "a.mscz"
    src.write_bytes(b"PK")
    prod = tmp_path / "a.mscz.mxl"

    class FlakyKind(FakeKind):
        attempts: int = 0

        def sync(self, source, *, need, dry_run):  # noqa: ANN001
            self.attempts += 1
            if self.attempts == 1:
                raise RuntimeError(
                    "a.mscz: ERROR: [WinError 5] Toegang geweigerd: 'a.mscz'"
                )
            self.synced.append((source, tuple(need)))

    kind = FlakyKind(
        id="mscz",
        sources=[src],
        slots={
            src: [
                ProductSlot(
                    path=prod, exists=False, stamp_ok=False, contract_ok=None
                )
            ]
        },
    )
    rows: list[KindFailure] = []
    with collect_failures(rows):
        code = run_kind(
            kind,
            tmp_path,
            RegenPolicy(),
            dry_run=True,
            yes=True,
            already_confirmed=True,
            repo_root=tmp_path,
        )
    assert code == 0
    assert rows == []
    assert kind.attempts == 2
    assert kind.synced == [(src, (True,))]


def test_non_lock_failure_no_retry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import product_kind as pk

    sleeps: list[float] = []
    monkeypatch.setattr(pk.time, "sleep", lambda s: sleeps.append(s))
    src = tmp_path / "a.vsa"
    src.write_text("a", encoding="utf-8")
    prod = tmp_path / "a.vsa.svg"

    class BoomKind(FakeKind):
        calls: int = 0

        def sync(self, source, *, need, dry_run):  # noqa: ANN001
            self.calls += 1
            raise RuntimeError("parse error: onbekende toon")

    kind = BoomKind(
        id="vsa",
        sources=[src],
        slots={
            src: [
                ProductSlot(
                    path=prod, exists=False, stamp_ok=False, contract_ok=None
                )
            ]
        },
    )
    code = run_kind(
        kind,
        tmp_path,
        RegenPolicy(),
        dry_run=True,
        yes=True,
        already_confirmed=True,
        repo_root=tmp_path,
    )
    assert code == 1
    assert kind.calls == 1
    assert sleeps == []


def test_resolve_root_short_catalogus(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    leaf = (
        tmp_path
        / "content-source"
        / "catalogus"
        / "tweede-antifoon"
        / "hemelum"
    )
    leaf.mkdir(parents=True)
    (leaf / "x.vsa").write_text("x\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    got = resolve_root(Path("tweede-antifoon/hemelum"), repo_root=tmp_path)
    assert got == leaf.resolve()


def test_resolve_root_missing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    with pytest.raises(InputPathError, match="niet gevonden"):
        resolve_root(Path("geen-map"), repo_root=tmp_path)


def test_force_musescore_forceert_alleen_musescore_slots() -> None:
    from product_regen import RegenPolicy, need_regen

    pol = RegenPolicy(force_musescore=True)
    assert need_regen(pol, exists=True, stamp_ok=True, needs_musescore=True)
    assert not need_regen(pol, exists=True, stamp_ok=True, needs_musescore=False)
    assert need_regen(pol, exists=False, stamp_ok=True, needs_musescore=False)


def test_products_geeft_force_musescore_door() -> None:
    import inspect

    import products

    assert "--force-musescore" in inspect.getsource(products.main)


class TestCiMaaktMuseScore:
    def test_lokaal_slaat_mscz_en_mvsa_over_import_en_audio_niet(self) -> None:
        import ci_producten as cp
        from unittest import mock

        with mock.patch.dict("os.environ", {"CI": "", "BIEB_MUSESCORE_LOKAAL": ""}):
            assert cp.ci_maakt("mscz")
            assert cp.ci_maakt("mvsa")
            assert not cp.ci_maakt("audio")
            assert not cp.ci_maakt("import")
            assert not cp.ci_maakt("mvsa", force=True)
        with mock.patch.dict("os.environ", {"CI": "true"}):
            assert not cp.ci_maakt("mscz")
        with mock.patch.dict("os.environ", {"CI": "", "BIEB_MUSESCORE_LOKAAL": "1"}):
            assert not cp.ci_maakt("mscz")

    def test_splits_issues_alleen_ci_issues(self) -> None:
        import ci_producten as cp
        from unittest import mock
        from types import SimpleNamespace as NS

        iss = [NS(kind="stale_svg"), NS(kind="stale_mxl"), NS(kind="meta_stale")]
        with mock.patch.dict("os.environ", {"CI": ""}):
            blijft, wacht = cp.splits_issues("mvsa", iss)
            assert [i.kind for i in wacht] == ["stale_svg"]
            assert len(blijft) == 2
            blijft, wacht = cp.splits_issues("mscz", iss)
            assert len(wacht) == 3
        with mock.patch.dict("os.environ", {"CI": "true"}):
            blijft, wacht = cp.splits_issues("mscz", iss)
            assert (len(blijft), len(wacht)) == (3, 0)


class TestPdfDoorCi:
    def test_lokaal_door_ci_en_override(self) -> None:
        import ci_producten as cp
        from types import SimpleNamespace as NS
        from unittest import mock

        with mock.patch.dict("os.environ", {"CI": "", "BIEB_PDF_LOKAAL": ""}):
            assert cp.pdf_door_ci()
            iss = [NS(kind="missing_pdf"), NS(kind="stale_pdf"), NS(kind="grens_weergave")]
            blijft, wacht = cp.splits_issues("pdf", iss)
            assert [i.kind for i in blijft] == ["grens_weergave"]
            assert len(wacht) == 2
        with mock.patch.dict("os.environ", {"CI": "", "BIEB_PDF_LOKAAL": "1"}):
            assert not cp.pdf_door_ci()
        with mock.patch.dict("os.environ", {"CI": "true"}):
            assert not cp.pdf_door_ci()
