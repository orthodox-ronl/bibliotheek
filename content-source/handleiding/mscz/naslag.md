---
title: ".mscz naslag"
linkTitle: "Naslag"
weight: 50
---

# .mscz naslag

Referentie voor `.mscz`: bestand, instellingen, begrippen en commando's in tabellen. Deze pagina is voor iedereen
hetzelfde. Bij verschil met de scripts of de tooling-documentatie wint de bron.

Op deze pagina: [Bestand](#bestand) - [Instellingen op de pagina](#instellingen-op-de-pagina) -
[Drie begrippen](#drie-begrippen) - [Commandos](#commandos) - [Producten](#producten) -
[Waardenlijsten](#waardenlijsten) - [Meldingen](#meldingen)

## Bestand

| Onderwerp | Regel |
| --- | --- |
| Extensie | `.mscz` (MuseScore 4) |
| Rol | Canonieke bron voor MuseScore-werk (geen afgeleide) |
| Naam | Publicatiestam zonder spaties |
| Plaats | `content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>\` |
| Basispartituur | Een `.mscz` in de standaardopmaak van de bibliotheek (na `scripts\layout.cmd`) |
| Koormap-vel | Naam eindigt op `.print.mscz`: wordt niet genormaliseerd, zie [Print-.mscz](../print-mscz/) |
| Afgeleiden | `{stam}.mscz.mxl` (Coria), `{stam}.mscz.svg` (scherm); `{stam}.mscz.mvsa` is een bewerkvorm |

## Instellingen op de pagina

Deze staan op de catalogus-`index.md`, niet in het `.mscz`.

| Sleutel | Waarden | Betekenis |
| --- | --- | --- |
| `publicatiestatus` | o.a. `reviewable` | Wat koorleden mogen verwachten |
| `automatische_inhoud` | `true` / `false` | Of de pagina automatisch gevuld wordt |
| `manueel` (of `manual`) | `true` | Afgeleiden niet automatisch bijwerken; jij houdt PDF/MXL bij |
| `gebreken` | `true` / `false` | Bekend gebrek: rode stempel op scherm, SVG en PDF; erft door naar leaves |

## Drie begrippen

| Term | In het kort | Pagina |
| --- | --- | --- |
| **Opkuisen** | Inhoud opschonen: stemmen en balken (bijvoorbeeld SAT op balk 1, B op balk 2), lettergreep en noot synchroon. Script voor MusicXML, MuseScore voor `.mscz`. | [Opkuisen](../opkuisen/) |
| **Normaliseren** | De basispartituur-standaard toepassen met `scripts\layout.cmd`. De contractterm. | [Standaard-.mscz](../standaard-mscz/) |
| **Layouten** | Dezelfde stap in gewone taal. Na elke MuseScore-wijziging opnieuw. | [Reviewen](../reviewen/) |

## Commando's

Klik op een commando voor uitleg en voorbeelden. `PAD` is een bestand of een map.

{{< commandos >}}
{{< commando "scripts\layout.cmd PAD" "zet de basispartituur-opmaak op een .mscz (normaliseren)" >}}
Past de vaste opmaak van de bibliotheek toe op een `.mscz` (of zet een `.mxl` om naar een `.mscz` met die opmaak). Doe dit na elke wijziging in
MuseScore opnieuw. Zie [Standaard-.mscz](../standaard-mscz/).

```cmd
scripts\layout.cmd content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>\lied.mscz
scripts\layout.cmd import\lied.mxl -o lied.mscz --id zangstuk/variant/uitvoeringsvorm
```

| Optie | Betekenis |
| --- | --- |
| `-o`, `--output` | Pad van de doel-`.mscz` (alleen bij een bron; verplicht bij een `.mxl`) |
| `--id` | Catalogus-id `zangstuk/variant/uitvoeringsvorm` (alleen bij een bron) |
| `--bron` | Bronvermelding (MuseScore `source` en colofon) |
| `-y`, `--yes` | Batch zonder bevestigingsvraag |
{{< /commando >}}
{{< commando "scripts\products.cmd --kinds mscz" "maakt MXL en SVG bij een basispartituur" >}}
Maakt {{< formaat "mxl" "{stam}.mscz.mxl" >}} en {{< formaat "svg" "{stam}.mscz.svg" >}}. In de praktijk doet de {{< begrip "ci" >}} dit na het pushen; lokaal
alleen met `--force-musescore` of `BIEB_MUSESCORE_LOKAAL=1`.

```cmd
scripts\products.cmd --kinds mscz content-source\catalogus\<zangstuk> --dry-run
```

Opties: `[pad]`, `--force`, `--dry-run`. Slaat `input\`, `*.print.mscz`, `*.vsa.mscz`, `*.mvsa.mscz` en mappen met `manueel: true` over.
{{< /commando >}}
{{< commando "scripts\check.cmd --strict" "controleert alles" >}}
Controleert producten en bouwt de site; schrijft zelf niets. "wacht op CI" betekent dat de CI het product nog moet maken: geen fout.
{{< /commando >}}
{{< commando "scripts\import-mvsa.cmd" "maakt de .mscz.mvsa bewerkvorm" >}}
Zie [mvsa-naslag](../../mvsa/naslag/#commandos) voor de opties.
{{< /commando >}}
{{< commando "scripts\opkuisen.cmd" "ruimt een MusicXML-bestand op voor het normaliseren" >}}
Zie [Opties van opkuisen](../../mxl/naslag/#opties-van-opkuisen).
{{< /commando >}}
{{< commando "mscz normalize | mxl | svg | pdf | mp3 | mvsa | text | score-ir | compare" "tooling-commando's, genoemd naar de uitvoer" >}}
Het deel na `mscz` is wat je krijgt:

| Commando | Uitvoer |
| --- | --- |
| `mscz normalize` | {{< formaat "mscz" "opnieuw genormaliseerde .mscz" >}} |
| `mscz mxl` | {{< formaat "mxl" "MusicXML" >}} |
| `mscz svg` | {{< formaat "svg" "plaatje" >}} |
| `mscz pdf` | {{< formaat "pdf" "PDF" >}} (los gereedschap) |
| `mscz mp3` | {{< formaat "mp3" "beluisterbestand" >}} |
| `mscz mvsa` | {{< formaat "mvsa" ".mvsa" >}} (bewerkvorm) |
| `mscz text` | {{< formaat "lyrics" "platte tekst" >}} |
| `mscz score-ir` | {{< formaat "score-ir" "Score-IR" >}} (tijdelijk tussenbestand) |
| `mscz compare` | Vergelijkt `.mscz` en `.mvsa` |
{{< /commando >}}
{{< /commandos >}}

## Producten

| Product | Wie maakt het | Lokaal afdwingen |
| --- | --- | --- |
| `{stam}.mscz.mxl`, `{stam}.mscz.svg` | De CI | `--force-musescore` of `BIEB_MUSESCORE_LOKAAL=1` |
| Blad-PDF (`index.md.pdf`) | De Pages-bouw | `scripts\pdf.cmd` of `BIEB_PDF_LOKAAL=1` |
| Herkomststempel (`vsa-partituur-sha256`, `*.products-meta.json`) | Mee met de producten | |

## Waardenlijsten

| Lijst | Waarden |
| --- | --- |
| Overgeslagen bij `products --kinds mscz` | `input\`, `*.print.mscz`, `*.vsa.mscz`, `*.mvsa.mscz`, mappen met `manueel: true` |
| `<herkomst>` onder `input\` | o.a. `musescore`, `musicxml`, `pdf` (en eigen herkomstmappen) |

## Meldingen

| Melding | Betekenis | Pagina |
| --- | --- | --- |
| "wacht op CI" | Product wordt door de CI gemaakt | [Als het misgaat](../als-het-misgaat/) |
| "Basispartituur-afgeleiden niet in orde" | `.mscz.mxl` of `.mscz.svg` ontbreekt of is verouderd | [Als het misgaat](../als-het-misgaat/) |

{{< navbuttons "Als het misgaat|/handleiding/mscz/als-het-misgaat/" "MuseScore|/handleiding/mscz/" >}}
