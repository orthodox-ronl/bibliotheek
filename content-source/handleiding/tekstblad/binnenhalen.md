---
title: "Tekstblad binnenhalen"
linkTitle: "Binnenhalen"
weight: 15
---

# Tekstblad binnenhalen

**Wat je nu doet:** een tekst die je van elders hebt (een document, een site, een andere repository) geschikt maken als tekstblad.

**Dit gaat ervan uit dat** je in de map `bibliotheek` op je pc werkt ([Wat heb je nodig](../../start/wat-heb-je-nodig/)) en het {{< begrip "doel-id" >}} weet.

{{< niveau stap >}}
1. Zet het origineel in `content-source\input\<herkomst>\` ({{< begrip "werkbank" >}}); laat het ongemoeid.
2. Maak een nieuw bestand `<stam>.tekstblad.md` in de doelmap van de catalogus en plak de tekst erin (als gewone tekst, zonder opmaak uit het oorspronkelijke programma).
3. Zet bovenaan de frontmatter met `build: render: never` en `list: never`.
4. Staat er notatie in die je al in VSA hebt? Zet die in een `::: vsa-notatie`-blok.
5. Verder bij [Maken en wijzigen](../maken-en-wijzigen/).
{{< /niveau >}}

{{< niveau opties >}}
- Auteursrecht en bron: noteer de herkomst in de tekst of frontmatter; korte namen: [Uitgave-bronnen](../../start/uitgave-bronnen/).
- Een Word- of PDF-bron wordt niet automatisch omgezet; typ of plak als tekst en controleer hem.
- Een tekstblad met meerdere stukken voor een koormap: zie [pdf](../../scripts/pdf/).
{{< /niveau >}}

{{< navbuttons "Maken en wijzigen|/handleiding/tekstblad/maken-en-wijzigen/" "Omzetten|/handleiding/tekstblad/omzetten/" >}}
