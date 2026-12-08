---
title: "plan"
linkTitle: "plan"
weight: 126
---

# NAME

`scripts\plan.cmd` - leesbaar overzicht van alle productstraten (alleen lezen)

# SYNOPSIS

```cmd
scripts\plan.cmd
scripts\plan.cmd --lijst
scripts\plan.cmd --vergelijk
scripts\plan.cmd --json plan.json
scripts\plan.cmd [root] [--contract] [--geen-pdf]
```

# DESCRIPTION

`plan` laat zien **wat er gemaakt gaat worden**, zonder iets te maken of te
wijzigen. Het loopt de catalogus langs per productstraat (bijvoorbeeld `.vsa`
naar SVG, `.mvsa` naar MusicXML, `.mscz` naar MusicXML en SVG) en telt per
straat hoeveel producten ontbreken of verouderd zijn. Gebruik het vooral
**voordat** je [products](../products/) of [fix](../fix/) draait: dan weet je
hoe groot het werk is en kun je beslissen of je het nu doet.

Het script schrijft nergens bestanden, behalve als je zelf `--json` opgeeft.

## Opties

| Optie | Wat het doet |
| --- | --- |
| *(geen)* | Samenvatting per straat |
| `--lijst` | Toont ook elk te maken product, per bestand |
| `--vergelijk` | Vergelijkt met `data\check-fixlist.json` en toont de **gaten**: wat `check` meldt maar waar geen straat voor is. Draai daarvoor eerst [check](../check/) |
| `--json BESTAND` | Schrijft het plan als JSON naar dat bestand |
| `--contract` | Controleert ook het MusicXML-contract. Dit is **traag** |
| `--geen-pdf` | Slaat de `index.md`-PDF's over (sneller) |
| `root` | Andere map dan de standaard-catalogus |

# VOORWAARDEN

- De map `bibliotheek` op je pc, met het VSA-tooling-commando `vsa` beschikbaar
  (het script controleert dat zelf via `_ensure`).
- Voor `--vergelijk`: eerst `scripts\check.cmd` gedraaid.

# SEE ALSO

[products](../products/), [fix](../fix/), [check](../check/),
[wis-producten](../wis-producten/), [Werktrajecten](/handleiding/werktrajecten/)
