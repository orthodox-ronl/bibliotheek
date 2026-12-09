"""Welke producten maakt de CI (MuseScore op Linux) en wat doet lokaal daarmee.

Besluit (2026-11-30): de workflow "Producten in CI" is de enige producent van
producten die MuseScore nodig hebben voor de soorten ``mscz`` (mxl + svg) en
``mvsa`` (svg, translit-svg, sectie-svg). Lokaal:

- ``products``/``fix`` slaan die slots over (geen Windows-svg die van de
  Linux-svg afwijkt);
- ``check`` meldt ze niet als fout maar telt ze als «wacht op CI»;
- wie ze toch lokaal wil maken: ``--force-musescore`` (of ``--force``), of de
  omgevingsvariabele ``BIEB_MUSESCORE_LOKAAL=1``.

In de CI zelf (``CI=true``) verandert er niets: daar geldt het oude gedrag.
"""

from __future__ import annotations

import os
from collections.abc import Sequence
from typing import TypeVar

CI_KINDS = frozenset({"mscz", "mvsa"})

# Kinds van check-issues die bij een MuseScore-product van mvsa horen.
_MVSA_CI_ISSUE_KINDS = frozenset(
    {
        "missing_svg",
        "unstamped_svg",
        "stale_svg",
        "missing_sectie_svg",
        "unstamped_sectie_svg",
        "stale_sectie_svg",
        "missing_sectie_translit_svg",
        "unstamped_sectie_translit_svg",
        "stale_sectie_translit_svg",
    }
)

T = TypeVar("T")


def in_ci() -> bool:
    """True als dit in een CI-run draait (``CI=true``, zoals GitHub Actions zet)."""
    return os.environ.get("CI", "").strip().lower() in {"1", "true", "yes"}


_in_ci = in_ci


def lokaal_toegestaan() -> bool:
    return os.environ.get("BIEB_MUSESCORE_LOKAAL", "").strip().lower() in {
        "1",
        "true",
        "yes",
    }


def ci_maakt(kind_id: str, *, force: bool = False) -> bool:
    """True als dit soort lokaal zijn MuseScore-slots overslaat (CI maakt ze)."""
    if kind_id == "pdf":
        return pdf_door_ci()
    if kind_id not in CI_KINDS:
        return False
    if _in_ci() or force or lokaal_toegestaan():
        return False
    return True


WACHT_OP_CI: list[str] = []  # bronpaden met producten die op de CI wachten


def pdf_door_ci() -> bool:
    """True als blad-PDF's lokaal niet gebouwd worden (Pages-bouw/R2 doet dat).

    Lokaal bestaat een blad-PDF alleen om te bekijken; de lokale site haalt
    ontbrekende PDF's van R2. Toch lokaal bouwen: ``BIEB_PDF_LOKAAL=1`` of
    ``scripts\\pdf.cmd`` rechtstreeks.
    """
    if _in_ci():
        return False
    return os.environ.get("BIEB_PDF_LOKAAL", "").strip().lower() not in {
        "1",
        "true",
        "yes",
    }


_PDF_CI_ISSUE_KINDS = frozenset({"missing_pdf", "stale_pdf"})


def is_ci_issue(kind_id: str, issue_kind: str) -> bool:
    if kind_id == "mscz":
        return True
    if kind_id == "mvsa":
        return issue_kind in _MVSA_CI_ISSUE_KINDS
    if kind_id == "pdf":
        return issue_kind in _PDF_CI_ISSUE_KINDS
    return False


def splits_issues(
    kind_id: str, issues: Sequence[T], *, kind_of=lambda i: i.kind
) -> tuple[list[T], list[T]]:
    """(blijft, wacht-op-CI). Lokaal worden CI-issues niet als fout gemeld."""
    if not ci_maakt(kind_id):
        return list(issues), []
    blijft: list[T] = []
    ci: list[T] = []
    for i in issues:
        (ci if is_ci_issue(kind_id, kind_of(i)) else blijft).append(i)
    return blijft, ci

