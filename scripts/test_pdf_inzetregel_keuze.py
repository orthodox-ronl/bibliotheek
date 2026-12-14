"""De inzetregel staat in de site-PDF (CI), niet in een zelfgemaakte PDF."""

import index_md_pdf as m
import pytest


@pytest.mark.parametrize(
    ("ci", "keuze", "verwacht"),
    [
        (None, None, False),
        ("true", None, True),
        (None, "1", True),
        ("true", "0", False),
    ],
)
def test_met_inzetregel(monkeypatch, ci, keuze, verwacht):
    for naam, waarde in (("CI", ci), ("BIEB_PDF_INZET", keuze)):
        if waarde is None:
            monkeypatch.delenv(naam, raising=False)
        else:
            monkeypatch.setenv(naam, waarde)
    assert m.met_inzetregel() is verwacht
