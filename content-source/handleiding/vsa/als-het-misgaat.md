---
title: "VSA: als het misgaat"
linkTitle: "Als het misgaat"
weight: 45
---

# VSA: als het misgaat

Algemene uitleg van de opbouw van een melding: [Foutmeldingen](../../scripts/foutmeldingen/).
Meer storingen bij publiceren: [Als het misgaat](../../publiceren/als-het-misgaat/).

{{< niveau stap >}}
| Wat je ziet | Wat er aan de hand is | Wat je doet |
| --- | --- | --- |
| Rode banner "VSA-afgeleiden niet in orde", of `check` rood | `.vsa.svg` of `.vsa.mvsa` ontbreekt of is ouder dan de `.vsa` | `scripts\products.cmd --kinds vsa`, daarna `check`; commit bron en bestanden samen |
| Hugo-waarschuwing "SVG ontbreekt" | `{stam}.vsa.svg` staat niet naast de `.vsa` | Zelfde commando; `check` alleen maakt het niet |
| `vsa validate` geeft een melding | De fout zit in de gezongen tekst, niet in het programma | Verbeter de notatie op de genoemde regel; tekens weghalen om de melding stil te krijgen is geen oplossing |
{{< /niveau >}}

{{< niveau opties >}}
| Code | Betekenis | Oplossing |
| --- | --- | --- |
| `VSA-SYNTAX-EMPTY-SCOPE` | `{}` gevonden | Zet tekst in de scope |
| `VSA-SYNTAX-UNCLOSED-SCOPE` / `-UNEXPECTED-CLOSE-BRACE` | `{` zonder `}` / losse `}` | Scope afsluiten of herstellen |
| `VSA-SYNTAX-WHITESPACE-IN-SCOPE` | Spatie binnen `{...}` | Tekst splitsen buiten de scope |
| `VSA-SYNTAX-UNCLOSED-PITCH-MARKER` / `-PITCH-MARKER-MISSING-COLON` | `[` zonder `]` / zonder `:` | Gebruik bijvoorbeeld `[:]` |
| `VSA-SYNTAX-INVALID-PITCH-TRANSITION` | Ongeldige `[oud:nieuw]` | Geldige EHM aan beide zijden |
| `VSA-SEMANTIC-MODIFIER-COUNT-MISMATCH` | Hoogte- en lengteposities passen niet | Samengestelde modifiers nalopen |
| `VSA-SEMANTIC-HEIGHT-MARKER-MISMATCH` | Markering wijkt af van de berekende cursor | Markering of scopes aanpassen |
| `VSA-SEMANTIC-PITCH-TRANSITION-MISMATCH` | Linkerkant van de overgang klopt niet | `[oud:nieuw]` of voorgaande notatie aanpassen |
| `VSA-SYLLABIFY-MISSING-HYPHENS` | Plat woord zonder soft `-` | Soft `-` zetten of woord op de uitzonderingslijst |
| `VSA-SYLLABLE-DICT-MISMATCH` / `-UNKNOWN` | Vorm wijkt af van of ontbreekt in de woordenlijst | Bron aanpassen; woordenlijst aanvullen alleen na goedkeuring |
| `@include-vsa zoek= wordt niet meer ondersteund` | Verwijderde vorm | Gebruik `id=` of `lokaal=` |

Bron: {{< vsadoc "reference/diagnostics" "VSA-tooling: diagnostics" >}}. Foutcodes van de bibliotheek-scripts:
[Foutmeldingen](../../scripts/foutmeldingen/).
{{< /niveau >}}

{{< navbuttons "Opnemen en publiceren|/handleiding/vsa/opnemen-en-publiceren/" "Naslag|/handleiding/vsa/naslag/" >}}
