---
title: "Coria-.mxl en SVG maken"
linkTitle: "Coria en SVG"
weight: 50
aliases:
  - /handleiding/mscz/5-pdf-en-coria/
  - /handleiding/partituur/5-pdf-en-coria/
---

# Coria-.mxl en SVG maken

**Let op (CI-regel):** de Coria-`.mxl` en de scherm-SVG van een `.mscz` maakt normaal de workflow
«Producten in CI» op GitHub, niet je pc; het resultaat komt als pull request die je zelf merget
(zie [Pc en GitHub](../../start/producten-pc-en-github/)). Lokaal slaat `products --kinds mscz` ze over en meldt `check`
«wacht op CI». Wil je het toch lokaal: `--force-musescore` of `BIEB_MUSESCORE_LOKAAL=1`. Waar deze pagina
hieronder lokaal draaien noemt, geldt dat dus als uitzondering.

**Werktraject** (waartoe, criteria, CI):
[Basispartituur](/handleiding/werktrajecten/basispartituur/).
Deze pagina is de HOW voor `products --kinds mscz`.

{{< cue >}}
Basispartituur-`.mscz` staat in het **bibliotheek** (niet alleen in `_werk`). Daarna:
```cmd
scripts\products.cmd --kinds mscz content-source\catalogus\trisagion\8a-nederlands\hemelum
```
Of heel `content-source`. `--force` als producten ouder zijn dan de basispartituur of
de bestandsdatum niet klopt. `check` maakt ze niet zelf. Weigert / slaat `*.print.mscz` over.
{{< /cue >}}

**Wat je nu doet:** uit de nagekeken, genormaliseerde **basispartituur-`.mscz`** twee
sibling-bestanden maken (de blad-PDF is iets anders: [pdf](../../scripts/pdf/)):

| Bestand | Rol |
| --- | --- |
| `{stam}.mscz.svg` | Notatie op het **scherm** |
| `{stam}.mscz.mxl` | MusicXML voor **Coria** (online oefenen) |

De herkomst staat in `*.products-meta.json`, zodat `check` kan zien of MXL/SVG
nog bij de huidige basispartituur horen. Technische transforms staan in
`scripts\mscz-product-transforms.md` in `bibliotheek`.

Dit is het **partituur**-spoor (representatie-id `partituur`). Eenstemmige VSA gebruikt
een `.vsa`, zie [`.vsa schrijven`](../../vsa/maken-en-wijzigen/). Als in
één map twee Coria-bestanden liggen, houden de dubbele extensies ze uit
elkaar — zie
[Publicatiecontrole](/handleiding/start/publicatiecontrole/).

**Wanneer:** ná [reviewen en opnieuw normaliseren](../reviewen/). Niet
meteen na de eerste normalisatie als je nog gaat editen: dan maak je de
producten twee keer. Bij een latere basispartituur-wijziging: opnieuw normaliseren,
daarna opnieuw deze stap (of [Afgeleiden](../afgeleiden/)).

## Voorwaarden

1. De basispartituur-`.mscz` ligt in het **bibliotheek**, niet alleen in
   `input\_werk\`. Padvoorbeeld:
   `content-source\catalogus\trisagion\8a-nederlands\hemelum\trisagion-8a-nederlands-hemelum.mscz`.
2. Die `.mscz` is na de laatste inhoudelijke edit opnieuw genormaliseerd
   (`scripts\layout.cmd`).
3. **MuseScore 4** is geïnstalleerd (het product-script roept MuseScore aan).
4. Dit is een **basispartituur**-bestand, geen `*.print.mscz` — printvel: PDF handmatig
   ([Print-.mscz](../print-mscz/)).

## Stap voor stap

1. Zet de `.mscz` in de catalogus als die daar nog niet staat. Gebruik
   bij voorkeur
   [opnemen in de catalogus](../../publiceren/opnemen-in-catalogus/)
   (`bieb accepteer`), zodat map, `index.md` en bestandsnaam
   kloppen. Handmatig: kopieer uit `_werk` naar de publicatiestam zonder
   spaties:

```text
content-source\catalogus\trisagion\8a-nederlands\hemelum\
  trisagion-8a-nederlands-hemelum.mscz
```

   Koormap-slot en verdere publicatie: zie
   [Catalogus en koormap](../../publiceren/bladermap/).

2. Open het opdrachtvenster in `bibliotheek` en maak de producten:

```cmd
scripts\products.cmd --kinds mscz content-source\catalogus\trisagion\8a-nederlands\hemelum
```

   Of alles onder content-source:

```cmd
scripts\products.cmd --kinds mscz content-source
```

3. In die catalogus-map horen naast de `.mscz` ook
   `trisagion-8a-nederlands-hemelum.mscz.mxl` en
   `trisagion-8a-nederlands-hemelum.mscz.svg` (zelfde stam).

4. Open de SVG even (bijvoorbeeld in je browser): is de notatie
   volledig en leesbaar?
5. Coria test je ná `scripts\check.cmd --strict` op het **koormap-slot**
   (**Oefenen** via tip-icoon **♪** op die pagina — niet uit een `.mxl`
   onder `input\`).

### Vernieuwen of forceren

| Situatie | Actie |
| --- | --- |
| MXL/SVG ouder dan de basispartituur-`.mscz` | Gewoon opnieuw `products --kinds mscz` |
| Basispartituur inhoudelijk gewijzigd maar bestandsdatum klopt niet | Zet `--force` achter het commando |
| Preview toont een banner dat basispartituur-afgeleiden niet kloppen | Zie [Afgeleiden](../afgeleiden/); opnieuw producten ná laatste normalisatie |

## Wat je niet doet

- Geen Coria-`.mxl` uit Capella of uit “Exporteren als MusicXML” in
  MuseScore gebruiken als publicatiebestand.
- Geen producten maken van een basispartituur die je daarna nog gaat editen zonder
  opnieuw te normaliseren én producten te vernieuwen.
- Geen `products --kinds mscz` verwachten voor `*.print.mscz`.

## Klaar als

In de catalogus liggen `.mscz`, `.mscz.mxl` en `.mscz.svg` met dezelfde
publicatiestam; de SVG ziet er basispartituur-achtig uit; je kunt door naar
[catalogus en koormap](../../publiceren/bladermap/).

{{< navbuttons "Volgende: afgeleiden|/handleiding/mscz/afgeleiden/" >}}
