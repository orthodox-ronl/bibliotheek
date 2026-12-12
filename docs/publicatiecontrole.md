# Publicatiecontrole (bibliotheek)

Normatief consumer-beleid voor deze repo. Leesbare vorm voor beheerders:
[handleiding — Publicatiecontrole](../content-source/handleiding/start/publicatiecontrole.md)
(op de site na build/preview).

Tooling-conventie (naamgeving conversies):
[VSA-tooling — bestandsnaamgeving](https://orthodox-ronl.github.io/VSA-tooling/formats/canonical-checklists/#bestandsnaamgeving-conventie).

Ownership: sibling-namen, publicatie-/importcontroles en Hugo-CI horen
**hier**; geldigheid/conversie/layoutprofielen/formatcontracten in
[VSA-tooling](https://github.com/orthodox-ronl/VSA-tooling)
([contract-index](https://github.com/orthodox-ronl/VSA-tooling/blob/main/docs/formats/contract-index.md)
§Contract-skelet / C* / Dekkingsmatrix). Zie
[tooling-koppeling.md](tooling-koppeling.md) (§Canoniek in de catalogus =
tooling-contract **plus** deze publicatieregels).

## Terminologie

| Term                | Betekenis                                                              |
| ------------------- | ---------------------------------------------------------------------- |
| Versheidscontrole   | Sibling bestaat + herkomststempel past bij bron; meet/meldt alleen     |
| Publicatiecontrole  | Versheidscontrole op site-producten                                    |
| Importcontrole      | Versheidscontrole op bewerk-/importvorm                                |
| Contractcontrole    | Bestaande Coria-`.mxl` voldoet aan playback-checklist (`mxl validate`) |
| Geldigheidscontrole | `vsa validate` / `mvsa validate` / …                                   |
| Strengheid          | warn vs `--strict` / CI fail                                           |

## Naamgeving (doel)

| Rol       | Patroon                                                                                                                      |
| --------- | ---------------------------------------------------------------------------------------------------------------------------- |
| Bron      | `{stam}.{ext}` met één echte extensie: `.vsa` / `.mscz` / `.mvsa`                                                            |
| Afgeleide | `{stam}.{bron-ext}.{doel-ext}` — bijv. `.vsa.mxl`, `.vsa.svg`, `.vsa.mvsa`, `.vsa.mvsa.mxl`, `.mscz.mxl`, `.vsa.lyrics.txt` |
| Tekstblad | uitzondering: `{stam}.tekstblad.md` → `{stam}.tekstblad.scherm.html`                                                                 |

**Eén canonieke notatiebron per leaf:** niet tegelijk `.vsa` én `.mvsa`
én/of basis-`.mscz` in dezelfde uitvoeringsvorm-map. Optioneel
`{stam}.mscz.mvsa` blijft import-bewerkvorm bij een `.mscz`-bron;
`{stam}.mvsa.mscz` is product, geen tweede bron. Vervangen bron
archiveren onder `content-source/input/archief-bronnen/`. Contract:
[catalogus-notatiebron.md](catalogus-notatiebron.md).

**Geen product-van-product:**
 uit één bron komt hoogstens één laag
afgeleiden (`….mvsa.mp3`, `….mscz.mxl`, optioneel `….mvsa.mscz`). Niet
`….mvsa.mscz.mp3`, `….mscz.mscz…`, of Score-IR/from-ir rechtstreeks op
kale `.mscz`/`.vsa` (die horen bij `.mvsa`, inclusief afgeleide
`….vsa.mvsa`). Uitzondering: catalogus-`.vsa` mag schets-`….vsa.mvsa`
krijgen (`vsa mvsa`, T1); die schets geldt daarna als mvsa-bron voor
mxl/svg/IR/audio/lyrics. Bulk-`products` slaat afgeleide
`*.vsa.mscz` / `*.mvsa.mscz` over; een expliciet CLI-bestandspad mag wél.
Rommel opruimen: [`scripts/cleanup-chained-products.cmd`](../scripts/cleanup-chained-products.cmd).

Geen nieuwe `.print.mscz`: handmatige MuseScore-bladen = `{stam}.mscz` +
`manueel: true` op `index.md`.

Bestaande `*.print.*`-bladen (nu o.a. kleine intocht zo-wk-mg en moeder-godslied
ontslapen) zijn en blijven handmatig: de build tekent er niets van en maakt er
geen translit-plaatjes van; hun `.print.mscz.svg` moet op catalogus én
koormappen altijd zichtbaar zijn. Bij UI-tests altijd draaien (na `hugo -d public`):
`python scripts/ui_print_check.py public`. De CI draait dit ook, direct na de UI-tests
(zelfde blokkeerregel: alleen blokkerend als repositoryvariabele `UI_TESTS_BLOKKEREN` op "ja" staat).

**Gebreken-markering** (bibliotheek-laag, geen tooling-kale-SVG-norm):
frontmatter `gebreken` / `gebreken_toelichting` op leaf-`index.md`,
variant- of zangstuk-`_index.md` (overerving naar leaves). Effect op
schermbanner, SVG-stempel na `products`, watermark op `index.md.pdf` via
`pdf.cmd`. Controle: `check_gebreken.py` in `check`. Leesbaar:
[Status en check](../content-source/handleiding/publiceren/status-en-check.md);
look: [schermpartituur.md](specs/schermpartituur.md) §1.

## Publicatiecontroles

| Spoor                      | Bron                                                                                      | Sibling                                                                                                                                                                                                            | Status in deze repo                                                                                                                              |
| -------------------------- | ----------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| VSA                        | `.vsa`                                                                                    | `.vsa.mxl` (**verplicht**, Coria / Oefenen, mono) + `.vsa.svg` (+ optioneel translit); schets-`.vsa.mvsa` via T1 (`formule:` / soort+toon; geen default → soft skip; check eist `.vsa.mvsa` alleen bij gekozen template); geen verplichte `.vsa.pdf` | **Actief** (`products --kinds vsa` / `check_vsa_products`; cascade mvsa-producten op de schets; translit-SVG via sync, check eist die nog niet)  |
| Lyrics (zoektekst)         | `.vsa` / `.mvsa` / `.mscz`                                                                | `.vsa.lyrics.txt` / `.mvsa.lyrics.txt` / `.mscz.lyrics.txt` + source-sha                                                                                                                                           | **Actief** (`products --kinds lyrics` / `check_lyrics_products`)                                                                                 |
| Partituur (mscz)           | `.mscz`                                                                                   | `.mscz.mxl` + partituur-sha (geen `.mscz.svg` meer, geen verplichte `.mscz.pdf`)                                                                                   | **Actief** (`products --kinds mscz` / `check_mscz_products`)                                                                                     |
| Tekstblad                  | `.tekstblad.md`                                                                           | geen verplichte product-PDF; blad = `index.md.pdf` uit de `.md`                                                                                                                                                    | **Actief** (`check_tekstblad_products` = bron aanwezig; `pdf.cmd`)                                                                               |
| Import (bewerkvorm)        | `.mscz`                                                                                   | `.mscz.mvsa` + partituur-sha (optioneel)                                                                                                                                                                           | **Actief** (`import-mvsa` / `check_import_mvsa`; alleen bestaande paren)                                                                         |
| mvsa (canonieke of schets) | `.mvsa` / afgeleide `.vsa.mvsa`                                                           | `.mvsa.mxl` + `.from-ir.musicxml` + source-sha; geen `.mvsa.svg` (de eigen muziekrenderer tekent het plaatje); geen verplichte `.mvsa.pdf`                        | **Actief** (`products --kinds mvsa` / cascade vanuit vsa / `check_mvsa_products`; translit-SVG via sync, check eist die nog niet)                |
| Score-IR (Inzet-knop)      | `.mvsa` / `.vsa.mvsa`                                                                     | `.mvsa.from-ir.musicxml`                                                                                                                                                                   | **Actief** (`products --kinds mvsa` / `check`). Scherm: standaard SVG; Noten/Noten + VSA komen uit de muziekrenderer bij de bouw. `.mvsa.svg` alleen scherm-fallback; check eist die SVG niet als from-ir geldig is. |
| Audio (preview)            | `.mvsa` / `.mscz` / `.vsa` (incl. `.vsa.mvsa`)                                            | `.mvsa.mp3` / `.mscz.mp3` / `.vsa.mp3` / `.vsa.mvsa.mp3` + stamp                                                                                                                                                   | **Actief** (`products --kinds audio` / cascade / `check_audio_products`)                                                                         |
| Coria-contract             | bestaande `.vsa.mxl` (mono) / `.mscz.mxl` / `.mvsa.mxl` (satb, incl. `….vsa.mvsa.mxl`) | `mxl validate` (mono / satb)                                                                                                                                                                                       | **Actief** (`check_mxl_playback_contract`)                                                                                                       |
| VSA-SVG (legacy pad)       | `.vsa`                                                                                    | `static/vsa/bladermap/….svg`                                                                                                                                                                                       | **Legacy**; scherm gebruikt sibling `.vsa.svg` (zie VSA hierboven). Optioneel nog `python scripts\sync_oefenhoek_index.py --svg`                 |

CI genereert geen MuseScore-/audio-producten, geen product-PDF’s en geen sibling-SVG
(`.vsa.svg`); partituren (`.mvsa`) tekent de eigen muziekrenderer bij het bouwen. Een ontbrekende of
verouderde mp3 of `.mscz.mxl` is in de CI alleen een melding. Wel, vóór Hugo, een legacy bladermap-plaatje
uit `.vsa` (`python scripts\sync_oefenhoek_index.py --svg`) voor het geval de sibling-SVG nog
ontbreekt. Het scherm gebruikt de sibling. Koormap-blad
`index.md.pdf` hoort niet bij `products.cmd`: lokaal eerst
`scripts/products.cmd` (verse sibling-SVG’s), daarna `scripts/pdf.cmd`.
Blad-PDF’s niet in git; de Pages-workflow bouwt ze en zet op `development`
de diff op R2 `development/`, op `main` de volledige set op
`production/` ([pdf-r2.md](plans/pdf-r2.md)). Op main geen getrackte
blad-PDF’s. `pdf.cmd` gebruikt bij voorkeur die
product-SVG’s;
ontbreekt of is de SVG verouderd (stamp), dan exporteert het lokaal
opnieuw. Wel in `check` (`check_index_md_pdf.py`): ontbrekend of ouder
dan Markdown, notatiebron of product-SVG is een waarschuwing lokaal,
een fout met `--strict` / in CI / op `main`. Zelfde run schrijft
optioneel `index.md.translit-latn.pdf` / `index.md.translit-cyrl.pdf`
en bij gemengd blad ook `index.md.translit-beide.pdf`
(uit translit-SVG’s; check eist die nog niet).
Op de site volgt het **download-icoon** de translit-knoppen (geen knop →
`index.md.pdf`; Ксл→Latn of Nls→Кирл → bijbehorende translit-PDF; beide knoppen →
`translit-beide.pdf` als die er is). Het scherm toont
de sibling-SVG’s (niet Noten/Noten + VSA).
Importcontrole eist **geen** `.mscz.mvsa` bij elke partituur —
alleen dat bestaande siblings vers zijn. Audio eist wél een `.mp3` bij elke
canonieke `.mvsa` / basis-`.mscz` / `.vsa` (buiten handmatige mappen).
Contractcontrole faalt als een bestaande Coria-`.mxl` de checklist niet haalt;
fix lokaal met `scripts\products.cmd --kinds mscz,mvsa,vsa --only-invalid`.

Oude bestandsnaam: `docs/productgates.md` (stub blijft als doorverwijzing).

## Genereren (`products.cmd`)

Lokaal (niet in CI; MuseScore alleen op de pc van de beheerder): [`scripts/products.cmd`](../scripts/products.cmd) —
wrapper over alle product-sporen (vsa, mscz, tekstblad, mvsa, import, audio,
lyrics). Default-condities: **missing ∪ stale ∪ invalid** (`mxl validate` op
Coria-siblings). Ontbreekt het brontype voor een spoor, dan skip (geen fout).
Map-scan gebruikt alleen canonieke bronnen (geen `*.mvsa.mscz` als
basis-`.mscz`). `--kinds` is focus/uitsluiting, geen “vertel welke bronnen
bestaan”. Opties:
`--dry-run`, `--force`, `--only-missing` / `--only-stale` / `--only-invalid`,
`--reasons`, `-v` / `--verbose` (standaard beknopte log + eind-samenvatting
bij fouten; zonder verbose krijgt de tooling `--quiet`). Na een geslaagde
run (niet `--dry-run`) vernieuwt `products.cmd` ook de Coria-fingerprints
(`fingerprint_coria_mxl.py`) voor **Oefenen** (tip-icoon **♪**).

### Architectuur (orthogonaal)

Alle sporen delen één schil in [`scripts/product_kind.py`](../scripts/product_kind.py)
(`run_kind`: collect → `need_regen` → MuseScore-gate → sync). Per kind blijft
alleen bron-selectie en generatie in `sync_*_products` / `sync_import_mvsa`.
Gebruikerscommando: alleen [`scripts/products.cmd`](../scripts/products.cmd)
(`--kinds …`); geen aparte `*-products.cmd`. Binnen vsa/mscz/mvsa: **per
slot** alleen wat stale is (aparte tooling-CLI’s; geen atomair
`… products` dat mp3/pdf/mscz meeneemt). Products-meta
`{bron}.products-meta.json` (snelle versheid; stamp-fallback zonder meta).
Volgorde kinds: notatie (vsa/mscz/tekstblad/mvsa) vóór import/audio/lyrics;
lyrics bij `.mscz` zorgt zonodig eerst voor verse `.mscz.mxl`. Pagina-PDF:
eerst products (SVG), dan [`pdf.cmd`](../scripts/pdf.cmd). `check_*` blijft
apart (status-JSON) maar hergebruikt `collect` en productpaden.

Leesbare HOW: [handleiding — Publicatiecontrole](../content-source/handleiding/start/publicatiecontrole.md#producten-opnieuw-genereren--productscmd).
