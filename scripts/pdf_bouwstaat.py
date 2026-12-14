"""CI: bouw alleen de blad-PDF's waarvan de invoer veranderd is; upload naar R2.

Per ``index.md`` een vingerafdruk van alles waar de PDF van afhangt:

* de git-inhoud van de map van die ``index.md``, van de aangehaalde
  catalogusstukken en van de ``*.md`` daarboven (overerving);
* de scripts die ``index_md_pdf.py`` (indirect) importeert;
* de VSA-tooling-commit en de versies van de PDF-pakketten.

De vingerafdrukken staan op R2 in ``<env>/_bouwstaat.json``, met per PDF de
ETag. Overslaan mag alleen als de vingerafdruk gelijk is én elke PDF nog zo
op R2 staat. Bij twijfel wordt er gebouwd.

Alleen bedoeld voor een schone checkout (CI): de vingerafdruk komt uit
``HEAD``, niet uit niet-gecommitte wijzigingen. Lokaal: ``scripts\\pdf.cmd``.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
import subprocess
import sys
from importlib import metadata
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

import bladen as bladen_md  # noqa: E402
import r2_pdf_upload as r2  # noqa: E402
from catalogus_root import inwendig_id  # noqa: E402

ROOT = _SCRIPTS.parent
CONTENT = ROOT / "content-source"
CATALOGUS = CONTENT / "catalogus"
STATE_NAME = "_bouwstaat.json"
STATE_VERSION = 1
PAKKETTEN = ("pymupdf", "pypdf")
# Na zoveel pagina's uploaden en de staat bewaren: een afgebroken run (nieuwere
# push) houdt zo zijn werk.
BLOK = 40
# Wel geimporteerd, maar zonder invloed op hoe een PDF eruitziet (meldingen,
# tijdschatting, versheid van producten). Deze wijzigen vaak; meewegen zou
# steeds alle PDF's opnieuw laten bouwen.
GEEN_INVLOED = frozenset(
    {
        "batch_guard",
        "cli_help",
        "cli_style",
        "product_kind",
        "product_meta",
        "product_regen",
        "street_meta",
    }
)

_ID = re.compile(r"""\bid\s*=\s*["'`]([^"'`]+)["'`]""")
_ALIAS = re.compile(r"""(?m)^alias_van:\s*["']?([^"'\s#]+)""")


def is_blad_pdf(path: Path) -> bool:
    return path.name in r2.PDF_NAMES or path.match(r2.PDF_VARIANT_GLOB)


def git_files(root: Path = ROOT) -> dict[str, str]:
    """``{pad: blob-id}`` van alles in ``HEAD`` (zonder blad-PDF's)."""
    out = subprocess.run(
        ["git", "ls-tree", "-r", "-z", "HEAD"],
        cwd=root,
        check=True,
        capture_output=True,
    ).stdout.decode("utf-8")
    files: dict[str, str] = {}
    for entry in out.split("\0"):
        if not entry:
            continue
        meta, name = entry.split("\t", 1)
        if not is_blad_pdf(Path(name)):
            files[name] = meta.split()[2]
    return files


def script_closure(scripts: Path, start: str) -> list[str]:
    """Namen van de eigen modules die *start* (indirect) importeert."""
    seen: set[str] = set()
    queue = [start]
    while queue:
        name = queue.pop()
        path = scripts / f"{name}.py"
        if name in seen or not path.is_file():
            continue
        seen.add(name)
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                queue += [a.name.split(".")[0] for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                queue.append(node.module.split(".")[0])
    return sorted(seen)


def tooling_id(root: Path = ROOT) -> str:
    vendor = root / "vendor" / "VSA-tooling"
    if (vendor / ".git").exists():
        return subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=vendor,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    return (root / "vsa-tooling.pin").read_text(encoding="utf-8").strip()


def global_fingerprint(files: dict[str, str]) -> str:
    parts = [f"versie {STATE_VERSION}", f"tooling {tooling_id()}"]
    for name in [*script_closure(_SCRIPTS, "index_md_pdf"), "pdf_bouwstaat"]:
        if name in GEEN_INVLOED:
            continue
        parts.append(f"{name} {files.get(f'scripts/{name}.py', '-')}")
    for pakket in PAKKETTEN:
        try:
            parts.append(f"{pakket} {metadata.version(pakket)}")
        except metadata.PackageNotFoundError:
            parts.append(f"{pakket} -")
    return _digest(parts)


def _digest(parts: list[str]) -> str:
    return hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()


class Boom:
    """De git-bestanden, opzoekbaar per map."""

    def __init__(self, files: dict[str, str]) -> None:
        self.files = files
        self.direct: dict[str, list[str]] = {}
        for name in files:
            self.direct.setdefault(name.rpartition("/")[0], []).append(name)
        self.onder: dict[str, list[str]] = {}
        for name in files:
            parts = name.split("/")[:-1]
            for i in range(1, len(parts) + 1):
                self.onder.setdefault("/".join(parts[:i]), []).append(name)

    def md_boven(self, folder: str) -> list[str]:
        """``*.md`` in alle mappen boven *folder*, tot ``content-source``."""
        found: list[str] = []
        parts = folder.split("/")
        for i in range(len(parts) - 1, 0, -1):
            found += [
                n for n in self.direct.get("/".join(parts[:i]), []) if n.endswith(".md")
            ]
        return found


def referenced_dirs(md_text: str) -> set[str]:
    """Catalogusmappen die de ``id="..."`` in *md_text* aanwijzen."""
    dirs: set[str] = set()
    for ref in _ID.findall(md_text):
        base = inwendig_id(ref.split("@", 1)[0].strip().strip("/"))
        if base:
            dirs.add(f"content-source/catalogus/{base}")
    return dirs


def page_inputs(md_rel: str, boom: Boom, read, extra_dirs: set[str]) -> list[str]:
    """Alle git-bestanden waar de PDF van *md_rel* van kan afhangen."""
    own = md_rel.rpartition("/")[0]
    names = set(boom.direct.get(own, []))
    names.update(boom.md_boven(own))
    tekst = read(md_rel)
    mappen = referenced_dirs(tekst) | extra_dirs
    for naam in bladen_md.namen(tekst):
        blad = f"content-source/bladen/{naam}.md"
        map_, _, bestandsnaam = blad.rpartition("/")
        if blad in boom.direct.get(map_, []):
            names.add(blad)
            mappen |= referenced_dirs(read(blad))
    queue = sorted(mappen)
    seen: set[str] = set()
    while queue:
        folder = queue.pop()
        if folder in seen:
            continue
        seen.add(folder)
        # Een stuk-id zonder eigen map (bijv. alleen zangstuk): neem de map
        # daarboven mee, zodat een nieuw of verplaatst bestand opvalt.
        while folder.startswith("content-source/catalogus/") and folder not in boom.onder:
            folder = folder.rpartition("/")[0]
        if folder in ("content-source/catalogus", "content-source"):
            continue
        under = boom.onder.get(folder, [])
        names.update(under)
        names.update(boom.md_boven(folder))
        for name in under:
            if name.endswith("index.md"):
                for target in _ALIAS.findall(read(name)):
                    queue.append(f"content-source/catalogus/{target.strip('/')}")
    return sorted(names)


def page_fingerprint(base: str, inputs: list[str], files: dict[str, str]) -> str:
    return _digest([base, *(f"{n} {files[n]}" for n in inputs)])


def still_published(
    record: dict, env: str, etags: dict[str, dict[str, str]]
) -> bool:
    """Staat elke PDF uit *record* nog precies zo op R2?"""
    for rel, entry in record.get("pdfs", {}).items():
        where = entry.get("waar")
        if etags.get(where, {}).get(rel) != entry.get("etag"):
            return False
        # Op development/ gaat voor: dan mag er geen andere versie liggen.
        if env == r2.R2_ENV_DEVELOPMENT and where == r2.R2_ENV_PRODUCTION:
            if rel in etags.get(r2.R2_ENV_DEVELOPMENT, {}):
                return False
    return True


def published_entry(
    rel: str, env: str, etags: dict[str, dict[str, str]]
) -> dict | None:
    order = [env]
    if env == r2.R2_ENV_DEVELOPMENT:
        order.append(r2.R2_ENV_PRODUCTION)
    for where in order:
        if rel in etags.get(where, {}):
            return {"waar": where, "etag": etags[where][rel]}
    return None


def list_etags(client, bucket: str, prefix: str) -> dict[str, str]:
    out: dict[str, str] = {}
    token = None
    while True:
        kw: dict = {"Bucket": bucket, "Prefix": f"{prefix}/"}
        if token:
            kw["ContinuationToken"] = token
        resp = client.list_objects_v2(**kw)
        for obj in resp.get("Contents") or []:
            if obj["Key"].endswith(".pdf"):
                out[obj["Key"][len(prefix) + 1 :]] = obj["ETag"]
        if not resp.get("IsTruncated"):
            return out
        token = resp.get("NextContinuationToken")


def load_state(client, bucket: str, env: str) -> dict:
    try:
        body = client.get_object(Bucket=bucket, Key=f"{env}/{STATE_NAME}")["Body"]
        state = json.loads(body.read().decode("utf-8"))
        if state.get("versie") == STATE_VERSION:
            return state["paginas"]
    except Exception as exc:  # ontbreekt of onleesbaar: alles opnieuw
        print(f"Geen bruikbare bouwstaat ({type(exc).__name__}); alles bouwen.")
    return {}


def save_state(client, bucket: str, env: str, pages: dict) -> None:
    body = json.dumps({"versie": STATE_VERSION, "paginas": pages}, sort_keys=True)
    client.put_object(
        Bucket=bucket,
        Key=f"{env}/{STATE_NAME}",
        Body=body.encode("utf-8"),
        ContentType="application/json",
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "paths", nargs="*", type=Path, help="mappen onder content-source (standaard: alles)"
    )
    ap.add_argument(
        "--env", required=True, choices=sorted(r2.ALLOWED_ENVS), help="R2-map"
    )
    ap.add_argument(
        "--alles", action="store_true", help="niets overslaan (standaard: uit)"
    )
    ap.add_argument(
        "--dry-run",
        action="store_true",
        help="alleen tellen wat gebouwd zou worden (standaard: uit)",
    )
    args = ap.parse_args(argv)

    import index_md_pdf as pdf

    client, bucket, _endpoint, _account = r2.r2_client()
    env = args.env
    state = load_state(client, bucket, env)
    wheres = {env, r2.R2_ENV_PRODUCTION}
    etags = {w: list_etags(client, bucket, w) for w in wheres}

    files = git_files()
    boom = Boom(files)
    base = global_fingerprint(files)

    def read(rel: str) -> str:
        return (ROOT / rel).read_text(encoding="utf-8")

    targets = pdf.iter_targets(args.paths or [CONTENT], False)
    todo: list[tuple[Path, str, str]] = []
    skipped = 0
    for md in targets:
        rel = md.resolve().relative_to(ROOT).as_posix()
        try:
            job = pdf.pagina_pdf_job(md)
        except (ValueError, FileNotFoundError):
            job = None
            extra: set[str] = set()
        else:
            if job is None:
                skipped += 1
                continue
            extra = {
                p.parent.resolve().relative_to(ROOT).as_posix()
                for p in job.deps
                if p.resolve().is_relative_to(CATALOGUS)
            }
        # Alle vingerafdrukken vóór het bouwen: bouwen mag bestanden raken.
        # Een pagina uit een lijst 'onderdelen' staat niet in git: tel haar tekst mee.
        basis = base if rel in files else _digest([base, read(rel)])
        fp = page_fingerprint(basis, page_inputs(rel, boom, read, extra), files)
        record = state.get(rel)
        if (
            not args.alles
            and record
            and record.get("vingerafdruk") == fp
            and still_published(record, env, etags)
        ):
            skipped += 1
            continue
        todo.append((md, rel, fp))

    print(f"Blad-PDF: {len(todo)} pagina's te bouwen, {skipped} ongewijzigd/niet nodig")
    if args.dry_run:
        for _md, rel, _fp in todo:
            print(f"  zou bouwen: {rel}")
        return 0

    failed = False
    for start in range(0, len(todo), BLOK):
        block = todo[start : start + BLOK]
        code = pdf.main([str(md) for md, _rel, _fp in block])
        failed = failed or code != 0
        built = {
            rel: sorted(p for p in md.parent.glob("index.md*.pdf") if is_blad_pdf(p))
            for md, rel, _fp in block
        }
        # Bij een fout in dit blok niets onthouden: volgende keer opnieuw.
        pdfs = [str(p) for found in built.values() for p in found]
        if pdfs:
            if r2.main(["--env", env, *pdfs]) != 0:
                return 1
        if code != 0:
            continue
        etags = {w: list_etags(client, bucket, w) for w in wheres}
        for md, rel, fp in block:
            entries = {}
            for path in built[rel]:
                key = r2.content_rel(path.resolve())
                entry = published_entry(key, env, etags)
                if entry is None:
                    break
                entries[key] = entry
            else:
                state[rel] = {"vingerafdruk": fp, "pdfs": entries}
        save_state(client, bucket, env, state)

    # Hugo leest dit manifest, ook als er niets gebouwd is.
    if env == r2.R2_ENV_DEVELOPMENT:
        r2.main(["--write-manifest-from-r2"])
    return 1 if failed else 0


if __name__ == "__main__":
    import vangnet_hulp

    raise SystemExit(vangnet_hulp.run(main, command="pdf_bouwstaat"))
