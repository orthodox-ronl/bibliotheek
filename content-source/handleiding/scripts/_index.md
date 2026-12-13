---
title: "Script-referentie"
linkTitle: "Scripts"
weight: 50
hide_page_list: true
---

# Script-referentie (man-pages)

Deze sectie beschrijft Windows-commando's (`.cmd`) in de repository-map
`bibliotheek`. Zet `.\scripts` op PATH, of roep `scripts\<naam>.cmd` aan
vanuit de repo-root.

**Bestand of map:** commando’s die op bronbestanden werken, nemen meestal
óf één bestand óf een map (recursief passende bestanden). Bij
`products`, `pdf.cmd`, `validate`, `layout`, `opkuisen` e.d. mag het
pad kort zijn (t.o.v. `content-source`, catalogus of koormappen); logs
tonen paden onder `content-source` zonder die prefix. Zie
[Invoer: bestand of map](invoer-bestand-of-map/).

## Nu beschikbaar in deze repo

| Commando | Wat het doet | Man-page |
| --- | --- | --- |
| *(conventie)* | Pad = één bronbestand of een map (recursief). | [Bestand of map](invoer-bestand-of-map/) |
| `h` | Overzicht van commando’s; `h <naam>` = `<naam> -h`. | [h](h/) |
| `validate` | Controleert catalogus-`.vsa` (en eventueel `.mvsa`) via de `vsa`-CLI. | [validate](validate/) |
| `check` | Preflight: validate + publicatiecontroles + Coria-fingerprints + Hugo-build. Maakt geen catalogusproducten en geen blad-PDF. Schrijft `data\check-fixlist.json`. | [check](check/) |
| `fix` | Auto-fixbare check-problemen afwerken (`--check` = eerst `check --strict`; `--dry-run` = alleen tonen). | [fix](fix/) |
| `build` | Bouwt de site naar `generated\site`. | [build](build/) |
| `serve` | Lokale preview op http://127.0.0.1:18732/ (niet 1313, niet 18731). | [serve](serve/) |
| `bekijk` | Als `serve`, maar dan met proefproducten van je gewijzigde `.mvsa`-bronnen, tot de CI-versie er is. | [bekijk](bekijk/) |
| `products` | Catalogus-afgeleiden bouwen (`--kinds vsa,mvsa,mscz,audio,lyrics,…` of `all`). | [products](products/) |
| `products-changed` | Alleen producten (+ koormap-`index.md.pdf`) voor git-gewijzigde bronnen onder `content-source` (missing+stale). | [products-changed](products-changed/) |
| `commit` | Commit gewijzigde bronnen onder catalogus + koormappen (geen afgeleiden); optioneel `--vsa` / `--mvsa` / `--mscz` / `--md` / `--tekstblad`, of `--all` (hele repo minus afgeleiden/product-JSON). | [commit](commit/) |
| `stage` | Zelfde selectie als `commit`, maar alleen `git add` (geen `-m`). | [stage](stage/) |
| `products --kinds vsa` | `{stam}.vsa.svg` + (met zetting) `{stam}.vsa.mvsa` bij catalogus-`.vsa`. | [products (vsa)](vsa-products/) |
| `products --kinds mscz` | `{stam}.mscz.mxl` bij basispartituur-`.mscz` (MuseScore, lokaal). | [products (mscz)](mscz-products/) |
| `products --kinds tekstblad` | Tekstblad-kind (blad-PDF via [pdf](pdf/)). | [products (tekstblad)](tekstblad-products/) |
| `taal` | Ontbrekende `taal` in de kop van `.vsa` / `.mvsa` invullen; ook via `check` en `fix`. | [taal](taal/) |
| `import-mvsa` | Maakt/vernieuwt bewerkvorm `{stam}.mscz.mvsa` naast een basispartituur-`.mscz` (alleen bestaande siblings, tenzij pad/`--create`). | [import-mvsa](import-mvsa/) |
| `products --kinds mvsa` | MXL, from-ir (+ optioneel SVG) bij catalogus-`.mvsa`. | [products (mvsa)](mvsa-products/) |
| `products --kinds audio` | Preview-`{stam}.{bron}.mp3` (Beluisteren). | [products (audio)](audio-products/) |
| `products --kinds lyrics` | `{stam}.….lyrics.txt` (zoektekst). | [products (lyrics)](lyrics-products/) |
| `build_zoek_index.py` | Bouwt `static\zoek\index.json`, de index achter [Zoeken](/overzichten/zoeken/) op de site, en `static\zoek\handleiding.json`, de index achter [Zoeken in de handleiding](/handleiding/start/zoeken-in-de-handleiding/) (draait ook in `check`, `products` en bij elke Pages-deploy). | [zoek-index](zoek-index/) |
| `build_inzet_melodie.py` | Zet de gegevens klaar voor de knop **Inzet** bij partituren en bij stukken met alleen een melodie (draait in `check`, `build`, `serve` en bij elke Pages-deploy). | [inzet-melodie](inzet-melodie/) |
| `build_scherm_svg.py` | Maakt de schermplaatjes van de eigen muziekrenderer voor de keuzes **Noten** en **Noten + VSA** in het {} -menu (onder `static/scherm/`, niet in git). Draait mee in `build`, `serve`, `check` en de Pages-bouw; `python scripts\build_scherm_svg.py --force` maakt alles opnieuw. |
| `branches-opruimen` | Verwijdert branches waarvan alle commits al in `development` of `main` zitten, lokaal en op GitHub. Zonder opties is het een proefrun (alleen tonen); `branches-opruimen ja` verwijdert echt. Dezelfde `.cmd` staat ook in VSA-tooling. | [branches-opruimen](branches-opruimen/) |
| `plan` | Toont leesbaar wat er per productstraat gemaakt gaat worden, zonder iets te wijzigen (`--lijst`, `--vergelijk`). | [plan](plan/) |
| `frontmatter-canoniek` | Haalt lege en niet-gedocumenteerde velden uit de frontmatter van `.vsa` / `.mvsa` (`--check`, `--in-place`). | [frontmatter-canoniek](frontmatter-canoniek/) |
| `layout` | Past de basispartituur-standaard toe op `.mscz` of `.mxl` (tooling-layoutprofiel `partituur`). | [layout](layout/) |
| `ensure-bibliotheek-id` | Zet of controleert de colofonregel `Bibliotheek-id:` op basispartituur-`.mscz`. | [ensure-bibliotheek-id](ensure-bibliotheek-id/) |
| `bump-vsa-tooling-pin` | Zet `vsa-tooling.pin` op de tip van VSA-tooling (productie-pin); commit/PR zelf. | [bump-vsa-tooling-pin](bump-vsa-tooling-pin/) |
| `opkuisen` | Herkomstanalyse + inhoudelijke opkuis (Capella/MusicXML/MuseScore); optioneel `--layout`. | [opkuisen](opkuisen/) |
| `cleanup-chained-products` | Verwijdert ketting-afgeleiden (`*.mvsa.mscz.mp3`, `*.mscz.mscz…`) en score-ir/from-ir op `.mscz`/`.vsa`; dry-run zonder `--apply`. | [cleanup-chained-products](cleanup-chained-products/) |
| `wis-producten` | Wist alle gegenereerde bestanden (products, meta, `index.md.pdf`) uit catalogus en koormappen; laat bronnen, `formules` en handmatige mappen staan; dry-run zonder `--apply`. | [wis-producten](wis-producten/) |
| `bieb accepteer` (`accept`) | Partituur/tekstblad opnemen onder een catalogus-id (Werkbank → Catalogus). | [bieb accepteer](bieb-accepteer/) |
| `bieb hernoem` (`rename`) | Catalogus-id hernoemen (zangstuk/variant/uitvoeringsvorm; map, stam, refs, koormap-slots). Id-vormen: slash, dash, pad, unieke suffix. | [bieb hernoem](bieb-hernoem/) |
| `bieb verwijder` (`delete`) | Catalogus-id wissen; dangling refs en koormap-slots rapporteren. | [bieb verwijder](bieb-verwijder/) |
| `bieb kopieer` (`copy`) | Uitvoeringsvorm kopiëren naar nieuw id (geen koormap-slot). | [bieb kopieer](bieb-kopieer/) |
| `update-werkvoorraad` | Tabel in `input\werkvoorraad.md` laten aansluiten op bestanden in `input\`. | [update-werkvoorraad](update-werkvoorraad/) |
| `werkbank-status` | Overzicht open werkbank-cases; schrijft `data\werkbank-status.json`. | [werkbank-status](werkbank-status/) |
| `lifecycle-grenzen` | Spaties/ruwe formats in catalogusmappen melden (optioneel `--fail`). | [lifecycle-grenzen](lifecycle-grenzen/) |
| `pdf.cmd` | Maakt `index.md.pdf` (+ translit-PDF’s) voor het download-icoon uit kale blad-SVG’s + Markdown-koppen (`pdf-bijelkaar` → compact). | [pdf](pdf/) |
| `pdf-opruimen` | Toont (of met `--apply` wist) blad-PDF’s die de bouw niet meer maakt, zoals `index.md.translit-ksl.pdf`. | [pdf-opruimen](pdf-opruimen/) |
| `r2-pdf-upload` | Blad-PDF’s naar R2: `production/` of `development/` (alleen diff); laadt `r2-env`. | [r2-pdf-upload](r2-pdf-upload/) |
| `r2-pdf-promote` | Noodmiddel: `development/` → `production/`, legen + leeg manifest. | [r2-pdf-promote](r2-pdf-promote/) |
| `r2-pdf-opschonen` | Optioneel: wis lokale blad-PDF’s die gelijk zijn aan `production/` (`--apply`). | [r2-pdf-opschonen](r2-pdf-opschonen/) |

Intern (geen apart gebruikerscommando): `python scripts\fingerprint_coria_mxl.py`
maakt `/mxl/c/<hash>.musicxml` en `data/coria-fp.json` voor **Oefenen** (♪).
Daarna `python scripts\probe_coria_fetch.py`: steekproef mscz/mvsa/vsa bij
Coria via **github.io** (geen raw); schrijft `base` in
`data/coria-public-base.json`. Legacy bladermap-SVG:
`python scripts\sync_oefenhoek_index.py --svg`. Dit alles wordt al door
`check` / `build` / `serve` aangeroepen.
`check_koormap_slot_links.py` controleert relatieve links in koormappen
(onderdeel van `check` / CI). `check_gebreken.py` controleert
gebreken-markering versus stempels op SVG/PDF (onderdeel van `check` /
CI). `check_vsa_products.py`, `check_mscz_products.py`,
`check_tekstblad_products.py`, `check_import_mvsa.py`,
`check_mvsa_products.py`, `check_audio_products.py` en
`check_lyrics_products.py` schrijven status-JSON (versheid /
importcontrole). `gebreken.py` zet of verwijdert SVG-stempels (ook als
nabewerking van `products`).

Detail: [scripts/README.md](https://github.com/orthodox-ronl/bibliotheek/blob/development/scripts/README.md)
in de repo.

## Nog niet in deze repo

| Commando (later) | Rol |
| --- | --- |
| `bieb zoek` | Zoeken van catalogus-ids op de commandoregel |

Een los Markdownblad naar PDF (`pdf` / `demo-pdf`), Capella-batch
(`capella-mxl-to-mscz`) en een zondag-sync uit `bron` zijn geen
commando’s van deze repository. Een koormap-blad is
[pdf](pdf/). Een catalogus-tekstblad is
[products (tekstblad)](tekstblad-products/). Een generieke `vsa pdf` hoort
in VSA-tooling.

{{< navbuttons "Werktrajecten|/handleiding/werktrajecten/" "Check|/handleiding/scripts/check/" >}}
