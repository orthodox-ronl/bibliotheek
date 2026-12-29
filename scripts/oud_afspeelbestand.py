"""Het aparte afspeelbestand (``.mxl``) bestaat niet meer.

Speler en mp3 gebruiken de partituurversie (``.from-ir.musicxml``). Oude
``{bron}.mxl`` en ``{bron}.translit.mxl`` naast een ``.vsa`` of ``.mvsa``
worden door ``products`` (en dus ``fix``) opgeruimd, samen met hun regel in
products-meta. Het zijn slots in ``sync_mvsa_products`` / ``sync_vsa_products``
zodat ``plan``, ``check`` en ``fix`` vanzelf volgen.
"""

from __future__ import annotations

from pathlib import Path

from cli_style import detail

META_KEYS = ("mxl", "mxl-translit")


def bestanden(bron: Path) -> list[Path]:
    """Overgebleven afspeelbestanden naast deze bron."""
    return [
        p
        for p in (
            bron.with_name(f"{bron.name}.mxl"),
            bron.with_name(f"{bron.name}.translit.mxl"),
        )
        if p.is_file()
    ]


def verwijder(bron: Path, *, dry_run: bool = False) -> list[Path]:
    """Haal de oude afspeelbestanden en hun meta-regels weg."""
    weg = bestanden(bron)
    for pad in weg:
        detail(f"  DEL  {pad.name} (afspeelbestand bestaat niet meer)")
        if not dry_run:
            pad.unlink()
    if not dry_run:
        from vsa.products_meta import drop_product_keys

        drop_product_keys(bron, META_KEYS)
    return weg
