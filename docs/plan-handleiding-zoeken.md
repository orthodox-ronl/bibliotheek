# Plan: zoeken in de handleiding

Status: gebouwd en in `development` (PR #211, #212, #215, #234; december 2026). Hieronder staat het
oorspronkelijke voorstel. Aanleiding: `@tekst` en `{{< bieb` worden niet goed gevonden.

## 1. Wat er nu misgaat (gemeten op de gebouwde site)

| Zoekterm | Resultaat nu | Oorzaak |
| --- | --- | --- |
| `{{< bieb` | 0 pagina's | In de handleiding staat het geschreven als `{{</* bieb ... */>}}` (zodat Hugo het niet uitvoert). De index bewaart die schrijfwijze; niemand typt die. |
| `@tekst` | 2 pagina's, slechte snippet | Je vindt alleen de pagina, niet de plek (kop/tabelrij). Er is geen onderscheid tussen een directive en het woord "tekst". |
| `\|:` , `&` , `[adem]` | onbetrouwbaar | Tabellen schrijven `\|` met een backslash; Markdown-links `[..](..)` worden uit de tekst gehaald, ook als het syntaxvoorbeelden zijn. |
| `fix` , `kuis` | te veel of te weinig | Alleen losse tekststukken; geen stam ("opkuisen" vindt "kuiser" niet), geen synoniemen. |

## 2. Waar een beheerder naar zoekt

Gegroepeerd; elk soort krijgt een eigen plek in de resultaten en een eigen testvraag.

1. **Syntax in bronbestanden**: directives (`@tekst`, `@sectie`, `@speelplan`), tekens (`&`, `|:`, `( )`, `{\tekst}`), uitvoeraanwijzingen (`[adem]`, `[//]`), regelnamen (`S-:`), frontmatter-velden (`publicatiestatus`, `gebreken`, `taal`, `automatische_inhoud`).
2. **Shortcodes**: `{{< bieb`, `{{< niveau`, `{{< pdf`, `{{< begrip`, `{{< tabs`, `{{< navbuttons`; ook de argumenten (`id=`, `status=`).
3. **Commando's en opties**: `scripts\fix.cmd`, `--strict`, `--force-musescore`, `mvsa mxl`, `BIEB_MUSESCORE_LOKAAL`.
4. **Meldingen en foutcodes**: `MVSA-SPEELPLAN-...`, "geen Coria-fingerprint", "wacht op CI", de woorden uit een foutmelding die je in je terminal ziet.
5. **Bestandsnamen en extensies**: `.mvsa.svg`, `.score-ir.json`, `.vsa.mvsa`, `products-meta.json`; paden zoals `content-source\catalogus`.
6. **Begrippen**: wat is een sectie, speelblok, uitvoeringsvorm, variant, cue, melisma, Inzet, Coria?
7. **Taken in gewone woorden**: "zangstuk hernoemen", "pdf maken", "wat doet de CI", "ruw materiaal binnenhalen", "tempo".
8. **Oude en andere namen**: "opkuisen / kuisen / normaliseren", "uv", "Capella", "1-vsa-schrijven" (oude pagina's), "pull request / PR / merge".
9. **Knopnamen en schermteksten**: "Merge pull request", "Producten opnieuw gemaakt in CI", "Add folder".

## 3. Ontwerp

### 3.1 Betere index (bouwstap, Hugo)

- Per **kopje** een item in plaats van per pagina: titel, kruimel, anker (`/handleiding/mvsa/naslag/#sectie`), tekst. Zoekresultaten springen dan naar de juiste plek, ook in een tab (anker + tab openen).
- **Schrijfwijze normaliseren**: `{{</* x */>}}` wordt `{{< x >}}`; `\|` wordt `|`; HTML-entiteiten terug naar tekens; backticks blijven als aparte markering.
- **Code los bewaren**: tekst uit codeblokken en inline-code komt in een veld `code`. Syntaxzoekopdrachten zoeken eerst daar.
- Per item een **soort**: syntax, commando, melding, begrip, uitleg, stappen (afgeleid van de pagina en de kop, met `zoek_soort:` in de frontmatter als uitzondering).
- **Extra bronnen** in dezelfde index: `data/begrippen.yaml` (term + uitleg), `data/formaten.yaml`, de commando-samenvattingen (`commando`-shortcode), de meldingenpagina's.
- **Syntaxregister**: een gegenereerde pagina "Alle syntax op een rij" (directive, shortcode, teken, optie, melding, frontmatter-veld, extensie met een regel uitleg en een link naar de plek). Dat is ook de plek waar het zoeken bij syntax naartoe verwijst. Bron: de tabellen van de naslagpagina's (kolom "Directive", "Token", "Optie") zodat er geen tweede lijst bijgehouden wordt.
- **Synoniemen**: `data/zoek-synoniemen.yaml` (bijvoorbeeld `opkuisen = kuisen = normaliseren`, `uv = uitvoeringsvorm`, `ci = github actions = pull request met producten`, oude paginanamen). Een beheerder kan dit zelf aanvullen.
- Grootte: nu 423 KB ruwe tekst; per kopje en met gzip blijft dit klein genoeg om in een keer te laden.

### 3.2 Slimmer zoeken (script in de browser)

Twee modi, automatisch gekozen:

- **Syntaxmodus** zodra de zoekterm een van `@ { } [ ] \ | & ~ . - /`, backticks of `--` bevat: de hele term als letterlijke tekst, met hoofdlettergevoeligheid uit, zonder accentvouwing, op tekengrens (`@tekst` vindt niet `@tekst-regel` tenzij je `@tekst*` typt). Een `{{<` of `{{</*` aan het begin wordt genegeerd of genormaliseerd, dus beide schrijfwijzen werken.
- **Woordmodus** voor gewone woorden: alle woorden moeten voorkomen, volgorde maakt niet uit, beginstukken tellen (`kuis` vindt `kuiser`, `opkuisen`), eenvoudige Nederlandse stam (`hernoemen` = `hernoem`), synoniemen, tolerantie voor een typefout bij woorden van 6+ letters.
- Extra's: `"letterlijke zin"`, `-woord` om uit te sluiten, filters `soort:syntax` en `brontype:mvsa`.

Rangschikking (hoog naar laag): exacte treffer in kop of begrip; exacte treffer in code; syntaxregister; naslag; stappenpagina's; gewone tekst. Bij gelijke score gaan naslagpagina's voor.

### 3.3 Scherm

- Resultaten **gegroepeerd**: Syntax en commando's / Uitleg en begrippen / Stappen.
- Per resultaat: kop met kruimel, fragment met de treffer gemarkeerd, **sprong naar het anker**, en een klein label als de treffer alleen in "Alle opties" staat (de sprong zet dan het niveau goed).
- Onder het invoerveld **voorbeelden die je kunt aanklikken**: `@tekst`, `{{< bieb`, `--strict`, `score-ir`.
- Niets gevonden: suggestie voor een dichtbijzijnde term, een link naar de lijst met begrippen, en een knop "zoek ook in de catalogus".
- Toetsenbord: `/` opent het zoekvenster, pijltjes door de resultaten, Enter opent, Esc sluit. De zoekterm staat in de adresbalk (`?zoek=...`) zodat je een zoekopdracht kunt doorsturen.
- De zoekfunctie blijft **los van de catalogus-zoekfunctie** (eigen index, eigen JS).

## 4. Fasen

| Fase | Inhoud | Resultaat |
| --- | --- | --- |
| 1 | Index per kopje, schrijfwijze normaliseren, `code`-veld, sprong naar anker | `{{< bieb`, `@tekst`, `|:` werken; resultaten springen naar de plek |
| 2 | Syntaxmodus en woordmodus, rangschikking, synoniemenlijst | Gewone woorden en syntax allebei goed |
| 3 | Extra bronnen (begrippen, formaten, commando's, meldingen) en het syntaxregister | Een beheerder vindt ook definities en foutmeldingen |
| 4 | Scherm: groepen, voorbeelden, toetsenbord, adres met zoekterm, niveau-label | Prettig in gebruik |
| 5 | Controle: gouden zoeklijst, tests, handleiding-pagina "Zoeken in de handleiding" | Blijft goed als pagina's wijzigen |

Fase 1 en 2 lossen de klacht al op en kunnen in een PR.

## 5. Controle (blijvend)

- **Gouden zoeklijst** (`scripts/test_handleiding_zoeken.py` met een lijst `zoekterm -> verwachte pagina#anker`): minstens `@tekst`, `{{< bieb`, `{{</* bieb`, `|:`, `[adem]`, `--strict`, `score-ir`, `MVSA-SPEELPLAN`, `opkuisen`, `kuis`, `uv`, `pull request`. Een test bouwt de index, voert dezelfde zoeklogica uit (in Node) en faalt als een term niet meer gevonden wordt.
- Test dat elke syntaxvorm in de naslagtabellen in de index staat.
- Browsercontrole (Chromium) van openen, zoeken, sprong, tab en niveau.
- Bouwfout als een `zoek_soort` of synoniem naar iets onbekends wijst.

## 6. Risico's en keuzes

- **Tabs en verborgen niveaus**: een anker in een verborgen tab of niveau moet eerst geopend worden; dat regelt het script, en wordt getest.
- **Index groeit** mee met de handleiding; bij meer dan ongeveer 1 MB overwegen om de tekst per sectie te laden.
- **Synoniemenlijst** is handwerk; daarom klein beginnen en uit de zoektermen zonder resultaat laten groeien (die kun je lokaal loggen, niet versturen).
- **Geen tweede notatie bijhouden**: het syntaxregister wordt uit de bestaande naslagtabellen gebouwd.
- Open vraag aan de beheerder: moet het zoekvenster ook de catalogus-zoekresultaten mengen? Mijn advies: nee, wel een knop "zoek ook in de catalogus".
