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

{{< commandos >}}
{{< commando "scripts\products.cmd --kinds tekstblad [PAD]" "maakt de schermweergave" >}}
Maakt `{stam}.tekstblad.scherm.html` en de SVG's voor de `::: vsa-notatie`-blokken.

```cmd
scripts\products.cmd --kinds tekstblad content-source\catalogus\<zangstuk>
```

Opties: `--force` (overschrijven), `--dry-run`.
{{< /commando >}}
{{< commando "scripts\pdf.cmd MAP" "maakt een blad-PDF voor controle" >}}
Maakt {{< formaat "pdf" "index.md.pdf" >}}. Op de site doet de Pages-bouw dit; het bestand staat niet in git.
{{< /commando >}}
{{< commando "scripts\check.cmd --strict" "controleert" >}}
Controleert producten en bouwt de site; schrijft zelf niets.
{{< /commando >}}
{{< /commandos >}}

{{< navbuttons "Als het misgaat|/handleiding/tekstblad/als-het-misgaat/" "Tekstblad|/handleiding/tekstblad/" >}}
