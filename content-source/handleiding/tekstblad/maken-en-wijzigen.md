---
title: "Tekstblad maken en wijzigen"
linkTitle: "Maken en wijzigen"
weight: 10
---

# Tekstblad maken en wijzigen

**Wat je nu doet:** een `{stam}.tekstblad.md` schrijven of aanpassen.

**Dit gaat ervan uit dat** je in de map `bibliotheek` op je pc werkt, in het opdrachtvenster ([Wat heb je nodig](../../start/wat-heb-je-nodig/)), en dat het
bestand in de catalogus staat, in `content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>\`.

{{< niveau stap >}}
1. Open (of kopieer als voorbeeld) een bestaand tekstblad, bijvoorbeeld in `content-source\catalogus\dialoog-met-diaken\default\hemelum\`.
2. Zorg dat bovenaan de {{< begrip "frontmatter" >}} staat met `build:` en daaronder `render: never` en `list: never`.
3. Typ de tekst. Wil je een stukje notatie, zet dat dan in een blok:

   ```text
   ::: vsa-notatie
   ...regels in VSA-notatie...
   :::
   ```

   Zie de [VSA-notatie](../../vsa/naslag/#notatie).
4. Maak de schermtekening van die blokken:

   ```cmd
   scripts\products.cmd --kinds tekstblad content-source\catalogus\<zangstuk>
   ```

5. Maak voor jezelf de PDF om te controleren: `scripts\pdf.cmd content-source\catalogus\<zangstuk>`.
{{< /niveau >}}

{{< niveau opties >}}
| Wat | Regel |
| --- | --- |
| Bron | `{stam}.tekstblad.md`; mag HTML bevatten |
| Notatieblokken | `::: vsa-notatie`; zonder zulke blokken doet `products --kinds tekstblad` niets |
| Opties | `products --kinds tekstblad [pad] [--force] [--dry-run]` |
| Overgeslagen | Bestanden in `input\` en mappen met `manueel: true` |
| PDF | `index.md.pdf`; hoort niet in git, `pdf.cmd` is voor je eigen controle |
{{< /niveau >}}

**Klaar als:** de bron frontmatter `build: render: never` heeft en, bij notatieblokken, de scherm-HTML en SVG's erbij staan.

{{< navbuttons "Tekstblad|/handleiding/tekstblad/" "Binnenhalen|/handleiding/tekstblad/binnenhalen/" >}}
