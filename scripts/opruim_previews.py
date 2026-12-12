"""Verwijder op gh-pages de proefsites van takken die klaar zijn.

Klaar = de tak bestaat niet meer, of alles van de tak zit al in
``development``. Een tak die precies gelijk staat aan ``development`` blijft
staan (net begonnen, nog in gebruik).

Alleen voor CI (``.github/workflows/pages.yml``, na een publicatie van
``development``). Een map in de wortel van gh-pages telt alleen als
proefsite wanneer die map het bestand ``.branch-preview`` bevat. Dat bestand
noemt de tak. Mappen zonder dat bestand blijven altijd staan (behalve de drie
oude proefsites in ``ZONDER_MERKTEKEN``), dus de echte site en ``preview/``
worden nooit geraakt.
"""

from __future__ import annotations

import argparse
import subprocess
from vangnet_hulp import meld_fout

MARKER = ".branch-preview"

# Proefsites van vóór het merkteken: map -> tak.
ZONDER_MERKTEKEN = {
    "fix-sectie-sync-root": "fix-sectie-sync-root",
    "pdf-op-github": "pdf-op-github",
    "preview-melding-uitlijnen": "preview-melding-uitlijnen",
}


def git(*args: str, stdin: str | None = None) -> str:
    return subprocess.run(
        ["git", *args],
        input=stdin,
        check=True,
        capture_output=True,
        encoding="utf-8",
    ).stdout


def live_branches(remote: str) -> dict[str, str]:
    """``{tak: commit}`` van alle takken op ``remote``."""
    out = git("ls-remote", "--heads", remote)
    heads = {}
    for line in out.splitlines():
        sha, ref = line.split("\t", 1)
        heads[ref.removeprefix("refs/heads/")] = sha
    return heads


def is_merged(sha: str, development: str) -> bool:
    """Zit ``sha`` al in ``development``? Bij twijfel: nee."""
    if sha == development:
        return False
    result = subprocess.run(
        ["git", "merge-base", "--is-ancestor", sha, development],
        capture_output=True,
    )
    return result.returncode == 0


def stale_previews(commit: str, heads: dict[str, str]) -> dict[str, str]:
    """``{map: tak}`` voor proefsites waarvan de tak weg of gemerged is."""
    stale: dict[str, str] = {}
    development = heads["development"]
    for line in git("ls-tree", commit).splitlines():
        meta, name = line.split("\t", 1)
        if meta.split()[1] != "tree":
            continue
        if git("ls-tree", commit, f"{name}/{MARKER}").strip():
            branch = git("cat-file", "-p", f"{commit}:{name}/{MARKER}").strip()
        else:
            branch = ZONDER_MERKTEKEN.get(name, "")
        if not branch or branch in ("development", "main"):
            continue
        if branch not in heads or is_merged(heads[branch], development):
            stale[name] = branch
    return stale


def commit_without(commit: str, names: set[str]) -> str:
    """Nieuwe commit bovenop ``commit`` zonder de mappen ``names``."""
    keep = [
        line
        for line in git("ls-tree", commit).splitlines()
        if line.split("\t", 1)[1] not in names
    ]
    tree = git("mktree", "--missing", stdin="".join(f"{x}\n" for x in keep))
    message = "chore(pages): proefsites van afgeronde takken opgeruimd"
    return git("commit-tree", tree.strip(), "-p", commit, "-m", message).strip()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--remote", default="origin")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="alleen tonen wat weg zou gaan (standaard: uit)",
    )
    args = parser.parse_args(argv)

    branches = live_branches(args.remote)
    if "development" not in branches:
        meld_fout(
            "VSA-TOOL-OMGEVING",
            "De lijst met branches is onbetrouwbaar (development ontbreekt); er is niets verwijderd.",
            "Controleer je internetverbinding en of je bij GitHub bent aangemeld, en probeer het opnieuw.",
        )
        return 1
    git("fetch", "--depth", "1", args.remote, "gh-pages")
    head = git("rev-parse", "FETCH_HEAD").strip()
    stale = stale_previews(head, branches)
    if not stale:
        print("Geen proefsites om op te ruimen.")
        return 0
    for name, branch in sorted(stale.items()):
        print(f"Opruimen: {name}/ (tak {branch} is weg of gemerged)")
    if args.dry_run:
        print(f"Proefdraai: {len(stale)} mappen, niets gewijzigd.")
        return 0
    new = commit_without(head, set(stale))
    git("push", args.remote, f"{new}:refs/heads/gh-pages")
    return 0


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="opruim_previews"))
