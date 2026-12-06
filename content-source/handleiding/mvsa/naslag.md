---
title: ".mvsa naslag"
linkTitle: "Naslag"
weight: 50
---

# .mvsa naslag

Referentie voor `.mvsa` in tabellen. Bron: de mvsa-specificatie in VSA-tooling (`docs/specification-mvsa/`, *draft v0*), de
CLI-referentie `mvsa` en de bibliotheek-scripts. Bij verschil wint de bron; de tooling is nog in ontwikkeling.

Op deze pagina: [Bestand](#bestand) - [Regels](#regels) - [Directives](#directives) - [Metadata](#metadata) -
[Maatstrepen en tekens](#maatstrepen-en-tekens) - [Uitvoeraanwijzingen](#uitvoeraanwijzingen) - [Commandos](#commandos) -
[Omzettingen](#omzettingen) - [Waardenlijsten](#waardenlijsten) - [Meldingen](#meldingen)

## Bestand

| Onderwerp | Regel |
| --- | --- |
| Extensie, codering | `.mvsa`, UTF-8 |
| Rol | Canonieke bron voor meerstemmig tekstwerk |
| Naam | Publicatiestam zonder spaties |
| Plaats | `content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>\` |
| Soorten regel | Commentaar (`#` of `<!-- -->`), directive (`@...`), sectiekop (`@sectie id`), LSATB-inhoud (begint met een regelnaam en `:`) |
| Systeem | Aaneengesloten regels van één blok; een lege regel sluit het systeem; `#`-commentaar ertussen mag |
| Defaults | `@do F4`, `@mode major`, `@oct 0` per stem |
| Bewerkvorm | `.mscz.mvsa` en `.mxl.mvsa` zijn werkbank-bewerkvormen met een waarschuwing bovenaan, niet ongewijzigd in de catalogus |

## Regels

| Regel | Voorbeeld | Betekenis |
| --- | --- | --- |
| Lyrics-regel | `L:`, `L1:`, `lyrics:` | Naam begint met `L` of `l`: tekst, duur ([ELM](../../vsa/naslag/#notatie)), melisma, reciteertoon |
| Stemregel, absoluut | `S:`, `cantus:` | Alleen toonhoogte, als do-re-mi of a-g |
| Stemregel, relatief | `S-:`, `T\6:`, `S1/:` | Regelnaam plus [EHM](../../vsa/naslag/#notatie): vsa-achtige relatieve hoogte, EHM is het beginanker |
| Naamregel | `[A-Za-z0-9_-]+`, laatste teken niet `_` of `-` | Ongeldig: `S_:` |
| EHM op lyrics-regel | `L/:` | Fout |

Gangbare stemnamen voor export: `S`, `A`, `T`, `B` (eventueel `S1`, ...). Andere namen mogen, maar MusicXML- en MuseScore-export verwachten
voorlopig de SATB-letters.

## Directives

| Directive | Vorm | Betekenis |
| --- | --- | --- |
| `@do` | `@do F4` | Grondtoon van de do-context vanaf het volgende systeem; default `F4` |
| `@mode` | `@mode major` | Toonsoort; default `major` |
| `@oct` | `@oct 0` | Octaafcorrectie per stem; default `0` |
| `@start` | per stem | Beginanker voor een stem |
| `@sectie` | `@sectie openingsfrase` | Opent een adresseerbare sectie; id `[a-z][a-z0-9_-]*`; loopt tot de volgende `@sectie` of het einde; `\|\|` sluit hem niet |
| `@blok`, `@speelplan` | | Speelblokken voor een speelvolgorde; nu niet samen met `@sectie` in één bestand |
| `@tekst` | | Tekst of cue (bijvoorbeeld litanie) |
| `@nieuw-systeem`, `@systeembreuk` | | Systeembreuk in het blad |
| `@taal` | | Taal/schrift van de lyrics |
| `@---` | | Optionele scheider tussen systemen (een lege regel volstaat) |
| Onbekend keyword | | Warning, geen error |

Directives staan bovenaan, bij het begin van een sectie of tussen systemen; **niet** midden in een systeem.

## Metadata

| Keyword | Voorbeeld | Naar MusicXML / MuseScore |
| --- | --- | --- |
| `@title` | `@title "(1a) Vredeslitanie"` | titel |
| `@ondertitel` | `@ondertitel "Litanie van de vrede"` | `subtitle` |
| `@composer` | `@composer "Archimandriet Feofan"` | `composer` |
| `@tekstdichter` | | `lyricist` |
| `@arrangeur` | `@arrangeur "bew. Hemelum"` | `arranger` |
| `@vertaler` | `@vertaler "NL: ..."` | `translator` |
| `@bron` | `@bron "Liturgikon, p.147-149"` | `source` en colofon |
| `@copyright` | | `copyright` en colofon |
| `@tempo` | `@tempo 72` of `@tempo 72 "Andante"` | Slagen per minuut 1-999; default 130; woord wordt getoond, de metronoom niet |
| `@toon` | `@toon "8"` | Kerktoon (oktoechos) |

Over 130 en 131 bij tempo: zie [het tempo bij VSA](../../vsa/naslag/#tempo).

## Maatstrepen en tekens

| Teken | Betekenis |
| --- | --- |
| `\|`, `\|\|` | Maatstreep, dubbele maatstreep (Coria-pauze) |
| `\|:`, `:\|`, `:\|\|` | Herhalingsstrepen |
| `&` | Melisma-slot binnen één brok (spaties rond `&` zijn toegestaan voor uitlijning) |
| `( ... )` | Reciteergroep: telt als één positie |
| `[token]` | Uitvoeraanwijzing op de lyrics-regel, telt niet als positie |
| `#` | Commentaar |

Elke maat heeft op alle regels hetzelfde aantal posities; strepen staan canoniek in dezelfde kolom op alle regels.

## Uitvoeraanwijzingen

| Token | Betekenis |
| --- | --- |
| `[//]` (met optionele duur) | Cesuur |
| `[adem]` | Ademteken |
| `[ferm]` | Fermate |
| `[ppp]` ... `[fff]` | Dynamiek (ppp, pp, p, mp, mf, f, ff, fff) |
| `[cresc]` ... `[/cresc]`, `[dim]` ... `[/dim]` | Crescendo, diminuendo |
| `[rit]`, `[atempo]` | Langzamer, a tempo |
| `[segno]`, `[coda]`, `[fine]`, `[tocoda]` | Tekens; in versie 1 geen sprong |
| `[dsalfine]`, `[dcalfine]`, `[dsalcoda]`, `[dcalcoda]` | D.S. en D.C. als aanduiding |

Volledige tabel met uitvoer per formaat: VSA-tooling `uitvoeraanwijzingen.md`.

## Commando's

| Commando | Doel |
| --- | --- |
| `mvsa validate <pad>` | Controleren (exit 0 = geen errors) |
| `mvsa kuiser`, `normalize` | Canonieke vorm |
| `mvsa syllabify`, `transpose` | Lettergrepen, transponeren |
| `mvsa mxl`, `mscz`, `pdf`, `svg`, `mp3`, `ogg`, `wav`, `score-ir`, `text`, `vsa` | Omzetten (zie hieronder) |
| `mvsa import` | Een score als `.mvsa` binnenhalen |
| `mvsa products` | Alle producten van een bron |
| `scripts\products.cmd --kinds mvsa` | Dezelfde producten in de bibliotheek |
| `scripts\import-mvsa.cmd` | `.mscz` naar `{stam}.mscz.mvsa` |

Veelgebruikte opties bij de omzetters: `-o`, `--section`, `--translit`, `--translit-modus {latn,cyrl}`, `--bibliotheek-id`.
`path` mag een bestand of een map zijn.

## Omzettingen

| Naar | Door | Wie |
| --- | --- | --- |
| `.mvsa.mxl` | `mvsa mxl` | Lokaal |
| `.mvsa.score-ir.json`, `.mvsa.from-ir.musicxml` | `mvsa score-ir` | Lokaal |
| `.mvsa.svg` | `mvsa svg` | CI |
| `.mvsa.vsa` | `mvsa vsa` | Lokaal; één stem, product |

## Waardenlijsten

| Lijst | Waarden |
| --- | --- |
| Pitch-stijl bij `mxl mvsa --pitch` | `doremi`, `a-g`, `vsa`, `ag-vsa` (default) |
| Octaafstijl `--octave-style` | `@oct` (default), `none`, `marker` |
| SVG-engine `--engine` | `musescore`, `osmd` |
| Ernst bij validatie | error, warning, info |

## Meldingen

| Melding | Betekenis | Pagina |
| --- | --- | --- |
| error: aantal posities | Regels van een maat tellen niet gelijk | [Als het misgaat](../als-het-misgaat/) |
| warning: onbekend keyword | Directive onbekend | [Als het misgaat](../als-het-misgaat/) |
| "wacht op CI" | SVG komt van de CI | [Als het misgaat](../als-het-misgaat/) |

{{< navbuttons "Als het misgaat|/handleiding/mvsa/als-het-misgaat/" "mvsa|/handleiding/mvsa/" >}}
