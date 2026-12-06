---
title: "Tekstblad naslag"
linkTitle: "Naslag"
weight: 50
---

# Tekstblad naslag

## Bestanden

| Bestand (in de catalogusmap) | Rol |
| --- | --- |
| `{stam}.tekstblad.md` | Canonieke bron; nooit een Hugo-pagina |
| `{stam}.tekstblad.scherm.html` | Schermvorm met notatie als plaatje |
| `{stam}-…-block-N.svg` | Getekende notatieblokken |
| `index.md.pdf` | Blad voor het download-icoon (niet in git) |

## Frontmatter

| Sleutel | Waarde | Betekenis |
| --- | --- | --- |
| `build.render` | `never` | Geen eigen pagina |
| `build.list` | `never` | Niet in lijsten |

## Blokken

| Blok | Betekenis |
| --- | --- |
| `::: vsa-notatie` ... `:::` | Notatie in [VSA-notatie](../../vsa/naslag/#notatie), getekend als SVG |

## Commando's

| Commando | Doel |
| --- | --- |
| `scripts\products.cmd --kinds tekstblad [pad] [--force] [--dry-run]` | Scherm-HTML en SVG's |
| `scripts\pdf.cmd <map>` | Blad-PDF voor controle |
| `scripts\check.cmd --strict` | Controleren |

{{< navbuttons "Als het misgaat|/handleiding/tekstblad/als-het-misgaat/" "Tekstblad|/handleiding/tekstblad/" >}}
