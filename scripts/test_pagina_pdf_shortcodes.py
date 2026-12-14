"""Pagina-PDF: niet-afgesloten ``bieb`` is een fout; HTML-commentaar telt niet."""

import pytest

import index_md_pdf as pdf

ID = "tropaar/zondag-toon-3/groningen"


def test_bieb_zonder_afsluiting_is_een_fout_met_regel_en_oplossing():
    tekst = f'---\ntitle: "x"\n---\n\n## Kop\n\n{{{{< bieb id="{ID}" >}}}}\n'
    with pytest.raises(ValueError) as fout:
        pdf.parse_page_flows(tekst)
    melding = str(fout.value)
    assert "regel 7" in melding
    assert f'{{{{< bieb id="{ID}" />}}}}' in melding


def test_html_commentaar_wordt_niet_afgedrukt_en_zet_shortcodes_uit():
    tekst = (
        "<!-- {{< pdf-bijelkaar >}} -->\n\n"
        f'{{{{< bieb id="{ID}" />}}}}\n\n'
        "<!--\nnotitie\n-->\n"
    )
    flows = pdf.parse_page_flows(tekst)
    items = [item for flow in flows for item in flow.items]
    assert len(items) == 1
    assert isinstance(items[0], pdf.MusicItem)
    assert items[0].compact is False
