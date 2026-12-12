---
title: "Publicatiecontrole en bestandsnamen"
linkTitle: "Publicatiecontrole"
weight: 25
aliases:
  - /handleiding/start/productgates/
---

# Publicatiecontrole en bestandsnamen

Deze pagina is de **specificatie** voor afgeleide bestanden in de
bibliotheek: hoe ze heten, welke bron ze bijhouden, en wat CI controleert.
Doelgroep: beheerder (MuseScore en Windows-cmd; geen programmeur).

Organisatie-termen (`zangstuk-id` → `variant-id` → `uitvoeringsvorm-id` →
`representatie-id`): glossary in
[bron](https://github.com/orthodox-ronl/bron/blob/main/docs/specs/terminologie.md).
Naamgevingsconventie voor conversies (tooling):
[canonieke checklists — bestandsnaamgeving](https://orthodox-ronl.github.io/VSA-tooling/formats/canonical-checklists/#bestandsnaamgeving-conventie).

{{< cue >}}
- **Bron** = één echte extensie: `{stam}.vsa`, `{stam}.mscz`, `{stam}.mvsa`
- **Afgeleide** = `{stam}.{bron-extensie}.{doel-extensie}` —
  bijv. `{stam}.vsa.svg`, `{stam}.vsa.mvsa`, `{stam}.mscz.mxl`,
  `{stam}.vsa.lyrics.txt`
- **Publicatiecontrole** = versheidscontrole op site-producten (sibling +
  herkomststempel); CI genereert die niet, jij wel lokaal (de blad-PDF's bouwt
  GitHub wel zelf)
- **Gebreken** = `gebreken: true` op catalogus-leaf of variant-/zangstuk-`_index`
  (overerving; rode stempel op scherm/SVG/PDF) — zie
  [Status en check](/handleiding/publiceren/status-en-check/); niet hetzelfde
  als publicatiestatus of manueel
- **Handmatig** = `manueel: true` op `index.md` (vervangt het
  oude `.print.mscz`-spoor)
{{< /cue >}}

## Controles (terminologie)

| Term                    | Betekenis                                                                                                        |
| ----------------------- | ---------------------------------------------------------------------------------------------------------------- |
| **Versheidscontrole**   | Meet en meldt of een sibling bestaat en of de herkomststempel (sha) bij de bron past. Regenereren doet dit niet. |
| **Publicatiecontrole**  | Versheidscontrole op **site-producten** (PDF, Coria-`.mxl`, …).                                                  |
| **Importcontrole**      | Versheidscontrole op een **bewerk-/importvorm** (bijv. sibling `.mscz.mvsa`).                                    |
| **Contractcontrole**    | Meet of een bestaande Coria-`.mxl` de playback-checklist haalt (`mxl validate`).                                 |
| **Geldigheidscontrole** | Bron geldig / formaat-check (`vsa validate`, `mvsa validate`, …).                                                |
| **Strengheid**          | Beleid op die controles (lokaal waarschuwen vs `--strict` / CI falen) — geen apart functietype.                  |

Een **publicatiecontrole** in `check` / GitHub Actions doet dit:

1. Zoek canonieke **bronbestanden** in `content-source\catalogus\`.
2. Eis dat de bijbehorende **afgeleide** (sibling) bestaat.
3. Eis dat de afgeleide een **herkomststempel** heeft die bij de huidige
   bron past (geen verouderd of “leeg” product).

Daarna volgt de **contractcontrole** op bestaande Coria-`.mxl`
(`scripts\check_mxl_playback_contract.py`): M2/M8, Coria-importer-tags en
meta. Faalt die, vernieuw lokaal met
`scripts\products.cmd --kinds mscz,mvsa,vsa --only-invalid`.

Faalt een versheidscontrole, dan vernieuw je lokaal met het product-commando
en commit je bron **en** afgeleide samen. De build op GitHub **schrijft geen**
MuseScore- of MusicXML-producten opnieuw.

## Producten (opnieuw) genereren — `products.cmd`

Eén wrapper voor **alle** product-sporen (inclusief audio en lyrics). Zoekt
**recursief** onder een map naar bronbestanden (`.vsa`, `.mscz`, `.mvsa`, …)
of werkt één opgegeven bronbestand af, en runt de bijbehorende pijplijnen.

Past het brontype niet bij een spoor (bijvoorbeeld een `.mvsa` bij het
mscz-spoor), dan wordt dat spoor **overgeslagen**. Dat is geen fout: je hoeft
`--kinds` niet te zetten om te zeggen dat andere bronnen ontbreken.

**Default-condities** (alle drie tegelijk): het product **ontbreekt**, is
**verouderd** (herkomststempel past niet bij de bron), of is **ongeldig**
(Coria-MXL faalt `mxl validate`). Gebruik `--force` om álles opnieuw te
maken.

```cmd
cd /d C:\Git\orthodox-ronl\bibliotheek

REM Hele bibliotheek: missing + stale + invalid (alle kinds)
scripts\products.cmd

REM Eerst kijken zonder te schrijven
scripts\products.cmd --dry-run

REM Eén .mvsa: mvsa + audio + lyrics e.d.; mscz/import slaan over
scripts\products.cmd content-source\catalogus\alleluia\toon-1-kiev\groningen\alleluia-toon-1-kiev-groningen.mvsa

REM Alleen één bladermap, alleen partituur + audio (focus)
scripts\products.cmd content-source\catalogus\trisagion --kinds mscz,audio

REM Uitgebreide log (per stap / tooling-uitvoer)
scripts\products.cmd --verbose
```

Standaard is de log **beknopt**: voortgang per kind, en bij fouten een
rode regel met korte reden plus `Oplossing: …`. Aan het eind van een run
met mislukte kinds staat `=== Samenvatting products ===` met alle
mislukte paden. Met `--verbose` (of `-v`) zie je weer elke exportstap
(`mxl`, `svg`, `Meta: …`). Zonder `--verbose` roept bibliotheek de
tooling met `--quiet` aan.

| Optie                             | Betekenis                                                                                                                                                                                                  |
| --------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `--kinds LIST`                    | Focus: alleen deze kinds (`vsa`, `mscz`, `tekstblad`, `mvsa`, `import`, `audio`, `lyrics`, of `all`). Default `all`. Niet nodig om “ontbrekende” brontypen uit te sluiten — die sporen slaan vanzelf over. |
| `--dry-run`                       | Toon wat zou gebeuren, schrijf niet                                                                                                                                                                        |
| `--force`                         | Alles onder de root opnieuw (negeert condities)                                                                                                                                                            |
| `--only-missing`                  | Alleen als het productbestand ontbreekt                                                                                                                                                                    |
| `--only-stale`                    | Alleen als de stempel niet meer bij de bron past                                                                                                                                                           |
| `--only-invalid`                  | Alleen als Coria-`.mxl` de checklist faalt (`mxl validate`)                                                                                                                                                |
| `--reasons missing,stale,invalid` | Expliciete subset (niet met `--only-*`)                                                                                                                                                                    |
| `-v`, `--verbose`                 | Uitgebreide logging (per stap en tooling-uitvoer). Standaard uit.                                                                                                                                          |

Na een geslaagde run (niet bij `--dry-run`) vernieuwt `products.cmd` ook
de Coria-fingerprints voor **Oefenen** (tip-icoon **♪**).

Alias: `scripts\products.cmd --kinds all` = `products.cmd --kinds all …`.
Met `--kinds` beperk je welke sporen draaien (zelfde flags). Geen passende
bron voor een kind = overslaan (geen fout). Audio en lyrics zijn gewone
kinds, geen uitzondering. Er zijn geen aparte `vsa-products.cmd`-wrappers
meer.

Binnen vsa/mscz/mvsa maakt `products` alleen **wat verouderd of
ontbreekt** (aparte tooling-commando’s per bestandstype, bijv. alleen
MXL of alleen SVG). Bij `all` komen notatie-kinds vóór audio/lyrics;
lyrics bij een `.mscz` maakt zonodig eerst `.mscz.mxl`. Pagina-PDF
(`index.md.pdf`): eerst `products` (sibling-SVG’s), daarna
[pdf](../../scripts/pdf/).

**Alleen wat je net in git wijzigde** (sneller, kleinere commits):
`scripts\products-changed.cmd`. Dat pakt gewijzigde catalogusbronnen
onder `content-source` met condities missing+stale (geen invalid), en
gewijzigde koormap-`index.md` via [pdf](../../scripts/pdf/). Eerst
kijken: `scripts\products-changed.cmd --dry-run`. Man-page:
[products-changed](../../scripts/products-changed/).

**Alles wat `check --strict` nog als auto-fixbaar ziet** (vaak stale
blad-`index.md.pdf`): `scripts\fix.cmd --check --dry-run` toont de
lijst; `scripts\fix.cmd --check` werkt hem af. Man-page:
[fix](../../scripts/fix/).

Contract-ongeldigheid geldt voor **`.mscz.mxl` / `.mvsa.mxl`** (ook
`.vsa.mvsa.mxl`; profiel satb). Een oude `.vsa.mxl` wordt niet meer gemaakt;
ligt er nog een, dan wordt die als mono gecontroleerd. PDF, mp3, lyrics en tekstblad kennen geen aparte
contract-gate in deze stap — daar tellen missing/stale (en `--force`).

## Bestandsnamen (doelvorm)

### Stam

De **publicatiestam** is de bestandsnaam zonder extensies:

`{zangstuk-id}-{variant-id}-{uitvoeringsvorm-id}`

Alleen kleine letters, cijfers, `_` en `-` — **geen spaties**.
Voorbeeld: `trisagion-8a-nederlands-hemelum`. Is het variant-id `default`,
dan valt dat uit de stam weg: `onze-vader-hemelum`.

### Bron versus afgeleide

| Rol           | Patroon                                  | Voorbeelden                                                                |
| ------------- | ---------------------------------------- | -------------------------------------------------------------------------- |
| **Bron**      | `{stam}` + **één** echte extensie        | `….vsa`, `….mscz`, `….mvsa`                                                |
| **Afgeleide** | `{stam}.{bron-extensie}.{doel-extensie}` | `….vsa.svg`, `….mscz.svg`, `….mscz.mxl`, `….mvsa.mscz`, `….vsa.lyrics.txt` |

Het **laatste** segment is wat programma’s als bestandstype zien (`.mxl`,
`.pdf`, `.mscz`, …). Het middelste segment zegt **uit welke bron** het
product komt. Zo botsen een Coria-bestand uit VSA en een Coria-bestand uit
een MuseScore-partituur nooit op dezelfde korte naam.

**Geen tweede laag:** maak geen afgeleide *van* een afgeleide
(`….mvsa.mscz.mp3`, `….mscz.mscz…`). Score-IR en from-ir MusicXML horen
alleen bij een canonieke `.mvsa` (Inzet-knop); bij alleen een
basis-`.mscz` is het schermbeeld de `.mscz.svg` (of `-1.svg`, `-2.svg`,
…). Zie [cleanup-chained-products](../../scripts/cleanup-chained-products/).

Deze regel sluit aan bij VSA-tooling (`stem.brontype.doeltype`). In de
bibliotheek is die vorm **normatief voor nieuwe en vernieuwde producten**.

### Tekstblad (uitzondering)

Liturgische tekst/dialoog is Markdown, maar een kale `.md` is te breed
(Hugo-pagina’s zijn ook `.md`). Daarom blijft het inhoudstype in de naam:
`{stam}.tekstblad.md`. Blad voor het **download-icoon**:
`index.md.pdf` via `pdf.cmd` (rechtstreeks uit die bron). Geen
verplichte product-`.tekstblad.pdf` meer; geen Coria uit dit spoor.

### Wat geen bron is

- `{stam}.vsa.svg`, `{stam}.mscz.mxl`, … — altijd **afgeleide**; niet
  terug importeren om te “layouten”.
- `{stam}.mvsa.mscz` / `{stam}.vsa.mscz` — optioneel *één* product naast
  `.mvsa`/`.vsa`, maar **geen** bron voor een map-brede `products`-run
  (wel als je dat bestand expliciet als pad doorgeeft).
- `{stam}.mscz.score-ir.json` / `{stam}.mscz.from-ir.musicxml` — horen
  niet bij basis-`.mscz`; opruimen met
  [cleanup-chained-products](../../scripts/cleanup-chained-products/).
- Bestanden onder `content-source\input\` — werkvoorraad, geen publicatiebron.

## Publicatiesporen en publicatiecontroles

Elke bladermap onder `content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>\`
heeft voor **notatie** precies **één** canonieke bron: `{stam}.vsa` of
`{stam}.mvsa` of `{stam}.mscz` — niet twee of drie tegelijk. Het
publicatiespoor volgt uit dat brontype. Optioneel ernaast: afgeleiden
van die bron, bij `.mscz` een import-`.mscz.mvsa`, en eventueel een
tekstblad. Agent-contract:
[`docs/catalogus-notatiebron.md`](https://github.com/orthodox-ronl/bibliotheek/blob/development/docs/catalogus-notatiebron.md).
Vervangen MuseScore-bron bewaren in
`content-source\input\archief-bronnen\` (alleen het bronbestand).

| Spoor (brontype)          | Canonieke bron                                   | Verwachte afgeleiden (doelvorm)                                                                                                                               | Stamp in afgeleide                                                      | Lokaal maken                                                | Publicatiecontrole                                                |
| ------------------------- | ------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------- | ----------------------------------------------------------- | ----------------------------------------------------------------- |
| **vsa**                   | `{stam}.vsa`                                     | `{stam}.vsa.svg` (scherm); schets-`{stam}.vsa.mvsa` via T1 (`formule:` / soort+toon; geen default → soft skip; check eist `.vsa.mvsa` alleen bij gekozen template); optioneel translit-SVG’s; **geen** `{stam}.vsa.mxl` / geen verplichte `.vsa.pdf`. Cascade: producten op de schets alsof die `.mvsa` de bron is | `vsa-source-sha256` / products-meta van de `.vsa`                       | `scripts\products.cmd --kinds vsa`                          | **Actief:** `check_vsa_products`                                  |
| **lyrics** (zoektekst)    | `{stam}.vsa` / `.mvsa` / `.mscz`                 | `{stam}.vsa.lyrics.txt` / `.mvsa.lyrics.txt` / `.mscz.lyrics.txt`                                                                                             | `vsa-source-sha256` van de bron (`kind` = `vsa` / `mvsa` / `partituur`) | `scripts\products.cmd --kinds lyrics`                       | **Actief:** `check_lyrics_products`                               |
| **mscz** (basispartituur) | `{stam}.mscz`                                    | `{stam}.mscz.mxl`, `{stam}.mscz.svg` (scherm; geen verplichte `.mscz.pdf`; geen translit-SVG via bibliotheek-products)                                        | `vsa-partituur-sha256` van de `.mscz`                                   | `scripts\products.cmd --kinds mscz`                         | **Actief:** `check_mscz_products`                                 |
| **import** (bewerkvorm)   | `{stam}.mscz`                                    | `{stam}.mscz.mvsa` (optioneel)                                                                                                                                | `vsa-partituur-sha256` in commentaren                                   | `scripts\import-mvsa.cmd`                                   | **Actief:** `check_import_mvsa` (alleen bestaande siblings)       |
| **mvsa**                  | `{stam}.mvsa` of afgeleide `{stam}.vsa.mvsa`     | `{stam}.mvsa.mxl`, `{stam}.mvsa.from-ir.musicxml`; `{stam}.mvsa.svg` optioneel bij geldige from-ir; optioneel translit-SVG’s (zelfde matrix als vsa; check eist die nog niet; geen verplichte `.mvsa.pdf`) | `vsa-source-sha256` van die `.mvsa`                                     | `scripts\products.cmd --kinds mvsa` (of cascade vanuit vsa) | **Actief:** `check_mvsa_products`                                 |
| **audio** (preview)       | `{stam}.mvsa` / `.mscz` / `.vsa` (incl. `.vsa.mvsa`) | `{stam}.mvsa.mp3` / `.mscz.mp3` / `.vsa.mp3` / `.vsa.mvsa.mp3`                                                                                            | hash van die bron in het mp3                                            | `scripts\products.cmd --kinds audio` (of cascade vanuit vsa) | **Actief:** `check_audio_products`                               |
| **tekstblad**             | `{stam}.tekstblad.md`                            | geen verplichte product-PDF; blad = `index.md.pdf`                                                                                                            | —                                                                       | `scripts\pdf.cmd`                                           | **Actief:** `check_tekstblad_products` (bron)                     |
| **Coria-contract**        | bestaande `.mscz.mxl` / `.mvsa.mxl` (incl. `….vsa.mvsa.mxl`; een oude `….vsa.mxl` wordt niet meer gemaakt) | (geen nieuw bestand; checklist op de sibling)                                                                                            | —                                                                       | `scripts\products.cmd --kinds mscz,mvsa,vsa --only-invalid` | **Actief:** `check_mxl_playback_contract`                         |

**Catalogus-id** (`zangstuk/variant/uitvoeringsvorm`) hoort op elk
menselijk leesbaar blad (PDF / MuseScore-colofon). Scripts geven dat
expliciet door (`--catalogus-id`); pad-raden is alleen fallback in de
tooling.

### Handmatige artefacten (vervangt `.print.mscz`)

Vroeger markeerde de bestandsnaam **`.print.mscz`** een MuseScore-blad
buiten de automatische keten. Die pseudo-extensie past **niet** in de
regel “bron = één echte extensie”.

**Doelvorm:**

1. Het MuseScore-bestand heet gewoon `{stam}.mscz`.
2. Op de bladermap-`index.md` staat:

```yaml
manueel: true
```

3. PDF (en eventuele Coria-`.mxl`) houd je zelf bij als
   `{stam}.mscz.pdf` / `{stam}.mscz.mxl` (of legacy korte namen tot
   migratie). Publicatiecontroles **slaan** zulke mappen over.

**Nog in de repo:** enkele legacy-bestanden `*.print.mscz`. Die blijven
herkend tot ze hernoemd zijn; nieuwe bladen krijgen geen `.print.` meer
in de naam.

## Herkomststempels (waarom CI “stale” zegt)

De publicatiecontrole kijkt niet naar de klok van het bestand, maar naar
een hash in het product (bij PDF/MXL in metagegevens; bij mp3 in ID3-tags):

| Veld                   | Betekenis                                                                                  |
| ---------------------- | ------------------------------------------------------------------------------------------ |
| `vsa-source-sha256`    | Hash van de tekstbron (`.vsa` / tekstblad-`.md` / `.mvsa`)                                 |
| `vsa-source-kind`      | Welk brontype (`vsa`, `tekstblad`, `mvsa`, `partituur`, …)                                 |
| `vsa-partituur-sha256` | Hash van de basispartituur-`.mscz` (ook in import-`.mscz.mvsa`-commentaren en `.mscz.mp3`) |
| `vsa-generated-at`     | Wanneer het product is gemaakt (informatief)                                               |

Ontbreekt de stamp, of wijkt de hash af van de huidige bron → **unstamped**
of **stale**. Ontbreekt het sibling-bestand → **missing**.

## Wat `check` en CI doen

| Stap                                                       | Lokaal `check`                       | Pages-CI                     |
| ---------------------------------------------------------- | ------------------------------------ | ---------------------------- |
| Geldigheidscontrole (`vsa validate`) op bibliotheek        | ja                                   | ja                           |
| Publicatiecontrole VSA (`.vsa` ↔ MXL/PDF/SVG)              | waarschuwing; met `--strict` fout    | fout (`--fail`)              |
| Publicatiecontrole partituur (`.mscz` ↔ MXL/SVG)           | waarschuwing; met `--strict` fout    | fout (`--fail`)              |
| Publicatiecontrole tekstblad (`.tekstblad.md` ↔ PDF)       | waarschuwing; met `--strict` fout    | fout (`--fail`)              |
| Importcontrole (bestaande `.mscz.mvsa` ↔ `.mscz`)          | waarschuwing; met `--strict` fout    | fout (`--fail`)              |
| Publicatiecontrole mvsa (`.mvsa` ↔ MXL/PDF/SVG)            | waarschuwing; met `--strict` fout    | fout (`--fail`)              |
| Publicatiecontrole audio (`.mvsa`/`.mscz`/`.vsa` ↔ `.mp3`) | waarschuwing; met `--strict` fout    | fout (`--fail`)              |
| Legacy bladermap-SVG uit `.vsa`                            | vernieuwen (`python scripts\sync_oefenhoek_index.py --svg`) | vernieuwen (geen stamp-fail) |
| Koormap-/catalogus-blad `index.md.pdf`                     | waarschuwing; met `--strict` fout    | fout (`--fail`)              |
| Coria-fingerprints + Hugo                                  | ja                                   | ja                           |

CI **genereert geen** MuseScore-/audio-producten, geen product-PDF's en geen sibling-SVG
(`.vsa.svg` / `.mvsa.svg` / translit-SVG). Vernieuw die lokaal
(`products --kinds all`, of apart `products --kinds vsa`, `mscz`,
`tekstblad`, `mvsa`, `audio`, eventueel `import-mvsa`) en commit
siblings mee. Het scherm toont standaard `{stam}.vsa.svg` of
`{stam}.mvsa.svg`. Met actieve translit-icoonknop in de navigatie: de
sibling `.translit-latn.svg` / `.translit-cyrl.svg` / (hybride)
`.translit.svg` (zelfde `products`-run). Zolang de kale `.vsa.svg`
ontbreekt, vult
`python scripts\sync_oefenhoek_index.py --svg` een legacy-plaatje onder
`static\vsa\bladermap\` (geen stempel, geen “stale”-fout).

Het blad `index.md.pdf` is geen catalogus-sibling. `products` maakt
het niet. **Volgorde:** eerst `scripts\products.cmd` (verse
sibling-SVG’s), daarna `scripts\pdf.cmd`. Die PDF-run schrijft ook
`index.md.translit-latn.pdf` / `index.md.translit-cyrl.pdf` waar de bron
dat vraagt. Ontbreekt of is een sibling-SVG verouderd, dan helpt
`pdf.cmd` lokaal bij — dat vervangt `products` niet. `check`
controleert of de **basis**-`index.md.pdf` er is en niet ouder is dan
de Markdown, de notatiebron of de product-SVG; translit-PDF’s eist
`check` nog niet. Bij `pdf-bijelkaar` maakt `pdf.cmd` een tijdelijke
compacte SVG; `{stam}.mvsa.svg` blijft het gewone webplaatje. Commit
de blad-PDF’s mee, anders toont het **download-icoon** niet (of mist de
translit-variant) en faalt `check --strict` zonder basis-PDF.

Op bibliotheek-bladermappen: icoon **♪** (linksboven op de partituur)
opent **Oefenen** en **Beluisteren** (Beluisteren bij elke bron met
passende `.mp3`). **Oefenen** volgt dezelfde translit-stand als de
navigatieknoppen: uit → gewone Coria-`.mxl`; Ксл→Latn, Nls→Кирл of beide aan →
sibling `…translit.mxl` (geen aparte keuzelijst daarvoor). Icoon **{}**
(rechtsboven) heeft de standen van het stuk: **VSA** (streepjesnotatie),
**Noten** en **Noten + VSA** (eigen muziekrenderer); de keuze geldt voor de
hele pagina. Welke stand eerst zichtbaar is, staat in `weergave: vsa` of
`weergave: partituur` bovenin de `index.md` van de uitvoeringsvorm (zonder die
regel: VSA als die er is, anders Noten). Alleen in de catalogus staat in **{}**
ook **Bronnen** (het echte `.vsa`- en `.mvsa`-/`.vsa.mvsa`-bestand als tekst).
MuseScore-plaatjes staan niet op de site, behalve een handgemaakt print-blad.
In de navigatie: **download-icoon** (volgt translit-stand en schermstand) en icoonknoppen **Ксл→Latn**
en **Nls→Кирл**. Bij
alleen een `.mscz` (geen VSA-tekst) ontbreekt **Bronnen** in **{}**.

## Legacy-namen (nog toegestaan tot migratie)

Zolang er in één bladermap **hoogstens één** PDF of Coria-`.mxl` van een
bepaald type is, kunnen oude namen nog voorkomen. Nieuwe of vernieuwde
producten gebruiken de doelvorm hierboven.

| Legacy                                          | Betekenis / migratie                                             |
| ----------------------------------------------- | ---------------------------------------------------------------- |
| `{stam}.mxl` / `{stam}.pdf` naast `{stam}.mscz` | Impliciet partituur → doel `{stam}.mscz.mxl` / `{stam}.mscz.pdf` |
| `{stam}.partituur.mxl` / `{stam}.partituur.pdf` | Oude representatie-id in de naam → zelfde doelvorm met `.mscz.`  |
| `{stam}.print.mscz`                             | → `{stam}.mscz` + `manueel: true`                                |
| `{stam}.print.pdf`                              | → `{stam}.mscz.pdf` (handmatig)                                  |
| `{stam}.vsa.mxl`                                | **Wordt niet meer gemaakt** — Coria-MXL van een `.vsa` is `{stam}.vsa.mvsa.mxl` |

Zodra twee producten van hetzelfde type in één map moeten, is de
expliciete `{stam}.{bron-extensie}.{doel-extensie}`-vorm **verplicht**
(geen stille overwrite van een korte naam).

## Voorbeelden

Alleen `.vsa` (actieve publicatiecontrole):

```text
content-source\catalogus\tropaar\zondag-toon-1\groningen\
  tropaar-zondag-toon-1-groningen.vsa
  tropaar-zondag-toon-1-groningen.vsa.svg
  index.md
```

```cmd
scripts\products.cmd --kinds vsa content-source\catalogus\tropaar\zondag-toon-1\groningen
check --strict
```

Of via de wrapper (zelfde map, alle kinds die daar van toepassing zijn):

```cmd
scripts\products.cmd content-source\catalogus\tropaar\zondag-toon-1\groningen
```

Basispartituur (doelvorm; actieve publicatiecontrole):

```text
…
  trisagion-8a-nederlands-hemelum.mscz
  trisagion-8a-nederlands-hemelum.mscz.pdf
  trisagion-8a-nederlands-hemelum.mscz.mxl
```

Handmatig MuseScore-blad (geen automatische publicatiecontrole):

```yaml
# index.md
manueel: true
```

```text
…
  …-hemelum.mscz
  …-hemelum.mscz.pdf
```

## Zie ook

- [Werktrajecten](../../werktrajecten/) — pijplijnen per spoor
- [check](../../scripts/check/) · [products (vsa)](../../scripts/vsa-products/) · [validate](../../scripts/validate/)
- [Woorden](../woorden/)
- Repo-contract (kort): [docs/publicatiecontrole.md](https://github.com/orthodox-ronl/bibliotheek/blob/development/docs/publicatiecontrole.md)
- Tooling-conventie: [bestandsnaamgeving](https://orthodox-ronl.github.io/VSA-tooling/formats/canonical-checklists/#bestandsnaamgeving-conventie)

{{< navbuttons "Woorden|/handleiding/start/woorden/" "Werktrajecten|/handleiding/werktrajecten/" >}}
