---
title: "Afgeleiden bijwerken"
linkTitle: "Afgeleiden"
weight: 60
aliases:
  - /handleiding/mscz/6-afgeleiden/
  - /handleiding/partituur/6-afgeleiden/
---

# Afgeleiden bijwerken

**Let op:** een `.mscz` is geen gewone catalogus-bron meer. Het plaatje op de site tekent de eigen
muziekrenderer uit een `.mvsa`; zet een `.mscz` daarom om met `mscz mvsa` (MuseScore op je pc) en bewaar het
origineel in `input\archief-bronnen`. Een `.mscz.svg` wordt niet meer gemaakt (alleen een handgemaakt
print-blad houdt zijn `.print.mscz.svg`). De Coria-`.mxl` van een `.mscz` maakt `fix` op je eigen pc, met MuseScore.
Zie [Pc en GitHub](../../start/producten-pc-en-github/).

{{< cue >}}
Na basispartituur-edit in de catalogus:
```cmd
scripts\layout.cmd content-source\catalogus\DOEL\STAM.mscz
scripts\products.cmd --kinds mscz content-source\catalogus\DOEL
scripts\check.cmd --strict
```
Of producten voor alles: `scripts\products.cmd --kinds mscz content-source`.
`--force` op `products --kinds mscz` als de basispartituur nieuwer is maar dat niet in de
bestandsdatum zichtbaar is.

Na `.vsa`-edit: `scripts\products.cmd --kinds vsa` en commit de `.vsa`
samen met de geschreven afgeleiden.
{{< /cue >}}

**Wat je nu doet:** afgeleiden opnieuw laten maken nadat de **bron** is
gewijzigd, en controleren of preview en `check` geen verouderde-afgeleiden-
banner of -fout tonen.

**Afgeleiden** = bestanden die uit een bron komen en niet zelf die bron zijn.
Basispartituur: `{stam}.mscz.mxl` (een `.mscz.svg` wordt niet meer gemaakt). VSA: `{stam}.vsa.svg`
en eventueel `{stam}.vsa.mvsa`. De bron blijft de
plek waar je editet (basispartituur-`.mscz` of `.vsa`).

**Wanneer:** na elke inhoudelijke wijziging aan een basispartituur-`.mscz` of
catalogus-`.vsa` die al gepubliceerd wordt, vóór je opnieuw
`publicatiestatus: reviewable` (of hoger) zet. Eerste keer basispartituur-producten:
[Coria en SVG](../pdf-en-coria/). Eerste keer VSA:
[.vsa schrijven](../../vsa/maken-en-wijzigen/).

## Basispartituur: volgorde (niet omdraaien)

1. Basispartituur in MuseScore 4 bewerken → Opslaan.
2. **Opnieuw normaliseren** (`scripts\layout.cmd` op diezelfde basispartituur).
3. **Producten** (`products.cmd --kinds mscz` op de catalogus-map).
4. **`check --strict`**.
5. Preview: koormap-slot openen; plaatje en **Oefenen** testen.

Sla je stap 2 over, dan kunnen SVG/Coria een basispartituur met verouderde layout of
reciteertoon-encoding weergeven. Sla je stap 3 over, klaagt `check` of toont
de preview een rode banner dat de basispartituur-afgeleiden niet bij de partituur-hash horen.

## Basispartituur: stap voor stap

1. Sla de basispartituur-`.mscz` op in het **bibliotheek** (niet alleen in `_werk`).
2. Normaliseer opnieuw:

```cmd
scripts\layout.cmd content-source\catalogus\trisagion\8a-nederlands\hemelum\trisagion-8a-nederlands-hemelum.mscz
```

3. Maak Coria-`.mxl` en SVG opnieuw:

```cmd
scripts\products.cmd --kinds mscz content-source\catalogus\trisagion\8a-nederlands\hemelum
```

4. Controleer:

```cmd
scripts\check.cmd --strict
```

5. Lokale preview (poort **18732**): open het koormap-slot; test het
   plaatje en **Oefenen**.

## VSA-afgeleiden

Na een wijziging in de catalogus-`.vsa`:

```cmd
scripts\products.cmd --kinds vsa
scripts\check.cmd --strict
```

Commit bron en afgeleiden samen. Banner “VSA-afgeleiden niet in orde”: zelfde commando’s. Mappen met
`manueel: true` doen **niet** mee — daar houd jij de afgeleiden zelf bij.

## Print-`.mscz`

Een bestand dat op `.print.mscz` eindigt, wordt door `products --kinds mscz`
overslagen. PDF (en eventuele Coria-`.mxl`) maak je handmatig — zie
[Print-.mscz](../print-mscz/).

### Banner of check-fout

| Symptoom | Meest waarschijnlijke oorzaak | Actie |
| --- | --- | --- |
| Preview-banner: basispartituur-afgeleiden niet in orde | MXL/SVG niet vernieuwd na basispartituur-edit | Basispartituur-stappen 2–4 opnieuw |
| Preview-banner: VSA-afgeleiden niet in orde | `.vsa.svg` of `.vsa.mvsa` ontbreekt of is ouder dan `.vsa` | `products --kinds vsa` + commit |
| `check` weigert Coria-`.mxl` | Verkeerde `.mxl` (bijv. uit `input\`) of verouderd product | Alleen bibliotheek-producten uit `products --kinds mscz` / `products --kinds vsa` |
| Producten lijken niet te vernieuwen | Tijdstempels kloppen niet | `products.cmd --kinds mscz … --force` of `products.cmd --kinds vsa … --force` |

Meer storingen: [Als het misgaat](../../publiceren/als-het-misgaat/).

## Klaar als

`check --strict` is groen; basispartituur-MXL/SVG horen bij de huidige basispartituur; VSA-afgeleiden
horen bij de huidige `.vsa` (tenzij handmatig); preview toont geen
verouderde-afgeleiden-banner.

{{< navbuttons "Print-.mscz|/handleiding/mscz/print-mscz/" "Catalogus en koormap|/handleiding/publiceren/bladermap/" >}}
