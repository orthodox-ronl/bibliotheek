"""De handleidingpagina over de UI-tests moet bij het knoppenregister passen."""

from __future__ import annotations

import ui_testoverzicht


def test_pagina_is_actueel():
    assert ui_testoverzicht.main(["--controleer"]) == 0
