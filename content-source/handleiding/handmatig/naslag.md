---
title: "Handmatig naslag"
linkTitle: "Naslag"
weight: 50
---

# Handmatig naslag

## Bestanden

| Bestand | Rol |
| --- | --- |
| `{stam}.mscz` | Bron van een handmatig blad (nieuw) |
| `{stam}.print.mscz` | Legacy-naam van de bron; scripts laten het met rust |
| `{stam}.mscz.pdf` | PDF (nieuw) |
| `{stam}.print.pdf`, `{stam}.pdf` | PDF (legacy) |
| Coria-`.mxl`, `.vsa` | Optioneel, alleen als je ze zelf bijhoudt |

## Instelling

| Sleutel | Waarde | Betekenis |
| --- | --- | --- |
| `manueel` | `true` | Afgeleiden in deze map niet automatisch bijwerken; gele beheerdersmelding |

## Wat de scripts overslaan bij manueel

| Script | Gedrag |
| --- | --- |
| `scripts\layout.cmd` | Weigert `*.print.mscz` |
| `products --kinds mscz` | Slaat mappen met `manueel: true` en `*.print.mscz` over |
| `products --kinds vsa` | Slaat de map over |
| `check --strict` | Partituur- en VSA-publicatiecontrole slaan de map over |

Zie ook [Publicatiecontrole](../../start/publicatiecontrole/).

{{< navbuttons "Als het misgaat|/handleiding/handmatig/als-het-misgaat/" "Handmatig|/handleiding/handmatig/" >}}
