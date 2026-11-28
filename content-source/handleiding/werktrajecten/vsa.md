---
title: "VSA → SVG en zetting"
linkTitle: "VSA"
weight: 30
---

# VSA → SVG en zetting

Dit werktraject maakt uit een canonieke **`.vsa`** in de catalogus
een scherm-SVG en, als er een zetting voor het stuk is, een meerstemmige
`{stam}.vsa.mvsa` met eigen afgeleiden. Representatie-id: `vsa`.

{{< cue >}}
Na een werkende `{stam}.vsa` in de bladermap:
```cmd
scripts\products.cmd --kinds vsa content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>
check --strict
```
{{< /cue >}}
## Waartoe

Eenstemmige notatie (antifoon, communievers, tropaar-regels, …) moet op
de cataloguspagina als plaatje verschijnen en, met een zetting, via **Oefenen** in Coria
afspeelbaar zijn — zonder een volledige MuseScore-basispartituur.

## Eindresultaat en criteria

| Output | Rol |
| --- | --- |
| `{stam}.vsa` in de bladermap | Canonieke bron (YAML: `do`, `mode`, `tempo`) |
| `{stam}.vsa.svg` naast de `.vsa` | Alleen notatie op het scherm; stamp `vsa-source-sha256` |
| `{stam}.vsa.mvsa` (met zetting) | Meerstemmige schets; haar `.vsa.mvsa.mxl` is voor **Oefenen** |
| `{stam}.vsa.mp3` en `{stam}.vsa.lyrics.txt` | Preview-audio en zoektekst |
| `static\vsa\bladermap\…\*.svg` | Legacy fallback, alleen zolang `{stam}.vsa.svg` ontbreekt (`python scripts\sync_oefenhoek_index.py --svg`; geen stamp) |

**Klaar** als: `vsa validate` stil is; de sibling-SVG zichtbaar is via shortcode `bieb`;
`check_vsa_products` (onder `check --strict`) is groen.

**Waarom geen lettergreepstreepjes in de canonieke `.vsa`?** Orthografische
`-` (Pyphen) helpt preview-audio (één kwartnoot per lettergreep),
maar hoort niet op het gepubliceerde SVG. `products --kinds vsa` roept
`vsa svg` en `vsa mvsa` aan (alleen wat verouderd is);
audio syllabify’t apart tijdelijk. Die tekst wordt niet teruggeschreven
naar `{stam}.vsa`. Een experimentele sidecar `{stam}.syl.vsa` is **geen**
bron voor SVG, `products --kinds vsa` of `products --kinds audio`.

## Wanneer wel / wanneer niet

| Wel | Niet |
| --- | --- |
| Eenstemmige tekst op bekende melodie | Vierstemmig blad → [Basispartituur](../basispartituur/) |
| catalogus-uitvoeringsvorm met `.vsa` | VSA alleen op een demo-/handleidingpagina → [Ingebedde VSA](../ingebedde-vsa/) |
| | Printvel met handmatige PDF → [Print-vel](../print-vel/) |
| | Map met `manueel: true` (pipeline slaat auto-producten over) |

## Volgorde (bestanden)

1. Schrijf of herstel `{stam}.vsa`. HOW:
   [.vsa schrijven](../../vsa/1-vsa-schrijven/).
2. Neem op in de catalogus indien nodig:
   [Opnemen](../opnemen-in-catalogus/) (`bieb accepteer`).
3. Scherm-`.vsa.svg` en (met zetting) `.vsa.mvsa` met afgeleiden:

```cmd
scripts\products.cmd --kinds vsa content-source\catalogus\eniggeboren-zoon
```

4. Controleer: `check --strict` (validate + publicatiecontrole + Hugo).
5. Site bekijken: `serve` → http://127.0.0.1:18732/

Het scherm toont `{stam}.vsa.svg`. **Oefenen** gebruikt de
`.vsa.mvsa.mxl`. Downloaden doet de lezer met het **download-icoon**
(blad-PDF, zie [pdf](../../scripts/pdf/)).

## Automatisch (CI)

- **Wel:** `check_vsa_products.py` controleert of `{stam}.vsa.svg` (en
  de `.vsa.mvsa`) bij de canonieke `.vsa` passen. Pages-CI faalt bij
  missing/stale.
- **Wel:** `python scripts\sync_oefenhoek_index.py --svg` vernieuwt het legacy-plaatje vóór
  Hugo (geen stamp). Dat plaatje telt alleen als de sibling-SVG er
  nog niet is.
- **Niet:** stilzwijgend verouderde producten herschrijven zonder commit.
  Vernieuw lokaal met `products --kinds vsa` en commit de geschreven
  bestanden mee. `check` maakt die bestanden niet.

## Handmatig

| Situatie | Commando | Man-page |
| --- | --- | --- |
| `.vsa.svg` + `.vsa.mvsa` en afgeleiden | `scripts\products.cmd --kinds vsa` `[map]` | [products (vsa)](../../scripts/vsa-products/) |
| Alles vóór commit | `scripts\check.cmd --strict` | [check](../../scripts/check/) |

## Zie ook

- Optioneel tropaar toon 4: [Template SATB](../../vsa/2-template-satb/)
- [validate](../../scripts/validate/) · [check](../../scripts/check/)

{{< navbuttons "Basispartituur|/handleiding/werktrajecten/basispartituur/" "Print-vel|/handleiding/werktrajecten/print-vel/" >}}
