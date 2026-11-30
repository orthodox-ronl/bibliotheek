"""Unit tests voor pdf_bouwstaat (geen netwerk, geen PDF's)."""

from __future__ import annotations

import pdf_bouwstaat as b

CAT = "content-source/catalogus"
FILES = {
    "content-source/koormappen/dienst/index.md": "m1",
    "content-source/koormappen/_index.md": "m0",
    f"{CAT}/_index.md": "c0",
    f"{CAT}/lied/_index.md": "c1",
    f"{CAT}/lied/var/uv/index.md": "u1",
    f"{CAT}/lied/var/uv/lied.vsa": "s1",
    f"{CAT}/ander/var/uv/index.md": "a1",
    f"{CAT}/ander/var/uv/ander.vsa": "a2",
}
MD = "content-source/koormappen/dienst/index.md"


def _inputs(files: dict[str, str], texts: dict[str, str]) -> list[str]:
    return b.page_inputs(MD, b.Boom(files), lambda n: texts.get(n, ""), set())


def test_inputs_cover_referenced_piece_and_parents_only() -> None:
    inputs = _inputs(FILES, {MD: '{{< bieb id="lied/var/uv" muziek >}}'})
    assert f"{CAT}/lied/var/uv/lied.vsa" in inputs
    assert f"{CAT}/lied/_index.md" in inputs
    assert "content-source/koormappen/_index.md" in inputs
    assert not [n for n in inputs if "/ander/" in n]


def test_fingerprint_follows_content() -> None:
    texts = {MD: '{{< bieb id="lied/var/uv" >}}'}
    before = b.page_fingerprint("g", _inputs(FILES, texts), FILES)
    other = {**FILES, f"{CAT}/ander/var/uv/ander.vsa": "nieuw"}
    assert b.page_fingerprint("g", _inputs(other, texts), other) == before
    changed = {**FILES, f"{CAT}/lied/var/uv/lied.vsa": "nieuw"}
    assert b.page_fingerprint("g", _inputs(changed, texts), changed) != before
    added = {**FILES, f"{CAT}/lied/var/uv/extra.svg": "x"}
    assert b.page_fingerprint("g", _inputs(added, texts), added) != before
    assert b.page_fingerprint("h", _inputs(FILES, texts), FILES) != before


def test_alias_target_is_included() -> None:
    files = {**FILES, f"{CAT}/oud/var/uv/index.md": "o1"}
    texts = {
        MD: '{{< bieb id="oud/var/uv" >}}',
        f"{CAT}/oud/var/uv/index.md": "---\nalias_van: lied/var/uv\n---\n",
    }
    assert f"{CAT}/lied/var/uv/lied.vsa" in _inputs(files, texts)


def test_skip_only_while_r2_still_holds_the_same_pdf() -> None:
    record = {"pdfs": {"a/index.md.pdf": {"waar": "production", "etag": "e1"}}}
    etags = {"development": {}, "production": {"a/index.md.pdf": "e1"}}
    assert b.still_published(record, "development", etags)
    etags["development"]["a/index.md.pdf"] = "e2"
    assert not b.still_published(record, "development", etags)
    etags = {"development": {}, "production": {"a/index.md.pdf": "e9"}}
    assert not b.still_published(record, "development", etags)
    assert not b.still_published(record, "production", etags)


def test_script_closure_contains_the_pdf_builder() -> None:
    names = b.script_closure(b._SCRIPTS, "index_md_pdf")
    assert {"index_md_pdf", "inzet_regel", "weergave", "gebreken"} <= set(names)


def test_logging_and_freshness_scripts_do_not_rebuild_everything(monkeypatch) -> None:
    monkeypatch.setattr(b, "tooling_id", lambda: "t")
    base = b.global_fingerprint({"scripts/index_md_pdf.py": "1"})
    assert b.global_fingerprint(
        {"scripts/index_md_pdf.py": "1", "scripts/product_kind.py": "x"}
    ) == base
    assert b.global_fingerprint({"scripts/index_md_pdf.py": "2"}) != base
