---
title: ".mvsa maken en wijzigen"
linkTitle: "Maken en wijzigen"
weight: 10
---

# .mvsa maken en wijzigen

**Wat je nu doet:** meerstemmige muziek met tekst typen in een `.mvsa`-bestand en laten controleren.

**Dit gaat ervan uit dat** je in de map `bibliotheek` op je pc werkt, in het opdrachtvenster
([Wat heb je nodig](../../start/wat-heb-je-nodig/)), dat het programma `mvsa` beschikbaar is (het komt mee met
VSA-tooling) en dat je `.mvsa` in de catalogus staat, in
`content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>\`. Een bestand van elders: [Binnenhalen](../binnenhalen/).

{{< niveau stap >}}
1. Kopieer een bestaand `.mvsa` uit de catalogus als voorbeeld, of begin met dit voorbeeld (regels onder elkaar,
   geen lege regel ertussen):

   ```text
   @do F4
   @mode major

   L: Al-le-lu-ia  | Al-le-lu-ia  ||
   S: do re mi fa  | fa mi re do  ||
   A: do do re re  | re re do do  ||
   T: mi mi fa la  | la fa mi mi  ||
   B: do do do do  | re do do do  ||
   ```

   (Een eenvoudig voorbeeld om de opbouw te zien; de noten zijn verzonnen.)

   De regel met `L:` is de tekst, de regels `S:`, `A:`, `T:`, `B:` zijn de stemmen. Elke regel eindigt met `|` of `||`.
2. Elke maat heeft op alle regels evenveel posities (een lettergreep of een noot telt als één).
   Typ lettergrepen met streepjes (`Al-le-lu-ia`) en houd de maatstrepen onder elkaar.
3. Controleer in het opdrachtvenster:

   ```cmd
   mvsa validate content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>\<stam>.mvsa
   ```

   Geen uitvoer en geen fout betekent: goed. Een waarschuwing mag; een fout moet je oplossen.
4. Laat het bestand netjes uitlijnen: `mvsa kuiser <bestand>`. Daarna weer valideren.
5. Klaar? Dan [opnemen en publiceren](../opnemen-en-publiceren/).
{{< /niveau >}}

{{< niveau opties >}}
| Doel | Gereedschap | Opmerking |
| --- | --- | --- |
| Controleren | `mvsa validate <bestand-of-map>` | Exitcode 0 = geen errors, 1 = minstens één error |
| Canonieke vorm (kolomuitlijning, `&`-padding) | `mvsa kuiser`, `mvsa normalize` | Tooling schrijft de standaardlayout |
| Lettergrepen afbreken | `mvsa syllabify` | Met het woordenboek van de bibliotheek |
| Transponeren | `mvsa transpose` | |
| Voorbeeld bekijken | `mvsa svg`, `mvsa mxl`, `mvsa mp3` | Zie [Omzetten](../omzetten/) |
| Eén eenstemmige stem eruit halen | `mvsa vsa --voice S` | Product, geen nieuwe bron |

Schrijfregels in het kort: regelidentifier, directives (`@do`, `@mode`, `@oct`, `@sectie`, `@tempo`, ...), uitvoeraanwijzingen en
maatstrepen staan als tabellen in de [Naslag](../naslag/). Voor de hoogte- en lengtetekens (EHM, ELM) geldt dezelfde
[notatie als bij VSA](../../vsa/naslag/#notatie).
{{< /niveau >}}

## Een stem splitsen (bijvoorbeeld twee basstemmen) {#stem-splitsen}

Zingt een stem in twee partijen, dan zet je onder de regel `B:` een tweede regel `B2:` (voor de sopraan `S2:`, voor de
alt `A2:`, voor de tenor `T2:`):

```text
L:  Heer_ ont-ferm_ U__ ||
S:  mi    mi  mi    mi  ||
A:  do    do  do    do  ||
T:  so    so  so    so  ||
B:  do    do  so-   do  ||
B2: do    do  so-   do- ||
```

- `B2` zingt dezelfde tekst in hetzelfde ritme als `B`. Houdt `B2` binnen een melisma een toon langer aan, schrijf dan
  `-` (zelfde toon).
- Schrijf `B2:` alleen in de systemen waar de tweede bas iets anders zingt. **Waar de regel ontbreekt, zingt `B2` mee
  met `B`**, ook in de oefenspeler. Staat de regel er wel, vul dan alle maten van dat systeem.
- Begint `B2:` na zo'n stuk met `-`, dan is dat de toon die de tweede bas het laatst met `B` meezong.
- De volgorde van de regels in een systeem kies je zelf. Zet er geen lege regel tussen.
- `B` zelf mag nooit ontbreken. Moet een stem echt zwijgen, schrijf dan `r` (rust): weglaten is niet zwijgen.
- Alles met dezelfde eerste letter komt op dezelfde notenbalk. Daarom moet de naam met `S`, `A`, `T` of `B` beginnen.
  Op een balk passen hoogstens vier stemmen.
- In de partituur zie je één noot waar beide gelijk zingen, en twee noten waar ze verschillen.
- In de oefenspeler kies je **B1** (Bas 1) of **B2** (Bas 2). De inzet laat beide beginnoten horen.

**Klaar als:** `mvsa validate` geen errors meldt.

{{< navbuttons "mvsa|/handleiding/mvsa/" "Binnenhalen|/handleiding/mvsa/binnenhalen/" >}}
