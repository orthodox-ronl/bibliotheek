"""Welke producten maakt de CI en welke niet.

Besluit (2026-12-09): de CI maakt geen MuseScore-producten meer. De
MuseScore-plaatjes (``.mvsa.svg``, translit-svg's) zijn vervallen: het scherm en
de blad-pdf gebruiken de eigen muziekrenderer. MuseScore draait alleen nog op de
pc van de beheerder (audio, ``.mscz`` binnenhalen).

Wat hier overblijft is de blad-pdf: lokaal bouwt ``fix`` die niet (de Pages-bouw
en R2 doen dat); ``BIEB_PDF_LOKAAL=1`` of ``scripts\\pdf.cmd`` bouwt ze toch.
"""

from __future__ import annotations

import os
from collections.abc import Sequence
from typing import TypeVar

T = TypeVar("T")


def in_ci() -> bool:
    """True als dit in een CI-run draait (``CI=true``, zoals GitHub Actions zet)."""
    return os.environ.get("CI", "").strip().lower() in {"1", "true", "yes"}


_in_ci = in_ci


def ci_maakt(kind_id: str, *, force: bool = False) -> bool:
    """True als dit soort lokaal wordt overgeslagen (Pages/R2 maakt het)."""
    del force
    return kind_id == "pdf" and pdf_door_ci()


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
    return kind_id == "pdf" and issue_kind in _PDF_CI_ISSUE_KINDS


def splits_issues(
    kind_id: str, issues: Sequence[T], *, kind_of=lambda i: i.kind
) -> tuple[list[T], list[T]]:
    """(blijft, wacht-op-pdf-bouw). Lokaal worden blad-pdf-issues niet als fout gemeld."""
    if not ci_maakt(kind_id):
        return list(issues), []
    blijft: list[T] = []
    ci: list[T] = []
    for i in issues:
        (ci if is_ci_issue(kind_id, kind_of(i)) else blijft).append(i)
    return blijft, ci
