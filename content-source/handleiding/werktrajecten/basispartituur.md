---
title: "Basispartituur → SVG en Coria"
linkTitle: "Basispartituur"
weight: 20
---

# Basispartituur → SVG en Coria

Dit werktraject maakt uit een **basispartituur-`.mscz`** (MuseScore) de
bestanden voor het scherm en om in Coria te oefenen. Representatie-id:
`partituur`.

{{< cue >}}
Na normaliseren en review in MuseScore 4:
```cmd
scripts\products.cmd --kinds mscz content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>
```
Daarna `scripts\check.cmd --strict`. Geen `*.print.mscz` in deze keten.
{{< /cue >}}

## Waartoe

Een vierstemmig (of meer) blad in de catalogus moet op de site als
plaatje leesbaar zijn en via **Oefenen** (tip-icoon **♪**) in Coria afspeelbaar. Dit
traject houdt scherm-SVG en Coria-`.mxl` synchroon met de canonieke
basispartituur.

## Eindresultaat en criteria

| Bestand (in de bladermap) | Rol |
| --- | --- |
| `{stam}.mscz` | Canonieke basispartituur |
| `{stam}.mscz.svg` | Notatie op het scherm |
| `{stam}.mscz.mxl` (doel) of legacy `{stam}.mxl` / `{stam}.partituur.mxl` | MusicXML voor Coria |

**Klaar** als: MXL en SVG bij de huidige `.mscz` passen; de colofonregel **Bibliotheek-id:** klopt met het pad;
`check_mscz_products` (onderdeel van `check --strict`) is groen.
Meerdere producten van hetzelfde type in één map → expliciete
doelvorm (zie [Publicatiecontrole](/handleiding/start/publicatiecontrole/)).

## Wanneer wel / wanneer niet

| Wel | Niet |
| --- | --- |
| Gewoon oefenmateriaal: één tekst, standaardlayout, automatische Coria | Bestandsnaam eindigt op `.print.mscz` → [Print-vel](../print-vel/) |
| Na opkuisen, `layout`, en review | Ruwe Capella-`.mxl` zonder basispartituur |
| | Alleen eenstemmige tekst → [VSA](../vsa/) |

## Volgorde (bestanden)

1. Ruw materiaal via [Opnemen](../opnemen-in-catalogus/) (of al in
   `_werk\`). Inhoudelijk opkuisen: [Opkuisen](../../mscz/opkuisen/).
2. Normaliseren naar basispartituur-standaard:

```cmd
scripts\layout.cmd pad\naar\bestand.mscz
```

   HOW: [Standaard-.mscz](../../mscz/standaard-mscz/).
3. Review in MuseScore 4, daarna opnieuw `layout` indien nodig.
   HOW: [Reviewen](../../mscz/reviewen/).
4. Bestand in de catalogus (als dat nog niet zo is):
   `bieb accepteer` — zie [Opnemen](../opnemen-in-catalogus/).
5. Catalogus-id in colofon/meta (lokaal vaak al via `check`):

```cmd
scripts\ensure-bibliotheek-id.cmd
```

6. Coria-`.mxl` en scherm-SVG exporteren:

```cmd
scripts\products.cmd --kinds mscz content-source\catalogus\trisagion\8a-nederlands\hemelum
```

   Of heel `content-source`. `--force` als producten ouder zijn dan de
   `.mscz`. HOW: [Coria en SVG](../../mscz/pdf-en-coria/).
7. Site zichtbaar maken: [Site-build](../site-build/).

Voorbeeldbladermap:
`content-source\catalogus\trisagion\8a-nederlands\hemelum\`.

## Automatisch (CI)

Op GitHub Actions (workflow `pages.yml`):

- **Wel:** `check_mscz_products.py` en `ensure_bibliotheek_id.py --check-only`
  controleren of MXL/SVG bij de `.mscz` passen en of het catalogus-id
  klopt.
- **Niet:** MuseScore-export lokaal (`products --kinds mscz`). De workflow «Producten in CI» maakt
  MXL en SVG voor een `.mscz` en zet ze in een pull request die jij merget; lokaal meldt `check`
  «wacht op CI». Lokaal afdwingen kan met `--force-musescore` of `BIEB_MUSESCORE_LOKAAL=1`;
  zie [Pc en GitHub](/handleiding/start/producten-pc-en-github/).

`check` schrijft die producten niet. Ontbrekende catalogus-ids zet je
met `ensure-bibliotheek-id`; `check` meldt ze alleen.

## Handmatig

| Situatie | Commando | Man-page |
| --- | --- | --- |
| Layout / normaliseren | `scripts\layout.cmd` `<pad>` | [layout](../../scripts/layout/) |
| PDF + Coria | `scripts\products.cmd --kinds mscz` `[map]` | [products (mscz)](../../scripts/mscz-products/) |
| Catalogus-id in `.mscz` | `scripts\ensure-bibliotheek-id.cmd` | [ensure-bibliotheek-id](../../scripts/ensure-bibliotheek-id/) |
| Alles vóór commit | `scripts\check.cmd --strict` | [check](../../scripts/check/) |

## Zie ook

- [Afgeleiden](../../mscz/afgeleiden/)
- [Publicatiecontrole](/handleiding/start/publicatiecontrole/)

{{< navbuttons "Opnemen|/handleiding/werktrajecten/opnemen-in-catalogus/" "VSA|/handleiding/werktrajecten/vsa/" >}}
