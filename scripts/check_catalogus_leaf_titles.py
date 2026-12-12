"""Controleer catalogus-titelcontract (docs/catalogus-titels.md).

``data/uitvoeringsvorm-link-titles.yaml`` moet gelijk zijn aan
``UITVOERINGSVORM_LINK_TITLES`` in catalogus_root.py zodat Hugo en Python
dezelfde uitvoeringsvorm-labels gebruiken.

Handmatige leaf-``title`` / ``linkTitle`` in frontmatter worden niet meer
geëist of gecontroleerd — Hugo en de zoekindex leiden af uit pad/id (bron).
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalogus_root import (  # noqa: E402
    CATALOGUS_ROOT,
    REPO_ROOT,
    UITVOERINGSVORM_LINK_TITLES,
    id_from_path,
    zet_leaf_url,
)

DATA_PATH = REPO_ROOT / "data" / "uitvoeringsvorm-link-titles.yaml"


def _rel(path: Path) -> str:
    from input_paths import rel_for_log

    return rel_for_log(path, repo_root=REPO_ROOT)


def _load_data_labels() -> dict[str, str]:
    try:
        import yaml
    except ImportError:
        return {}
    if not DATA_PATH.is_file():
        return {}
    raw = yaml.safe_load(DATA_PATH.read_text(encoding="utf-8")) or {}
    if not isinstance(raw, dict):
        return {}
    return {str(k): str(v) for k, v in raw.items()}


def url_issues() -> list[str]:
    """Intern ``default`` mag niet in het adres komen (leaf ``url:``)."""
    issues: list[str] = []
    for index in sorted(CATALOGUS_ROOT.glob("*/*/*/index.md")):
        ident = id_from_path(index)
        if not ident:
            continue
        text = index.read_text(encoding="utf-8")
        goed = zet_leaf_url(text, ident)
        verwacht = re.findall(r"(?m)^url:.*$", goed.split("\n---", 1)[0])
        heeft = re.findall(r"(?m)^url:.*$", text.split("\n---", 1)[0])
        if [r.strip() for r in heeft] != [r.strip() for r in verwacht]:
            wil = verwacht[0].strip() if verwacht else "geen url:-regel"
            issues.append(f"{_rel(index)}: frontmatter hoort te hebben: {wil}")
    return issues


def naam_issues(namen: list[str] | None = None) -> list[str]:
    """Intern ``default`` mag niet in een gevolgde bestandsnaam komen."""
    if namen is None:
        try:
            uit = subprocess.run(
                ["git", "ls-files", "-z", "content-source/catalogus", "content-source/koormappen"],
                cwd=REPO_ROOT,
                capture_output=True,
                check=True,
            ).stdout.decode("utf-8")
        except (OSError, subprocess.CalledProcessError):
            return []
        namen = [n for n in uit.split("\0") if n]
    return [
        f"{n}: bestandsnaam bevat het interne variant-id (haal '-default' uit de naam)"
        for n in namen
        if "-default-" in n.rsplit("/", 1)[-1]
    ]


def find_issues() -> list[str]:
    issues: list[str] = []
    data = _load_data_labels()
    if not data:
        issues.append(
            f"{_rel(DATA_PATH)}: ontbreekt of leeg "
            "(spiegel van UITVOERINGSVORM_LINK_TITLES)."
        )
        return issues
    py_keys = set(UITVOERINGSVORM_LINK_TITLES)
    data_keys = set(data)
    for key in sorted(py_keys - data_keys):
        issues.append(
            f"{_rel(DATA_PATH)}: mist sleutel {key!r} "
            f"(Python heeft {UITVOERINGSVORM_LINK_TITLES[key]!r})"
        )
    for key in sorted(data_keys - py_keys):
        issues.append(
            f"{_rel(DATA_PATH)}: extra sleutel {key!r} "
            "(niet in catalogus.UITVOERINGSVORM_LINK_TITLES)"
        )
    for key in sorted(py_keys & data_keys):
        if data[key] != UITVOERINGSVORM_LINK_TITLES[key]:
            issues.append(
                f"{_rel(DATA_PATH)}: {key!r} is {data[key]!r}, "
                f"Python heeft {UITVOERINGSVORM_LINK_TITLES[key]!r}"
            )
    return issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Controleer catalogus-titelcontract (UV-labels data)."
    )
    parser.add_argument(
        "--fail",
        action="store_true",
        help="Exit 1 bij problemen (standaard: waarschuwen, exit 0)",
    )
    args = parser.parse_args(argv)
    issues = find_issues() + url_issues() + naam_issues()
    if not issues:
        print("catalogus-titels: OK")
        return 0
    print(f"catalogus-titels: {len(issues)} probleem(en)")
    for line in issues:
        print(f"  {line}")
    if args.fail:
        return 1
    print("(geen --fail: exit 0; CI/check --strict gebruikt --fail)")
    return 0


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="check_catalogus_leaf_titles"))
