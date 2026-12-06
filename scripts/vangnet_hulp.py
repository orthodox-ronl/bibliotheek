"""Vangnet voor bibliotheek-scripts: geen Python-traceback voor de beheerder.

Contract: VSA-tooling ``docs/specification/error-handling.md`` (F1-F10).
Gebruik onderaan een script::

    if __name__ == "__main__":
        import vangnet_hulp
        raise SystemExit(vangnet_hulp.run(main, command="check_taal"))

De eigenlijke logica staat in ``vsa.vangnet`` (VSA-tooling). Heeft de
gekoppelde tooling-versie die nog niet, dan geldt een korte noodvariant met
dezelfde regels (geen traceback, Ctrl+C = exit 130).
"""

from __future__ import annotations

import os
import sys
from collections.abc import Callable


def _nood(handler: Callable[[], int | None], command: str) -> int:
    try:
        return int(handler() or 0)
    except KeyboardInterrupt:
        print(
            "\nAfgebroken met Ctrl+C. Wat nog niet klaar was, is niet af: "
            "draai het commando opnieuw.",
            file=sys.stderr,
        )
        return 130
    except Exception as exc:  # noqa: BLE001 - vangnet
        if os.environ.get("VSA_TRACE") or os.environ.get("BIEB_TRACE"):
            raise
        print(
            f"VSA-TOOL-ONVERWACHT\n"
            f"  '{command}' is gestopt door een onverwachte fout in het programma.\n"
            "  Oplossing: controleer het bestand uit het commando. Blijft de fout, "
            "zet VSA_TRACE=1 en stuur de uitvoer naar een ontwikkelaar.\n"
            f"  Technisch: {type(exc).__name__}: {exc}",
            file=sys.stderr,
        )
        return 1


def run(
    main: Callable[..., int | None],
    *,
    command: str,
    argv: list[str] | None = None,
    **kwargs: object,
) -> int:
    """Draai ``main`` (met ``argv``/``kwargs`` indien opgegeven) met vangnet."""
    args = [] if argv is None else [argv]

    def handler() -> int | None:
        return main(*args, **kwargs)

    try:
        from vsa import vangnet
    except ImportError:
        return _nood(handler, command)
    return vangnet.run(handler, command=command, argv=sys.argv[1:])


UITLEG_BASIS = "https://orthodox-ronl.github.io/bibliotheek/handleiding/scripts/foutmeldingen/"


def uitleg_link(code: str) -> str:
    """Link naar de uitlegpagina, naar het kopje van deze foutcode."""
    return UITLEG_BASIS + "#" + code.lower()


def _toon_pad(pad: str, regel: int | None, kolom: int | None) -> str:
    try:
        from vsa import vangnet

        return vangnet.toon_pad(
            pad, regel, kolom, kleur=vangnet._kleur_mag(sys.stderr)
        )
    except (ImportError, AttributeError):
        plaats = "" if regel is None else f":{regel}" + ("" if kolom is None else f":{kolom}")
        return f"{pad}{plaats}"


def formatteer_fout(
    code: str,
    wat: str,
    oplossing: str,
    *,
    pad: str | None = None,
    regel: int | None = None,
    kolom: int | None = None,
) -> str:
    """Melding volgens F1-F4: plaats + code, wat, oplossing, meer uitleg."""
    kop = f"{_toon_pad(pad, regel, kolom)}: {code}" if pad else code
    return "\n".join(
        [
            kop,
            f"  {wat}",
            f"  Oplossing: {oplossing}",
            f"  Meer uitleg: {uitleg_link(code)}",
        ]
    )


def meld_fout(code: str, wat: str, oplossing: str, **plaats: object) -> None:
    """Schrijf een melding volgens F1-F4 naar stderr."""
    print(formatteer_fout(code, wat, oplossing, **plaats), file=sys.stderr)  # type: ignore[arg-type]
