---
title: "frontmatter-canoniek"
linkTitle: "frontmatter-canoniek"
weight: 127
---

# NAME

`scripts\frontmatter-canoniek.cmd` - frontmatter van `.vsa` / `.mvsa` in de canonieke vorm zetten

# SYNOPSIS

```cmd
scripts\frontmatter-canoniek.cmd pad\naar\bestand.vsa
scripts\frontmatter-canoniek.cmd --check pad\*.vsa
scripts\frontmatter-canoniek.cmd --in-place pad\naar\bestand.vsa
```

# DESCRIPTION

De {{< begrip "frontmatter" "YAML-kop" >}} bovenaan een `.vsa` of `.mvsa`
heeft een vaste, gedocumenteerde vorm (zie de spec
`docs\specs\vsa-frontmatter.md`). Dit script brengt een bestand in die
canonieke vorm: het **haalt lege velden en niet-gedocumenteerde velden weg**.
Het voegt zelf geen inhoud toe en wijzigt de noten of de gezongen tekst niet.

| Modus | Wat er gebeurt |
| --- | --- |
| *(zonder optie)* | Toont het resultaat per bestand op het scherm; het bestand zelf blijft ongewijzigd |
| `--check` | Meldt alleen of er iets weggehaald **zou** worden. Afsluitcode 1 als er werk is |
| `--in-place` | Schrijft het bestand daadwerkelijk opnieuw |

Begin met `--check` of zonder optie, kijk wat er verandert, en pas daarna
`--in-place` toe. Het commando accepteert meerdere bestanden of een patroon
zoals `pad\*.vsa`.

# SEE ALSO

[taal](../taal/), [validate](../validate/), [fix](../fix/),
[.vsa naslag](/handleiding/vsa/naslag/)
