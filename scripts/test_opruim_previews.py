"""Proef opruim_previews.py op een echte, tijdelijke git-repository."""

from __future__ import annotations

from pathlib import Path

import opruim_previews as op


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_alleen_proefsites_van_afgeronde_takken_verdwijnen(
    tmp_path: Path, monkeypatch
) -> None:
    remote = tmp_path / "remote.git"
    work = tmp_path / "work"
    work.mkdir()
    monkeypatch.chdir(work)
    for var in ("GIT_AUTHOR_NAME", "GIT_COMMITTER_NAME"):
        monkeypatch.setenv(var, "test")
    for var in ("GIT_AUTHOR_EMAIL", "GIT_COMMITTER_EMAIL"):
        monkeypatch.setenv(var, "test@example.org")
    op.git("init", "-q", "--bare", str(remote))
    op.git("init", "-q")
    op.git("remote", "add", "origin", str(remote))
    _write(work, "catalogus/index.html", "echt")
    _write(work, "preview/index.html", "preview")
    _write(work, "oud/.branch-preview", "fix/oud\n")
    _write(work, "bezig/.branch-preview", "feat/bezig\n")
    _write(work, "klaar/.branch-preview", "feat/klaar\n")
    _write(work, "net-begonnen/.branch-preview", "feat/net-begonnen\n")
    _write(work, "pdf-op-github/index.html", "oud, zonder merkteken")
    op.git("add", "-A")
    op.git("commit", "-q", "-m", "pages")
    op.git("push", "-q", "origin", "HEAD:refs/heads/gh-pages")
    # klaar en pdf-op-github zitten in development; bezig heeft eigen werk.
    op.git("push", "-q", "origin", "HEAD:refs/heads/feat/klaar")
    op.git("push", "-q", "origin", "HEAD:refs/heads/pdf-op-github")
    op.git("commit", "-q", "--allow-empty", "-m", "verder")
    op.git("push", "-q", "origin", "HEAD:refs/heads/development")
    op.git("push", "-q", "origin", "HEAD:refs/heads/feat/net-begonnen")
    op.git("commit", "-q", "--allow-empty", "-m", "eigen werk")
    op.git("push", "-q", "origin", "HEAD:refs/heads/feat/bezig")

    assert op.main([]) == 0

    op.git("fetch", "-q", "origin", "gh-pages")
    names = op.git("ls-tree", "--name-only", "FETCH_HEAD").split()
    assert names == ["bezig", "catalogus", "net-begonnen", "preview"]
