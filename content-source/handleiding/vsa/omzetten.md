---
title: "VSA omzetten"
linkTitle: "Omzetten"
weight: 25
---

# VSA omzetten

**Wat je nu doet:** uit een `.vsa` andere vormen laten maken. Het totaaloverzicht van
alle bestandsvormen staat op [Omzetten: van-naar](../../omzetten/#van-vsa).

**Dit gaat ervan uit dat** je in de map `bibliotheek` op je pc werkt, in het opdrachtvenster ([Wat heb je nodig](../../start/wat-heb-je-nodig/)) en dat je `.vsa` in de catalogus staat
(zie [Maken en wijzigen](../maken-en-wijzigen/) en [Binnenhalen](../binnenhalen/)).

{{< niveau stap >}}
Meestal hoef je niets te typen: `scripts\products.cmd --kinds vsa` maakt het plaatje
(`.vsa.svg`) en, als er een {{< begrip "zetting" >}} voor het stuk is, de meerstemmige schets
(`.vsa.mvsa`). Daarna controleer je met `scripts\check.cmd --strict` ({{< begrip "publicatiecontrole" >}}) en kijk je op de
lokale preview (`scripts\serve.cmd`).

| Je wilt... | Waarom | Wat je doet |
| --- | --- | --- |
| Het plaatje op de pagina | Koorleden zien de notatie | `scripts\products.cmd --kinds vsa` |
| Oefenen en beluisteren | Een meerstemmige schets om mee te spelen | Zelfde commando; werkt bij een tropaar, kondak of ander stuk met zetting |
| Alleen even naar het resultaat kijken | Proefdruk voor jezelf | `vsa pdf bestand.vsa` (losse PDF, geen onderdeel van de site) |
{{< /niveau >}}

{{< niveau opties >}}
| Naar | Commando | Opties | Let op |
| --- | --- | --- | --- |
| {{< formaat "vsa-svg" >}} | `vsa svg` | `--max-line-width`, `--translit`, `--translit-modus latn\|cyrl`, `--translit-alleen` | Standaard sibling `{stam}.vsa.svg`; transliteratie krijgt een eigen sibling (`.translit-latn.svg`, `.translit-cyrl.svg`) |
| {{< formaat "vsa-mvsa" >}} | `vsa mvsa` | `--template ID`, `--melody S\|A\|T\|B`, `--tempo N`, `--list-templates` | Schets (T1-T7); `--template` of `template:`/`formule`+`toon`/`soort`+`toon`; tempo-standaard 180, zie [Tempo](../naslag/#tempo) |
| {{< formaat "mxl" "MusicXML (.mxl)" >}} | `vsa mxl` | `-o`, `--syllabify` | Zingdeling hoort in de bron; `--syllabify` is de uitzondering |
| {{< formaat "mp3" "Audio" >}} ({{< formaat "ogg" >}}, {{< formaat "wav" >}}) | `vsa audio` | `--format mp3\|ogg\|wav`, `--section` | eigen generator, geen MuseScore; standaardproduct via `products --kinds audio` |
| {{< formaat "pdf" "Partituur-PDF" >}} | `vsa pdf` | `-o`, `--musescore PATH` | Los gereedschap; `vsa products` schrijft geen `.vsa.pdf` |
| {{< formaat "lyrics" "Platte tekst" >}} | `vsa text` | | Voor de zoekindex |
| Standaardset | `vsa products` / `scripts\products.cmd --kinds vsa` | `--force`, `--dry-run`, `--only-stale`, `--only-missing` | Schrijft ook `*.products-meta.json` met herkomststempel |

Verlies: `.vsa.svg` toont de notatie, geen lettergreepstreepjes; `.vsa.mvsa` is een schets
(controleren voor je hem als bron gebruikt). Een `.vsa` terug uit `.mvsa`:
`mvsa vsa`. Zie ook [Template SATB](../template-satb/) en [Naslag](../naslag/#commandos).
{{< /niveau >}}

{{< navbuttons "Binnenhalen|/handleiding/vsa/binnenhalen/" "Opnemen en publiceren|/handleiding/vsa/opnemen-en-publiceren/" >}}
