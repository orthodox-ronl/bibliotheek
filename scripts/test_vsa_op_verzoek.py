"""VSA-weergave op verzoek: alleen waar een pagina erom vraagt (schermpartituur §2.1a)."""

from __future__ import annotations

from pathlib import Path

import pytest

import index_md_pdf
import vsa_op_verzoek
from score_filenames import is_afgeleide_vsa, is_chained_product_name

LEAF = "kondak/proef/hemelum"


@pytest.fixture
def content(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = tmp_path / "content-source"
    leaf = root / "catalogus" / LEAF
    leaf.mkdir(parents=True)
    (leaf / "index.md").write_text("---\ntitle: Proef\n---\n", encoding="utf-8")
    (leaf / "proef.mvsa").write_text("@titel Proef\n", encoding="utf-8")
    monkeypatch.setattr(index_md_pdf, "CATALOGUS", root / "catalogus")
    vsa_op_verzoek.gevraagde_leaves.cache_clear()
    yield root
    vsa_op_verzoek.gevraagde_leaves.cache_clear()


def _pagina(root: Path, shortcode: str) -> None:
    blad = root / "koormappen" / "proef" / "blad"
    blad.mkdir(parents=True, exist_ok=True)
    (blad / "index.md").write_text(f"---\ntitle: B\n---\n\n{shortcode}\n", encoding="utf-8")


@pytest.mark.parametrize(
    ("attrs", "verwacht"),
    [
        ('schrift="cyrl"', True),
        ('weergave="vsa"', True),
        ('weergave="partituur"', False),
        # Zonder uitdrukkelijke keuze verandert er niets: partituur blijft staan.
        ("", False),
    ],
)
def test_alleen_op_verzoek(content: Path, attrs: str, verwacht: bool) -> None:
    _pagina(content, f'{{{{< bieb id="{LEAF}" {attrs} />}}}}')
    leaves = vsa_op_verzoek.gevraagde_leaves(content)
    assert any(p.as_posix().endswith(LEAF) for p in leaves) is verwacht


def test_eigen_vsa_gaat_voor(content: Path) -> None:
    leaf = content / "catalogus" / LEAF
    assert vsa_op_verzoek.mvsa_bron_van_leaf(leaf) == leaf / "proef.mvsa"
    (leaf / "proef.vsa").write_text("x\n", encoding="utf-8")
    assert vsa_op_verzoek.mvsa_bron_van_leaf(leaf) is None


def test_namen_geen_keten_en_niet_opgeruimd(tmp_path: Path) -> None:
    pad = vsa_op_verzoek.afgeleid_pad(tmp_path / "a.mvsa")
    assert pad.name == "a.mvsa.vsa"
    assert is_afgeleide_vsa(pad)
    assert not is_afgeleide_vsa(tmp_path / "a.vsa")
    for staart in (".svg", ".translit-cyrl.svg", ".products-meta.json"):
        assert not is_chained_product_name(pad.name + staart)
    # Verder dan plaatjes gaat het niet (geen keten).
    assert is_chained_product_name(pad.name + ".mxl")


def test_opruimen(tmp_path: Path) -> None:
    mvsa = tmp_path / "a.mvsa"
    mvsa.write_text("x", encoding="utf-8")
    for staart in (".vsa", ".vsa.svg", ".vsa.translit-cyrl.svg"):
        (tmp_path / f"a.mvsa{staart}").write_text("x", encoding="utf-8")
    (tmp_path / "a.mvsa.svg").write_text("x", encoding="utf-8")
    vsa_op_verzoek.verwijder(mvsa)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["a.mvsa", "a.mvsa.svg"]
