"""Tests voor plan.py: graafcontroles (volgorde, diepte, ketens) en samenvatting."""

from __future__ import annotations

import plan as pl


def _p(kind, bron, pad, *, bestaat=True, stempel=True, lokaal=False):
    return pl.Product(kind, bron, pad, bestaat, stempel, None, lokaal)


VOLGORDE = ("vsa", "mvsa", "audio")


def test_afgeleide_bron_in_goede_volgorde_geeft_geen_probleem():
    plan = pl.Plan(producten=[_p("vsa", "a.vsa", "a.vsa.mvsa")])
    pl._controleer_graaf(plan, {"a.vsa": "vsa", "a.vsa.mvsa": "mvsa"}, VOLGORDE)
    assert plan.problemen == []
    assert plan.randen == [("a.vsa", "vsa", "a.vsa.mvsa", "mvsa")]


def test_afgeleide_bron_te_vroeg_is_volgordefout():
    plan = pl.Plan(producten=[_p("mvsa", "a.mvsa", "a.mvsa.vsa")])
    pl._controleer_graaf(plan, {"a.mvsa": "mvsa", "a.mvsa.vsa": "vsa"}, VOLGORDE)
    assert any(p.startswith("volgorde:") for p in plan.problemen)


def test_keten_vsa_mvsa_vsa_wordt_gemeld():
    plan = pl.Plan()
    pl._controleer_graaf(plan, {"a.vsa.mvsa.vsa": "vsa"}, VOLGORDE)
    assert any(p.startswith("keten:") for p in plan.problemen)


def test_diepte_twee_wordt_gemeld():
    plan = pl.Plan(
        producten=[
            _p("vsa", "a.vsa", "a.vsa.mvsa"),
            _p("mvsa", "a.vsa.mvsa", "a.vsa.mvsa.x"),
        ]
    )
    pl._controleer_graaf(
        plan,
        {"a.vsa": "vsa", "a.vsa.mvsa": "mvsa", "a.vsa.mvsa.x": "audio"},
        VOLGORDE,
    )
    assert any(p.startswith("diepte:") for p in plan.problemen)


def test_samenvatting_telt_te_maken_en_lokaal():
    plan = pl.Plan(
        producten=[
            _p("vsa", "a.vsa", "a.vsa.svg"),
            _p("vsa", "a.vsa", "a.vsa.mp3", bestaat=False, lokaal=True),
        ],
        bronnen={"vsa": ["a.vsa"]},
    )
    tekst = "\n".join(pl.samenvatting(plan))
    assert "1 te maken (1 alleen lokaal" in tekst
    assert "Graaf in orde" in tekst


def test_sluit_af_markeert_afgeleiden_van_een_vernieuwde_bron():
    plan = pl.Plan(
        producten=[
            _p("vsa", "a.vsa", "a.vsa.mvsa", stempel=False),  # te maken
            _p("mvsa", "a.vsa.mvsa", "a.vsa.mvsa.svg"),  # nu ok, straks niet
            _p("audio", "a.vsa.mvsa", "a.vsa.mvsa.mp3"),
            _p("vsa", "b.vsa", "b.vsa.svg"),  # onaangeroerd
        ]
    )
    pl.sluit_af(plan)
    assert [p.reden for p in plan.producten] == ["verouderd", "gevolg", "gevolg", "ok"]
    assert plan.producten[1].te_maken


def test_pdf_wordt_gevolg_als_een_afhankelijkheid_vernieuwd_wordt(tmp_path, monkeypatch):
    monkeypatch.setenv("BIEB_PDF_LOKAAL", "1")
    svg = tmp_path / "a.vsa.svg"
    svg.write_text("x")
    pdf = tmp_path / "index.md.pdf"
    pdf.write_text("p")
    import os

    os.utime(svg, (1, 1))
    os.utime(pdf, (2, 2))  # pdf nieuwer dan svg: nu in orde

    class Job:
        out_path = pdf
        variants = []
        deps = [svg]

    plan = pl.Plan(producten=[pl.Product("vsa", "a.vsa", "a.vsa.svg", True, False, None, False)])
    pl.beoordeel_pdfs(plan, [Job()], tmp_path)
    assert [(x.reden, x.via) for x in plan.pdfs] == [("gevolg", "a.vsa.svg")]


def test_pdf_ontbreekt_en_verouderd(tmp_path, monkeypatch):
    monkeypatch.setenv("BIEB_PDF_LOKAAL", "1")
    import os

    dep = tmp_path / "index.md"
    dep.write_text("m")
    pdf = tmp_path / "index.md.pdf"
    pdf.write_text("p")
    os.utime(pdf, (1, 1))
    os.utime(dep, (5, 5))

    class Job:
        out_path = pdf
        variants = [tmp_path / "index.md.weergave-p.pdf"]
        deps = [dep]

    plan = pl.Plan()
    pl.beoordeel_pdfs(plan, [Job()], tmp_path)
    assert [x.reden for x in plan.pdfs] == ["verouderd", "ontbreekt"]


def test_aanvullend_werk_geeft_commandos_voor_gevolgen(tmp_path):
    plan = pl.Plan(
        producten=[
            _p("vsa", "a.vsa", "a.vsa.mvsa", stempel=False),
            _p("mvsa", "a.vsa.mvsa", "a.vsa.mvsa.svg"),
        ],
        pdfs=[pl.PdfItem("x/index.md.pdf", "gevolg", "a.vsa.mvsa.svg", md="x/index.md")],
    )
    pl.sluit_af(plan)
    items = pl.aanvullend_werk(plan, tmp_path)
    assert [i.checker for i in items] == ["mvsa", "pdf"]
    assert "products.cmd --kinds mvsa" in items[0].fix_cmd
    assert items[1].fix_cmd == "scripts\\pdf.cmd x\\index.md --force"


def test_vergelijk_met_check_toont_gaten() -> None:
    import plan as plan_mod

    p = plan_mod.Plan()
    p.producten = [
        plan_mod.Product("vsa", "a/x.vsa", "a/x.vsa.mvsa", False, False, None, False),
        plan_mod.Product("vsa", "b/y.vsa", "b/y.vsa.mvsa", True, True, None, False),
    ]
    p.pdfs = [plan_mod.PdfItem("catalogus/c/index.md.pdf", "verouderd", md="catalogus/c/index.md")]
    alleen_plan, alleen_check = plan_mod.vergelijk_met_check(
        p, ["content-source/catalogus/a", "catalogus/d/z.mvsa"]
    )
    assert alleen_plan == ["catalogus/c"]
    assert alleen_check == ["catalogus/d"]


def test_pdf_lokaal_door_ci_telt_niet_als_te_maken(tmp_path, monkeypatch):
    monkeypatch.setenv("CI", "")
    monkeypatch.setenv("BIEB_PDF_LOKAAL", "")
    plan = pl.Plan()
    job = type("J", (), {"out_path": tmp_path / "index.md.pdf", "variants": [], "deps": [], "md_path": tmp_path / "index.md"})()
    pl.beoordeel_pdfs(plan, [job], tmp_path)
    assert [x.reden for x in plan.pdfs] == ["ci"]
    assert pl.aanvullend_werk(plan) == []
    assert not any("te maken" in r and " 1 te maken" in r for r in pl.samenvatting(plan))
