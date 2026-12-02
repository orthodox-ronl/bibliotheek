import r2_verouderde_sleutels as m


def test_sleutels_in_html():
    html = b'<a href="https://pub-x.r2.dev/production/catalogus/a/b/index.md.pdf">x</a> <a href="https://x/y.pdf">'
    assert m.sleutels_in_html(html) == {"production/catalogus/a/b/index.md.pdf"}


def test_verouderd_alleen_production_pdf_niet_in_gebruik():
    bucket = ["production/a.pdf", "production/b.pdf", "development/c.pdf", "production/d.txt"]
    assert m.verouderd(bucket, {"production/a.pdf"}) == ["production/b.pdf"]
