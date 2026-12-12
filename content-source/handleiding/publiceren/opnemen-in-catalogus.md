---
title: "Opnemen in de catalogus"
linkTitle: "Opnemen in de catalogus"
weight: 5
aliases:
  - /handleiding/publiceren/1-opnemen-in-catalogus/
---

# Opnemen in de catalogus

**Werktraject** (waartoe, criteria, CI, binnenhalen):
[Opnemen in de catalogus](/handleiding/werktrajecten/opnemen-in-catalogus/).
Deze pagina is de HOW voor `bieb accepteer`.

{{< cue >}}
1. Ken het **catalogus-id** (drie delen met schuine strepen), of vraag het na.
2. Zorg dat je bestand al een bruikbare **basispartituur-`.mscz`**, **`.vsa`**,
   **`.mvsa`**, handmatig `.mscz`, of **`.tekstblad.md`** is — niet een
   ongekuiste `.mxl`.
3. Open het Windows-opdrachtvenster in de map `bibliotheek`.
4. Typ `bieb accepteer` en Enter — het script vraagt id en
   bestand na. (Of plak een volledige regel, zie hieronder.)
5. Op een vraag mag je `?` typen voor uitleg; daarna vul je alsnog in.
6. Controleer daarna met `scripts\check.cmd --strict`.
{{< /cue >}}

**Wat je nu doet:** een klaar oefenbestand **opnemen** in de catalogus,
zodat de site het kan tonen. Het script maakt de
mappen en de pagina-bestanden voor je; jij hoeft die niet met de hand te
typen.

**Wanneer:** als de partituur inhoudelijk klaar genoeg is voor de overgang
van [Werkbank](/handleiding/start/werkbank/) naar
[Catalogus](/handleiding/start/catalogus/) (na opkuisen en
normaliseren bij MuseScore, of na een werkende `.vsa`). Nog niet klaar?
Laat het bestand in `input\` staan; zie
[Opnemen — ruw binnenhalen](/handleiding/werktrajecten/opnemen-in-catalogus/).

**Catalogus-id** = drie namen, gescheiden door `/`, bijvoorbeeld
`eniggeboren-zoon/default/hemelum`. Elke naam mag alleen kleine letters,
cijfers, `-` en `_` bevatten. Bestaand id opzoeken:
[Zoeken](/overzichten/zoeken/) of de catalogus. Hemelum-naslag of
nog niet gepubliceerde reservering:
[Id-register](/overzichten/id-register/). Ken je het id niet?
**Niet verzinnen** — vraag na.

## Wat het script voor je doet

Het commando `bieb accepteer`:

- maakt de mappen
  `content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>\`
  als die nog ontbreken;
- zet daar een `index.md` met shortcode `bieb` (partituur + tip-iconen);
- kopieert je bestand en geeft het de **publicatiestam** als naam (zonder
  spaties), afgeleid van het id;
- weigert bestanden die niet in de catalogus horen (bijvoorbeeld Capella
  `.capx`, of alleen een ruwe `.mxl` zonder basispartituur of VSA);
- controleert een `.vsa` met `vsa validate` voordat die wordt opgenomen.

Het script doet **niet** de muzikale opkuis in MuseScore en maakt **niet**
automatisch PDF/Coria — dat blijft [Coria en SVG](../../mscz/pdf-en-coria/)
of [VSA](../../vsa/).

## Stap voor stap

1. Open het Windows-opdrachtvenster in `bibliotheek`
   ([hoe](../../start/wat-heb-je-nodig/)).
2. **Eenvoudigste weg:** alleen het script starten. Het vraagt wat
   ontbreekt:

```cmd
bieb accepteer
```

   Typ het catalogus-id, daarna het pad naar het bestand. Weet je even
   niet wat er gevraagd wordt? Typ `?` en Enter — dan komt uitleg, en mag
   je daarna alsnog invullen. Geen partituur, alleen een lege pagina?
   Typ `stub` als bestand.

3. **Of** alles in één regel (handig als je id en pad al weet). Eerst een
   **droge proef** (niets wordt weggeschreven):

```cmd
bieb accepteer eniggeboren-zoon/default/hemelum "C:\pad\naar\mijn-bestand.mscz" --dry-run
```

4. Klopt de uitvoer? Draai dezelfde regel **zonder** `--dry-run`:

```cmd
bieb accepteer eniggeboren-zoon/default/hemelum "C:\pad\naar\mijn-bestand.mscz"
```

5. Voor een **VSA**-bestand hetzelfde patroon, met `.vsa` in plaats van
   `.mscz`. Voor een **print-vel**: bestandsnaam eindigend op `.print.mscz`
   (het script zet dan ook `manueel` / `manual` aan).
6. De paginatitel volgt uit het catalogus-id (en bij VSA uit de bron).
   Geen aparte `--title` nodig — zie
   [Catalogus en koormappen](/handleiding/start/catalogus-en-koormappen/)
   (§ Titels).

7. Draai de controle:

```cmd
scripts\check.cmd --strict
```

8. Hoort het stuk in de liturgiemap (koormap)? Zet of controleer daar een
   slot-pagina met `bieb` — zie
   [Catalogus en koormap](../bladermap/). De partituur blijft in de
   catalogus; de koormap is alleen de route voor koorleden.

## Welke bestanden mag je aanleveren?

| Bestand | Mag met bieb accepteer? | Opmerking |
| --- | --- | --- |
| Basispartituur-`.mscz` (MuseScore, genormaliseerd) | Ja | Daarna vaak nog PDF/Coria maken |
| `.vsa` | Ja | Script runt `vsa validate` |
| `naam.print.mscz` | Ja | Print-vel; PDF meestal handmatig |
| `.pdf` of `.mxl` **naast** basispartituur of VSA | Ja | Meenemen in dezelfde opdracht |
| Alleen een `.mxl` (Capella/ CapToMusic) | Nee | Eerst [opkuisen](../../mscz/opkuisen/) |
| `.cap` / `.capx` / `.musicxml` | Nee | Eerst omzetten via de partituurstraat |

## Lege plek reserveren (stub)

Wil je het id en de pagina alvast, maar nog geen partituur?

```cmd
bieb accepteer ektinia/vrede/hemelum --stub
```

Dan wordt `publicatiestatus` standaard `voorzien`.

## Als het misgaat

| Melding (kort) | Wat je doet |
| --- | --- |
| ongeldig catalogus-id | Drie lagen, kleine letters; bestaand id via [Zoeken](/overzichten/zoeken/), Hemelum-naslag via [Id-register](/overzichten/id-register/) |
| doel bestaat al | Bewust overschrijven: zelfde opdracht met `--force`, of ander id |
| vsa validate faalde | `.vsa` eerst herstellen; pas daarna opnieuw accepteren |
| formaat weigert / alleen .mxl | Terug naar [partituur](../../mscz/); niet forceren in de catalogus |
| alias-variant | Partituur hoort bij de canonieke variant; zie [Catalogus en koormappen](../../start/catalogus-en-koormappen/) |

Meer storingen: [Als het misgaat](../als-het-misgaat/).

## Klaar als

- Onder `catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>\` staat je
  bestand met de publicatiestam-naam.
- Er staat een `index.md` met shortcode `bieb` en hetzelfde id.
- `scripts\check.cmd --strict` eindigt zonder fout.
- (Optioneel) De koormap-slotpagina verwijst naar hetzelfde id.

{{< navbuttons "Volgende: catalogus en koormap|/handleiding/publiceren/bladermap/" >}}
