"""Wis blad-PDF's op R2 production/ waar de echte site niet meer naar verwijst.

"In gebruik" = elke ``production/...pdf``-sleutel die voorkomt in de HTML van
de gepubliceerde site (branch ``gh-pages``, zonder ``preview/``). Alles
daarbuiten onder ``production/`` is verouderd (oude adressen, hernoemde
stukken). Standaard een droge run; met ``--apply`` wordt echt gewist.

Voorbeeld (PowerShell):  .\\scripts\\r2-verouderde-sleutels.ps1
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MIN_IN_GEBRUIK = 500  # minder dan dit: waarschijnlijk iets mis, niet wissen
OUDE_NAAM = re.compile(r"translit-(ksl|nls)\.pdf$|/default/|na-communievers-f-majeur")
SLEUTEL = re.compile(rb"r2\.dev/(production/[^\"'<> ?#]+\.pdf)")


def _git(*args: str, data: bytes | None = None) -> bytes:
    proc = subprocess.run(["git", *args], cwd=str(ROOT), input=data, capture_output=True, check=True)
    return proc.stdout


def sleutels_in_html(html: bytes) -> set[str]:
    return {m.decode("utf-8") for m in SLEUTEL.findall(html)}


def in_gebruik(ref: str = "origin/gh-pages") -> set[str]:
    namen = _git("ls-tree", "-r", "--name-only", ref).decode("utf-8").split("\n")
    pagina_s = [
        n for n in namen if n.endswith(".html") and not n.startswith(("preview/", "proef"))
    ]
    uit = _git("cat-file", "--batch", data="".join(f"{ref}:{n}\n" for n in pagina_s).encode("utf-8"))
    return sleutels_in_html(uit)


def verouderd(bucket_sleutels: list[str], gebruik: set[str]) -> list[str]:
    return sorted(k for k in bucket_sleutels if k.startswith("production/") and k.endswith(".pdf") and k not in gebruik)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--apply", action="store_true", help="Echt wissen (anders alleen tonen)")
    args = ap.parse_args(argv)

    import r2_pdf_upload as r2

    subprocess.run(["git", "fetch", "origin", "gh-pages", "--depth", "1"], cwd=str(ROOT), check=True)
    gebruik = in_gebruik()
    print(f"{len(gebruik)} PDF-sleutels in gebruik op de echte site")
    if len(gebruik) < MIN_IN_GEBRUIK:
        print(f"Minder dan {MIN_IN_GEBRUIK}: gestopt, niets gewist.", file=sys.stderr)
        return 2
    r2.ensure_r2_env()
    client, bucket, _endpoint, _account = r2.r2_client()
    alle = r2.list_keys(client, bucket, "production/")
    oud = verouderd(alle, gebruik)
    print(f"{len(alle)} objecten onder production/; {len(oud)} verouderd")
    lijst = ROOT / "r2-verouderd.txt"
    lijst.write_text("\n".join(oud) + "\n", encoding="utf-8")
    print(f"Volledige lijst: {lijst}")
    oud_naam = [k for k in oud if OUDE_NAAM.search(k)]
    rest = [k for k in oud if not OUDE_NAAM.search(k)]
    print(f"  oude naam/adres (translit-ksl/nls, /default/, na-communievers-f-majeur): {len(oud_naam)}")
    print(f"  ANDERS (controleer deze): {len(rest)}")
    for k in rest:
        print("  ANDERS  " + k)
    if not args.apply:
        print("Voeg --apply toe om te wissen.")
        return 0
    print(f"Klaar: {r2.delete_keys(client, bucket, oud)} gewist")
    return 0


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="r2_verouderde_sleutels"))
