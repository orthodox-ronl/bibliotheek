---
title: "Basispartituur → .mvsa"
linkTitle: "Basispartituur"
weight: 20
---

# Basispartituur → .mvsa

Een **basispartituur-`.mscz`** (MuseScore) is geen bron meer voor producten. Dit
werktraject zet zo'n bestand om naar een **`.mvsa`**; daaruit komen het plaatje op de
site, het bestand voor Coria en de mp3. Er is geen aparte `mscz`-straat meer in
`products`.

{{< cue >}}
Na normaliseren en review in MuseScore 4:
```cmd
scripts\import-mvsa.cmd pad\naar\bestand.mscz
```
Daarna werk je in de `.mvsa`, en `scripts\fix.cmd --strict` (twee keer) maakt de rest.
Geen `*.print.mscz` in deze keten.
{{< /cue >}}

## Waartoe

Een vierstemmig (of meer) blad in de catalogus moet op de site als plaatje leesbaar
zijn en via **Oefenen** (tip-icoon **♪**) in Coria afspeelbaar. Dat gaat via de
`.mvsa`; de `.mscz` blijft het MuseScore-origineel (bewaar het onder
`content-source\input\archief-bronnen\`).

## Eindresultaat en criteria

| Bestand (in de bladermap) | Rol |
| --- | --- |
| `{stam}.mvsa` | Canonieke bron |
| `{stam}.mvsa.mxl`, `{stam}.mvsa.mp3` | MusicXML voor Coria en preview-audio (afgeleiden) |
| `{stam}.mscz.mvsa` | Bewerkvorm (import); niet ongewijzigd in de catalogus |

**Klaar** als: de `.mvsa` en zijn afgeleiden vers zijn en de colofonregel
**Bibliotheek-id:** klopt met het pad; `check --strict` is groen.

## Wanneer wel / wanneer niet

| Wel | Niet |
| --- | --- |
| Een meerstemmig stuk dat je in MuseScore opmaakt of ontvangt | Bestandsnaam eindigt op `.print.mscz` → [Print-vel](../print-vel/) |
| Na opkuisen, `layout` en review | Ruwe Capella-`.mxl` zonder basispartituur |
| | Alleen eenstemmige tekst → [VSA](../vsa/) |

## Volgorde (bestanden)

1. Ruw materiaal via [Opnemen](../opnemen-in-catalogus/) (of al in `_werk\`).
   Inhoudelijk opkuisen: [Opkuisen](../../mscz/opkuisen/).
2. Normaliseren naar basispartituur-standaard:

```cmd
scripts\layout.cmd pad\naar\bestand.mscz
```

   HOW: [Standaard-.mscz](../../mscz/standaard-mscz/).
3. Review in MuseScore 4, daarna opnieuw `layout` indien nodig.
   HOW: [Reviewen](../../mscz/reviewen/).
4. Omzetten naar `.mvsa` met `mscz mvsa` (in de bibliotheek:
   `scripts\import-mvsa.cmd`). HOW: [Omzetten](../../mscz/omzetten/).
5. Catalogus-id in colofon/meta (lokaal vaak al via `check`):

```cmd
scripts\ensure-bibliotheek-id.cmd
```

6. De `.mvsa` in de catalogus zetten: `bieb accepteer` — zie
   [Opnemen](../opnemen-in-catalogus/). Daarna maakt `scripts\fix.cmd --strict`
   de producten (MuseScore is daarvoor niet nodig).
7. Site zichtbaar maken: [Site-build](../site-build/).

## Automatisch (CI)

Op GitHub Actions (workflow `pages.yml`) controleert `ensure_bibliotheek_id.py
--check-only` of het catalogus-id klopt. MuseScore draait nooit in de CI; het wordt
alleen lokaal gebruikt door het commando `mscz` (omzetten, normaliseren).

`check` schrijft geen producten. Ontbrekende catalogus-ids zet je met
`ensure-bibliotheek-id`; `check` meldt ze alleen.

## Handmatig

| Situatie | Commando | Man-page |
| --- | --- | --- |
| Layout / normaliseren | `scripts\layout.cmd` `<pad>` | [layout](../../scripts/layout/) |
| Omzetten naar `.mvsa` | `scripts\import-mvsa.cmd` `<pad>` | [import-mvsa](../../scripts/import-mvsa/) |
| Catalogus-id in `.mscz` | `scripts\ensure-bibliotheek-id.cmd` | [ensure-bibliotheek-id](../../scripts/ensure-bibliotheek-id/) |
| Alles vóór commit | `scripts\check.cmd --strict` | [check](../../scripts/check/) |

## Zie ook

- [MuseScore](../../mscz/)
- [Publicatiecontrole](/handleiding/start/publicatiecontrole/)

{{< navbuttons "Opnemen|/handleiding/werktrajecten/opnemen-in-catalogus/" "VSA|/handleiding/werktrajecten/vsa/" >}}
