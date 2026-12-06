---
title: ".vsa maken en wijzigen"
linkTitle: "Maken en wijzigen"
weight: 10
aliases:
  - /handleiding/vsa/1-vsa-schrijven/
---

# .vsa maken en wijzigen

{{< cue >}}
1. Kopieer een bestaand `.vsa` in de catalogus (bijvoorbeeld eerste antifoon weekdagen Hemelum).
2. Zet het bestand in de catalogus-map; bestandsnaam zonder spaties (publicatiestam).
3. Zet bovenaan YAML met minstens `do`, `mode` en `tempo: 130`.
4. `vsa validate pad\naar\bestand.vsa`
5. Catalogus-`index.md` + slot-pagina (of compositieblad): shortcode `bieb` met de catalogus-id
6. `scripts\products.cmd --kinds vsa` op die map, daarna `scripts\check.cmd --strict`. Commit de `.vsa` samen met de bestanden die `products` erbij schreef.
{{< /cue >}}

**Wat je nu doet:** de gezongen tekst in [VSA-notatie](../naslag/#notatie) zetten en via de
{{< begrip "catalogus" >}} op de site tonen, inclusief oefenen in {{< begrip "coria" >}}. Nog geen
vierstemmig blad — daarvoor is de [volgende pagina](../template-satb/),
alleen voor tropaar toon 4.

**Wanneer:** je hebt de tekst en een bekende melodie, maar nog geen partituur om
van uit te gaan, of je wilt een eenstemmig stuk liever als tekstbestand bijhouden.
Voorbeeld van een {{< begrip "catalogus-id" >}}: `eerste-antifoon/weekdagen/hemelum`.

**Dit gaat ervan uit dat** je in de map `bibliotheek` op je pc werkt, in het
opdrachtvenster ([Wat heb je nodig](../../start/wat-heb-je-nodig/)), en dat je `.vsa`
in de catalogus staat, in `content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>\`.
Heb je zo'n bestand nog niet, of komt het van elders: begin bij
[Binnenhalen](../binnenhalen/).

## Wat de site van je `.vsa` maakt

Voor een `.vsa` die in de catalogus staat (zie hierboven waar) doet de build, op een
gewone eenstemmige catalogus-pagina (geen {{< begrip "basispartituur" >}} ernaast), twee
aparte dingen met hetzelfde bestand:

| Afgeleide | Rol op de pagina | Hoe maak je die |
| --- | --- | --- |
| `{stam}.vsa.svg` naast de `.vsa` | Het **plaatje** dat shortcode `bieb` toont | `scripts\products.cmd --kinds vsa` |
| `{stam}.vsa.mvsa` (met zetting) | Basis voor **Oefenen**, **Beluisteren** en de vierstemmige **Inzet** | Zelfde commando |

`scripts\opkuisen.cmd` past op een `.vsa` **niet** de herstelregels toe die bedoeld zijn
voor partituren uit andere programma's (zie {{< begrip "kuisen" >}}). Met `--analyze` of `--dry-run` kan `opkuisen` wél `vsa validate`
rapporteren; automatische inhoudsfix op `.vsa` bestaat in v1 niet — zie
[opkuisen](/handleiding/scripts/opkuisen/).

Volledig overzicht van de pijplijnen: [Werktrajecten](/handleiding/werktrajecten/)
(VSA-werktraject: [VSA → SVG en Coria](/handleiding/werktrajecten/vsa/)).
HOW op deze pagina; de werktrajectpagina beschrijft waartoe, CI en commando’s.

Een basispartituur-`.mscz` in dezelfde map toont de PDF van dat spoor
op het scherm, niet de VSA-SVG. Een oud `.print.mscz` blokkeert de
VSA-SVG niet.

Het plaatje vernieuwen:

```cmd
scripts\products.cmd --kinds vsa content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>
```

Zolang `{stam}.vsa.svg` ontbreekt, zoekt de site nog een legacy-plaatje
onder `static\vsa\bladermap\`. Dat vult `python scripts\sync_oefenhoek_index.py --svg` (ook in
`check` / `build` / `serve`). Dat is de fallback, niet het product dat
je commit.

## Het bestand maken

{{< niveau stap >}}
1. Maak of kies de catalogus-map ([publiceren](../../publiceren/bladermap/)).
2. Open een **bestaand** `.vsa` dat op het nieuwe stuk lijkt. Verzin de
   tekens niet vanaf nul. Antifoon-voorbeeld:

`content-source\catalogus\eerste-antifoon\weekdagen\hemelum\eerste-antifoon-weekdagen.vsa`

3. Kopieer dat bestand naar jouw catalogus-map, hernoem naar de
   publicatiestam (geen spaties), plak jouw tekst in dezelfde notatie. Een
   `.vsa` is **geen** Markdown-pagina: zet geen `#`-koppen in de notatie
   zelf. Zet wél de {{< begrip "frontmatter" "YAML-kop" >}} bovenaan tussen `---` met minstens `do`, `mode` en
   `tempo` (zonder opgave neemt het programma **130** BPM; de opkuis zet er **131** van, of **181** bij tropaar en kondak, zie [Tempo](../naslag/#tempo)):

```yaml
---
do: F4
mode: major
tempo: 130
---
```

4. {{< begrip "valideren" "Laat het bestand controleren" >}} in het Windows-opdrachtvenster:

```cmd
vsa validate content-source\catalogus\eerste-antifoon\weekdagen\hemelum\eerste-antifoon-weekdagen.vsa
```

   Foutmelding: de markering zit in de **gezongen tekst**, niet in het
   programma. Verbeter de notatie. “Even stil krijgen” door tekens weg te
   halen is geen oplossing.

   Geen uitvoer en geen foutmelding betekent dat het bestand klopt.
{{< /niveau >}}

{{< niveau opties >}}
Wat je kunt gebruiken om een `.vsa` te maken, te wijzigen en op te schonen:

| Doel | Gereedschap | Opmerking |
| --- | --- | --- |
| Controleren | `vsa validate` | Syntaxis, semantiek (toonhoogtemarkeringen), lettergrepen tegen de woordenlijst |
| Lettergreepstreepjes zetten of weghalen | `vsa syllabify` | Soft `-`; alleen de zingtekst verandert |
| Strofen netjes zetten | `vsa format --boundary star\|slash\|newline --layout lines\|flow [--wrap N]` | Alleen layout van de body; geen frontmatter of noten |
| Alles in een keer opkuisen | `vsa kuiser` | V1-V8: frontmatter, zoektekst, syllabify, validate; zet tempo op 131 (181 bij tropaar, kondak, stichier) als het ontbrak of 130/180 was |
| Taal invullen of controleren | `vsa taal`, `scripts\taal.cmd` | YAML-veld `taal` (`nl`, `ksl`) |
| Zoektekst vullen | `vsa zoektekst` | Platte gezongen tekst voor zoeken in de editor |
| Frontmatter naar de canonieke vorm | `scripts\frontmatter-canoniek.cmd --check` | Meldt o.a. ontbrekende `soort` of `toon` |

Een eigen tempo kies je zo dat het niet 130 of 180 is (die vervangt de opkuis door 131 of 181); zie [Tempo](../naslag/#tempo).

Verplicht in de frontmatter van elke `.vsa`: `soort`, en `toon` als het stuk een
Oktoechos-toon heeft (1 t/m 8) of `toon-N` in de naam staat. Alle sleutels,
alle notatietekens en alle commando's: [Naslag](../naslag/). De wijzigingen
van een bestaand stuk (andere toon, andere tekst) volg je door het bestand te
wijzigen en daarna de afgeleiden opnieuw te maken; zie
[Omzetten](../omzetten/).
{{< /niveau >}}

## Op de pagina zetten

5. In catalogus-`index.md` (kopieer een bestaand voorbeeld):

```markdown
---
title: "…"
publicatiestatus: reviewable
automatische_inhoud: false
---

# …

{{</* bieb id="eerste-antifoon/weekdagen/hemelum" */>}}
```

6. Hetzelfde id in de **slot-pagina** van de koormap (bijv.
   `koormappen/hemelum/liturgie-weekdagen\eerste-antifoon\weekdagen\index.md`). Meerdere
   VSA’s op één liturgische plek? Sectie met kindpagina’s, of één
   compositieblad — zie
   [Catalogus en koormappen](../../start/catalogus-en-koormappen/).

7. Draai `scripts\products.cmd --kinds vsa` op de catalogusmap, daarna
   `scripts\check.cmd --strict`. `products --kinds vsa` schrijft
   `{stam}.vsa.svg` en, als er een zetting voor het stuk is,
   `{stam}.vsa.mvsa` met afgeleiden. `check`
   controleert die bestanden en bouwt de site; `check` maakt ze niet.

   Commit **de `.vsa` en de geschreven afgeleiden samen**. Op de
   preview verschijnt het plaatje én tip-icoon **♪** met **Oefenen**.

Catalogus-includes horen **niet** in de oefenhoek (geen verwijzing naar
`content-source/lokaal/`). Kondaken en troparen: catalogus-leaf + `bieb`.
Zie [Catalogus en koormap](../../publiceren/bladermap/).

Alle VSA-tekens (`{/`, `{_`, `*`, …) staan in tabellen in de
[Naslag](../naslag/#notatie); voorbeelden om mee te spelen vind je in de
[Tooling Demo](../../../demo/). Deze pagina gaat over waar het `.vsa`-bestand hoort
en hoe het op de catalogus-site komt.

### Handmatige artefacten

Zet je op de catalogus-`index.md` `manueel: true`, dan
slaat `products --kinds vsa` die map over: geen `.vsa.svg` en
geen `.vsa.mvsa`. Dat hoort bij een MuseScore-blad dat je zelf bijhoudt
— zie [Print-vel](../../werktrajecten/print-vel/) en de gele banner op
die cataloguspagina. Afspraak over namen en sporen:
[Publicatiecontrole](/handleiding/start/publicatiecontrole/).

Een basispartituur-`.mscz` in dezelfde map toont op het scherm de PDF
van dat spoor, niet de VSA-SVG.

### Banner of check over VSA-afgeleiden

Rode banner “VSA-afgeleiden niet in orde”, of `check` rood op `main`: de
`.vsa.svg` of `.vsa.mvsa` ontbreekt, is ouder dan de `.vsa`,
of mist de herkomststempel. Oplossing: `scripts\products.cmd --kinds vsa`,
daarna opnieuw `check`, en bron plus siblings committen. Zie ook
[Als het misgaat](../../publiceren/als-het-misgaat/).

### Hugo-waarschuwing “SVG ontbreekt”

Shortcode `bieb` verwacht `{stam}.vsa.svg` naast de `.vsa`. Ontbreekt
die sibling, dan meldt Hugo ook het legacy-pad
`static\vsa\bladermap\…`. Oplossing:

```cmd
scripts\products.cmd --kinds vsa content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>
```

Daarna opnieuw previewen. `check` alleen vult de sibling niet aan.

## Klaar als

`vsa validate` is stil, catalogus en koormap verwijzen met hetzelfde id,
na `products --kinds vsa` en `check` zie je het plaatje op de lokale preview,
en er ligt een verse `{stam}.vsa.svg` (en met zetting `{stam}.vsa.mvsa`)
naast de `.vsa`, tenzij
`manueel: true` op die cataloguspagina staat (dan houd jij
de afgeleiden zelf bij).

{{< navbuttons "Volgende: template SATB|/handleiding/vsa/template-satb/" >}}
