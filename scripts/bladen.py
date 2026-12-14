"""Bladen: ``{{< blad "koor/naam" >}}`` op een koormap-pagina.

Het blad staat in ``content-source/bladen/koor/naam.md``. Voor de blad-PDF en
de controles telt de inhoud alsof die op de plek van de verwijzing staat
(zelfde als ``layouts/shortcodes/blad.html`` op de site).
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BLADEN = ROOT / "content-source" / "bladen"

_VERWIJZING = re.compile(r"""\{\{<\s*blad\s+"([^"]*)"\s*/?>\}\}""")
_FRONTMATTER = re.compile(r"\A﻿?---[ \t]*\r?\n.*?\r?\n---[ \t]*(?:\r?\n|\Z)", re.DOTALL)


def namen(text: str) -> list[str]:
    """Aangehaalde bladen in *text*, in volgorde, zonder dubbelen."""
    return list(dict.fromkeys(m.group(1).strip() for m in _VERWIJZING.finditer(text)))


def bestand(naam: str) -> Path:
    return BLADEN / f"{naam}.md"


def bestanden(text: str) -> list[Path]:
    return [bestand(n) for n in namen(text) if bestand(n).is_file()]


def _inhoud(match: re.Match[str]) -> str:
    naam = match.group(1).strip()
    pad = bestand(naam)
    if not naam or not pad.is_file():
        raise ValueError(
            f'blad "{naam}" bestaat niet. Oplossing: maak '
            f"content-source/bladen/{naam}.md of verbeter de naam."
        )
    body = _FRONTMATTER.sub("", pad.read_text(encoding="utf-8-sig"), count=1)
    if _VERWIJZING.search(body):
        raise ValueError(
            f"content-source/bladen/{naam}.md verwijst zelf naar een blad. "
            "Oplossing: zet de inhoud direct in dit blad."
        )
    return body.strip("\r\n")


def uitklappen(text: str) -> str:
    """*text* met elke blad-verwijzing vervangen door de inhoud van het blad."""
    return _VERWIJZING.sub(_inhoud, text)
