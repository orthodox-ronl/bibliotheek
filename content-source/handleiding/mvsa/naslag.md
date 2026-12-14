---
title: ".mvsa naslag"
linkTitle: "Naslag"
weight: 50
---

# .mvsa naslag

Referentie voor `.mvsa`. Bron: de mvsa-specificatie in VSA-tooling (*draft v0*): {{< vsadoc "specification-mvsa/syntax" "syntax" >}},
{{< vsadoc "specification-mvsa/keywords" "keywords" >}}, {{< vsadoc "specification-mvsa/speelplan" "speelplan" >}},
{{< vsadoc "specification-mvsa/uitvoeraanwijzingen" "uitvoeraanwijzingen" >}} en {{< vsadoc "specification-mvsa/semantics" "semantiek" >}},
plus de {{< vsadoc "reference/cli/mvsa" "CLI-referentie mvsa" >}} en de bibliotheek-scripts. Bij verschil wint de bron; de tooling is nog in
ontwikkeling. Woorden met een stippellijn hebben een uitleg: ga er met de muis op staan (of tik erop).

Op deze pagina: [Bestand](#bestand) - [Regels](#regels) - [Directives](#directives) - [Sectie](#sectie) - [Speelplan](#speelplan) -
[Metadata](#metadata) - [Maatstrepen en tekens](#maatstrepen-en-tekens) - [Uitvoeraanwijzingen](#uitvoeraanwijzingen) -
[Taal en schrift](#taal-en-schrift) - [Commando's](#commandos) - [Omzettingen](#omzettingen) - [Waardenlijsten](#waardenlijsten) -
[Meldingen](#meldingen)

## Bestand

| Onderwerp | Regel |
| --- | --- |
| Extensie, codering | `.mvsa`, UTF-8 |
| Rol | Canonieke bron voor meerstemmig tekstwerk (litanieen, antwoorden, koorzettingen) |
| Naam | Publicatiestam zonder spaties, bijvoorbeeld `vredeslitanie-hemelum.mvsa` |
| Plaats | `content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>\` |
| Soorten regel | Commentaar (`#` of `<!-- -->`), {{< begrip "directive" >}} (`@...`), sectiekop (`@sectie id`), LSATB-inhoud (begint met een regelnaam en `:`) |
| {{< begrip "systeem" >}} | Aaneengesloten regels van een blok; een lege regel sluit het systeem; `#`-commentaar ertussen mag |
| Defaults | `@do F4`, `@mode major`, `@oct 0` per stem, `@tempo 130` |
| Bewerkvorm | `.mscz.mvsa` en `.mxl.mvsa` zijn werkbank-bewerkvormen met een waarschuwing bovenaan, niet ongewijzigd in de catalogus |

Voorbeeld van een heel klein bestand (een sectie, een systeem):

```text
@do G4
@mode major

@sectie voorbeeld
L: O   Hei_.-li~&~  -ge  God_.&_. | hei-li-ge Ster~&~&~-ke_. ||
S: f#4 g4    f#4&g4  a4  g4&a4    | b4  b4 b4 a4&b4&c5  b4   ||
A: d#4 e4    d#4&d#4 f#4 e4&f#4   | g4  g4 g4 f#4&g4&a4 g4   ||
T: b3  b3    b3&-    b3  b3&d4    | d4  d4 d4 d4&-&-    d4   ||
B: b2  e3    b2&-    b2  e3&f#3   | g3  g3 g3 d3&-&-    g3   ||
```

De eerste letter van elke positie en alle maatstrepen staan op alle regels in dezelfde kolom (zie ook
{{< vsadoc "specification-mvsa/syntax" "syntax: kolomuitlijning" "canonieke-kolomuitlijning-lsatb" >}}). Meer voorbeeldbestanden:
{{< vsadoc "specification-mvsa/examples" "voorbeelden" >}}.

## Regels

| Regel | Voorbeeld | Betekenis |
| --- | --- | --- |
| Lyrics-regel | `L:`, `L1:`, `lyrics:` | Naam begint met `L` of `l`: tekst, duur ([ELM](../../vsa/naslag/#notatie)), {{< begrip "melisma" >}}, {{< begrip "recite" >}} |
| Stemregel, absoluut | `S:`, `cantus:` | Alleen toonhoogte, als do-re-mi of a-g, eventueel met octaafcijfer (`g4`) |
| Stemregel, relatief | `S-:`, `T\6:`, `S1/:` | {{< begrip "regelidentifier" "Regelnaam" >}} plus [EHM](../../vsa/naslag/#notatie): vsa-achtige relatieve hoogte, de EHM is het beginanker |
| Naamregel | `[A-Za-z0-9_-]+`, laatste teken niet `_` of `-` | Ongeldig: `S_:` |
| EHM op lyrics-regel | `L/:` | Fout |

Gangbare stemnamen voor export: `S`, `A`, `T`, `B` (eventueel `S1`, ...). Andere namen mogen, maar MusicXML- en MuseScore-export verwachten
voorlopig de SATB-letters; stemnamen die precies `S`/`A`/`T`/`B` zijn krijgen in Coria de namen Soprano, Alto, Tenor en Bass.
Zie {{< vsadoc "specification-mvsa/syntax" "syntax: regelidentifier" "regelidentifier" >}}.

## Directives

Een {{< begrip "directive" >}} is een regel die met `@` begint: `@keyword argumenten`. Ze staan bovenaan, bij het begin van een sectie
(voor of na `@sectie`) of **tussen** systemen; **niet** midden in een systeem (tussen `L:` en `S:`). Een onbekend keyword is een
waarschuwing (`MVSA-DIRECTIVE`), geen fout: de export gaat door. Een foutief argument bij een bekend keyword is wel een fout.
Alle keywords met "wel/niet gebruiken": {{< vsadoc "specification-mvsa/keywords" "keywords" >}}.

{{< tabs label="Directives per soort" >}}
{{< tab id="dir-toonhoogte" titel="Toonhoogte" >}}
| Directive | Vorm | Wat het doet | Op het blad (scherm, PDF) | Bij afspelen |
| --- | --- | --- | --- | --- |
| `@do` | `@do F4` | Zet de grondtoon ({{< begrip "do-context" >}}) vanaf het volgende systeem, tot je het opnieuw zet. Default `F4`. Niet om een enkele noot te corrigeren: gebruik daarvoor een laddergraad of toonnaam. Voor een heel stuk naar een andere toon: `mvsa transpose --to`, anders kloppen de absolute stemtonen niet meer | Bepaalt in welke toonsoort de partituur geschreven wordt | De klinkende hoogte van alle relatieve noten |
| `@mode` | `@mode major` of `@mode minor` | Majeur of mineur bij de do-context. Default `major`. Niet voor de kerktoon (toon 8): dat is `@toon` | Voortekens en toonsoort | Idem |
| `@oct` | `@oct S=0 A=0 T=-1 B=-1` | Schrijfoctaaf per stem: hoe hoog een laddergraad zonder octaafteken klinkt ten opzichte van `@do`. Typisch bas en tenor een octaaf lager schrijven, zodat je `re` typt en niet `re-`. Stemnamen zijn dezelfde als op de stemregels. Wetenschappelijke toonnamen (`g3`) negeren `@oct`. Default 0 | Tenor en bas staan in hun eigen octaaf | Tenor en bas klinken in hun eigen octaaf |
| `@start` | `@start S=- A=\3 T=\6 B=\8` | Beginanker (EHM) per stem voor relatieve hoogte, zonder dat je het in elke regelnaam herhaalt. Een anker in de regelnaam (`S-:`) wint van `@start`. Meestal is de regelnaam duidelijker | Bepaalt de eerste noot per stem | Idem |
{{< /tab >}}
{{< tab id="dir-indeling" titel="Indeling" >}}
| Directive | Vorm | Wat het doet | Op het blad (scherm, PDF) | Bij afspelen |
| --- | --- | --- | --- | --- |
| `@sectie` | `@sectie openingsfrase` | Opent een {{< begrip "sectie" >}}: een benoemd stuk dat je los kunt maken. Id: kleine letters, cijfers, `_` en `-`, beginnend met een letter. Zie [Sectie](#sectie) | Met `--section id` maak je alleen dat stuk als blad of plaatje | Idem voor het afspeelbestand |
| `@blok` | `@blok 1` | Opent een {{< begrip "speelblok" >}} voor een speelplan. Id: een getal of kleine letters. Geen export-id. Zie [Speelplan](#speelplan) | Elk blok staat een keer op het blad | Klinkt in de volgorde van het speelplan |
| `@speelplan` | `@speelplan 1, 2, 1, 2, 1, 3` | De volgorde waarin speelblokken klinken. Hoogstens een per bestand. Zie [Speelplan](#speelplan) | Compact blad met herhalingstekens of D.S.; geen uitgeschreven volgorde | Hele volgorde uitgeschreven |
| `@---` | `@--- tweede couplet` | Scheidt systemen, net als een lege regel, maar mag commentaar op dezelfde regel hebben. Geen nieuwe regel op het blad: daarvoor is `@nieuw-systeem` | Geen | Geen |
{{< /tab >}}
{{< tab id="dir-tekst" titel="Tekst en layout" >}}
| Directive | Vorm | Wat het doet | Op het blad (scherm, PDF) | Bij afspelen |
| --- | --- | --- | --- | --- |
| `@tekst` | `@tekst "P: Gezegend ... der eeuwen"` | Zet een {{< begrip "cue" >}} (zichtbare korte tekst) boven het eerstvolgende systeem. Tussen aanhalingstekens; `\"` en `\\` voor een aanhalingsteken en een backslash; spaties tellen mee. Geldt alleen voor dat systeem. Niet voor de gezongen tekst (die staat op `L:`) en niet voor de titel (`@title`). Staat er geen systeem achter: waarschuwing | Staat boven de eerste balk, links uitgelijnd met het begin van die maat. Als die maat niet bovenaan een regel staat, sluit de export de vorige maat af met een dubbele maatstreep. Lange cues met `...` krijgen twee regels | Midden in het stuk komt er voor de cue dezelfde pauzemaat (`[PAUZE]`) als na een dubbele maatstreep, tenzij daar al een dubbele maatstreep staat |
| `@nieuw-systeem` (of `@systeembreuk`) | `@nieuw-systeem` | Het eerstvolgende systeem begint op een nieuwe regel van het blad. Zonder argumenten; alleen layout. Vaak samen met `@tekst`. Oudere naam `@mscz-newline` werkt nog | Nieuwe regel in de partituur (bij MuseScore: nieuw systeem). Op de eerste regel van het stuk overbodig | Geen effect |
{{< /tab >}}
{{< tab id="dir-taal" titel="Taal" >}}
| Directive | Vorm | Wat het doet | Op het blad (scherm, PDF) | Bij afspelen |
| --- | --- | --- | --- | --- |
| `@taal` | `@taal nl`, `@taal ksl`, `@taal auto`, `@taal ro` | Zet de taal van de tekst vanaf het volgende systeem (sticky). Zie [Taal en schrift](#taal-en-schrift) | Bepaalt welke transliteratie je bij `--translit` krijgt; andere talen krijgen er geen | Bij Coria met `--translit-as-parts`: namen van de stemlagen |
| `@taal` per laag | `@taal Lap=aap Lus=noot` | Geeft elke lyrics-laag een eigen label voor Coria | Geen | Partnaam in Coria, zoals `Sop (aap)` |
{{< /tab >}}
{{< /tabs >}}

## Sectie

Een {{< begrip "sectie" >}} is een benoemd stuk van het bestand dat je los kunt gebruiken: een openingsfrase, een antwoord, een couplet.
Je opent het met `@sectie naam`; het loopt tot de volgende `@sectie` of het einde van het bestand. Een dubbele maatstreep (`||`) sluit een
sectie **niet**: die blijft een bladmarkering binnen de sectie, zodat meerdere antwoorden in een litanie-sectie kunnen staan.

| Onderwerp | Regel |
| --- | --- |
| Zonder `@sectie` | Het hele muzikale deel is een (naamloze) sectie; je maakt hem door het bestand zelf. Er is dan geen `--section` |
| Met `@sectie` | Alleen die ids zijn los te maken |
| Los maken | `mvsa mxl lied.mvsa --section openingsfrase`; ook bij `svg`, `mscz`, `pdf`, audio |
| Insluiten in een pagina | In de bibliotheek achter de verwijzing: `...@sectie-id`. Alleen `@sectie`-ids, geen `@blok`-ids |
| Gebruiken voor | Delen die je apart wilt tonen of afspelen; schetsen in een werkbestand uit elkaar houden |
| Niet gebruiken voor | Speelplan-materiaal (dat is `@blok`) en cues (dat is `@tekst`) |
| Nu | `@sectie` en `@speelplan` mogen niet in hetzelfde bestand. Later komt een speelplan binnen een sectie |

## Speelplan

Een {{< begrip "speelplan" >}} is voor vaste herhalingen, bijvoorbeeld een alleluia of een antwoord dat in een vaste volgorde terugkomt.
Je schrijft elk stukje muziek **een keer** als {{< begrip "speelblok" >}} (`@blok`) en zegt met `@speelplan` in welke volgorde het klinkt:

```text
@speelplan 1, 2, 1, 2, 1, 3

@blok 1
L: Al-le-lu-ia |
S: ...         |
@blok 2
L: ...         |
@blok 3
L: ...         ||
```

| Wat | Wat er gebeurt |
| --- | --- |
| Het blad (MuseScore, PDF, scherm) | Elk blok staat een keer, in bronvolgorde. De tool kiest zelf de gewone schrijfwijze: niets als het plan gelijk is aan de bronvolgorde; een volta `\|: a \|1. b :\| 2. c` bij `(a,b) x n + (a,c)`; herhalingstekens `\|: ... :\|` bij `prefix + X x n + suffix`; of Segno, Fine, To Coda en D.S./D.C. al Fine of Coda. Er staan geen blokcijfers boven de maten |
| Afspelen en Coria (MXL) | De hele volgorde is uitgeschreven: elke herhaling klinkt echt |
| Zonder `@speelplan` | Geen herordening: de volgorde in het bestand is de klinkende volgorde |
| Combineren | Niet met `\|:` en `:\|` in de blokken (fout), en niet met `@sectie` in hetzelfde bestand (tijdelijk). Tussen blokken hoeft geen `\|\|`; een dubbele streep geeft in Coria een pauze, dus liever niet |
| Controle | Fouten: leeg plan, twee plannen, onbekend blok-id, dubbel blok-id; waarschuwing: blok dat niet in het plan voorkomt |

Open herhalingen zonder vast aantal (litanie: `|:` ... `:|`) horen **buiten** een speelplan. Meer: {{< vsadoc "specification-mvsa/speelplan" "speelplan" >}}.

## Metadata

Metadata staat bovenaan als `@keyword "tekst"` (tekst tussen dubbele aanhalingstekens; de laatste waarde in het bestand wint). Wat je ermee
ziet hangt af van het uitvoerformaat: kies hieronder het tabblad.

{{< tabs label="Metadata per uitvoer" >}}
{{< tab id="meta-musicxml" titel="MusicXML en MuseScore" >}}
| Keyword | Voorbeeld | MusicXML | MuseScore |
| --- | --- | --- | --- |
| `@title` | `@title "(1a) Vredeslitanie"` | `work-title` | titel (en titeltekst in het kopkader) |
| `@ondertitel` | `@ondertitel "Litanie van de vrede"` | `movement-title` | `subtitle` |
| `@composer` | `@composer "Archimandriet Feofan"` | `creator` (composer) | `composer` |
| `@tekstdichter` | `@tekstdichter "..."` | `creator` (lyricist) | `lyricist` |
| `@arrangeur` | `@arrangeur "bew. Hemelum"` | `creator` (arranger) | `arranger` |
| `@vertaler` | `@vertaler "NL: ..."` | `creator` (translator) | `translator` |
| `@bron` | `@bron "Liturgikon, p.147-149"` | `source` | `source` (staat niet in de kop; zie PDF) |
| `@copyright` | `@copyright "CC BY-SA 4.0 ..."` | `rights` | `copyright` |
| `@tempo` | `@tempo 72` of `@tempo 72 "Andante"` | `sound tempo` en een onzichtbare metronoom; het woord als `words` | via MusicXML; metronoom onzichtbaar |
| `@toon` | `@toon "8"` | `miscellaneous-field` met naam `tone` | via MusicXML |
{{< /tab >}}
{{< tab id="meta-oefenen" titel="Oefenen (Coria)" >}}
| Keyword | Effect bij oefenen en afspelen |
| --- | --- |
| `@tempo` | Het getal (slagen per minuut, 1-999, default 130) bepaalt hoe snel het klinkt. Het eerste `@tempo` is het starttempo; een later `@tempo` geldt vanaf dat systeem. Het tempowoord is alleen zichtbaar |
| `@taal Lap=aap` | Elke stem krijgt per tekstlaag een eigen partnaam, zoals `Sop (aap)` (bij `--translit-as-parts`) |
| `@speelplan` | De hele volgorde klinkt, uitgeschreven |
| `@tekst` midden in het stuk | Voor de cue komt een pauzemaat |
| `\|\|` | Dubbele maatstreep is een pauze tussen beurten |
| `[//]` | Cesuur: alle stemmen rusten even (duur zie [Uitvoeraanwijzingen](#uitvoeraanwijzingen)) |
| `@title`, `@composer`, `@bron`, `@copyright` | Geen effect op de klank |
{{< /tab >}}
{{< tab id="meta-scherm" titel="Op het scherm" >}}
| Onderdeel | Wat je ziet |
| --- | --- |
| De partituur (plaatje) | Alleen de muziek: maten, stemmen, tekst en cues (`@tekst`). Geen titel, geen colofon, geen copyright |
| Titel en herkomst boven de partituur | Komen uit de frontmatter en het colofon van de pagina, niet uit `@title` |
| `@tempo` | Niet zichtbaar (de metronoom blijft verborgen); alleen het tempowoord, als je dat opgaf |
| `@toon` | Niet zichtbaar op het blad; gaat mee als gegeven bij het stuk |
| Transliteratie | Met `--translit` staat de tekst ook in het andere schrift onder de regel |
| Bij oefenen | De afspeelbalk gebruikt het MusicXML-bestand; zie het tabblad Oefenen |
{{< /tab >}}
{{< tab id="meta-pdf" titel="PDF en afdruk" >}}
| Keyword | Waar op het blad |
| --- | --- |
| `@title` | Titel boven de eerste regel |
| `@ondertitel` | Onder de titel |
| `@composer` | Rechtsboven |
| `@tekstdichter` | Linksboven (alleen voor een echte tekstdichter) |
| `@arrangeur`, `@vertaler` | In de kop, als MuseScore ze toont |
| `@bron` | Als regel `Bron: ...` in het colofon onderaan |
| `@copyright` | Korte vorm in de voettekst, volledig in het colofon. Zonder `@copyright` komt een standaardtekst (CC BY-SA 4.0 plus de eredienstzin) |
| Bibliotheek-id | Geen keyword: de tool leidt het af uit het pad en zet het in het colofon |
| `@tempo` | Niet zichtbaar; alleen het tempowoord |
| `@tekst` | Cue boven het systeem |
{{< /tab >}}
{{< /tabs >}}

`@genre` en `@opmerkingen` mogen al in het bestand staan (geen waarschuwing) maar doen nog niets in de uitvoer. Over 130 en 131 bij tempo: zie
[het tempo bij VSA](../../vsa/naslag/#tempo). Bibliotheek-id, titel en andere gegevens van de pagina horen in de frontmatter, niet in `@`-regels.

## Maatstrepen en tekens

| Teken | Betekenis | Voorbeeld |
| --- | --- | --- |
| `\|` | Maatstreep | `Heer ont-ferm_ \|` |
| `\|\|` | Dubbele maatstreep ({{< begrip "coria-pauze" >}}) | `A-men_ \|\|` |
| `\|:`, `:\|`, `:\|\|` | Herhalingsstrepen (niet in een speelplan) | `\|: Heer _ :\|` |
| `:\|3x`, `:\|4x` | Zo vaak zingen (in totaal); op alle regels van het systeem | `\|: Heer _ :\|3x` |
| `&` | {{< begrip "melisma" >}}: een lettergreep over meer noten; spaties rond `&` mogen voor de uitlijning | `God_.&_.` |
| `( ... )` | {{< begrip "recite" >}}: telt als een positie; `-` zijn lettergreepstreepjes, spaties zijn woorden | `(Eén is heilig)` |
| `[token]` | {{< begrip "uitvoeraanwijzing" >}} op de lyrics-regel; telt niet als positie | `hei[//]` |
| `#` | Commentaar | `# nog controleren` |

Vaker dan twee keer herhalen: zet direct achter `:|` (zonder spatie) het aantal keren met een `x`, op alle regels van het systeem, ook op `L:`. Op het blad staat dan groot `3×` boven de herhaalstreep, en de audio herhaalt het zo vaak. `:|` en `:|2x` zijn hetzelfde.

```text
L: |: Hei -li -ge  :|3x
S: |: do  re  mi   :|3x
A: |: do  re  mi   :|3x
T: |: do  re  mi   :|3x
B: |: do  re  mi   :|3x
```

Elke maat heeft op alle regels hetzelfde aantal posities; strepen staan in dezelfde kolom op alle regels. In het blad komt een melisma als
een lettergreep onder de eerste noot met een verlengstreep ernaast. Een reciteerpositie krijgt bij afspelen standaard een kwartnoot per
lettergreep (op het blad staan de middelste lettergrepen bij zes of meer lettergrepen als breve).

## Uitvoeraanwijzingen

Een {{< begrip "uitvoeraanwijzing" >}} is een teken tussen vierkante haken op de lyrics-regel, bijvoorbeeld `Heer[adem] ont-ferm_`. Ze komen
alleen op lyrics-regels, nooit op stemregels, nooit midden in een lettergreep en nooit binnen de recite-haakjes. Onbekende `[...]` is een fout
(vrije tekst is `@tekst`). Alles per formaat: {{< vsadoc "specification-mvsa/uitvoeraanwijzingen" "uitvoeraanwijzingen.md" >}}.

{{< tabs label="Uitvoeraanwijzingen per uitvoer" >}}
{{< tab id="uv-blad" titel="Op het blad" >}}
| Token | Plaats | Betekenis | Op het blad (MuseScore, PDF, scherm) |
| --- | --- | --- | --- |
| `[//]` | na | Cesuur (liturgische pauze); optioneel met duur, zie hieronder | Cesuurteken op de laatste noot |
| `[adem]` | na | Ademteken (korter dan een cesuur) | Komma boven de noot |
| `[ferm]` | na | Fermate | Fermate boven de noot |
| `[ppp]` `[pp]` `[p]` `[mp]` `[mf]` `[f]` `[ff]` `[fff]` | voor | Dynamiek | De dynamiekletters |
| `[cresc]` ... `[/cresc]` | voor, na | Crescendo; start en stop in dezelfde tekststroom, niet genest | Crescendo-haak |
| `[dim]` ... `[/dim]` | voor, na | Diminuendo (`[decresc]` is hetzelfde) | Diminuendo-haak |
| `[rit]`, `[atempo]` | voor | Langzamer, daarna weer in tempo | De woorden `rit.` en `a tempo` |
| `[segno]`, `[coda]` | voor | Teken in de maat waar je naartoe springt | Segno- of Coda-teken links |
| `[fine]`, `[tocoda]` | na | Einde, naar de coda | Woorden Fine of To Coda rechts |
| `[dsalfine]`, `[dcalfine]`, `[dsalcoda]`, `[dcalcoda]` | na | D.S. en D.C. | Sprongtekst op het blad |
{{< /tab >}}
{{< tab id="uv-afspelen" titel="Bij afspelen (Coria)" >}}
| Token | Effect bij afspelen en oefenen |
| --- | --- |
| `[//]` | Alle stemmen rusten; duur uit de ELM achter `//` (standaard een kwart). Geen tekst bij die rust |
| `[adem]`, `[ferm]` | Nu nog geen effect op de klank in Coria en in de mp3 |
| Dynamiek en haken | De aanduiding blijft staan; het volume wordt niet gegarandeerd aangepast |
| `[rit]`, `[atempo]` | Woorden blijven staan; geen geleidelijke vertraging |
| Sprongtekens | In versie 1 geen sprong: het stuk speelt door in bronvolgorde. Voor echte herhalingen gebruik je een speelplan |
{{< /tab >}}
{{< tab id="uv-cesuur" titel="Duur van de cesuur" >}}
Na `//` mag een gewone ELM staan; die bepaalt alleen de ingevoegde rust bij afspelen. Op het blad staat altijd een cesuurteken.

| Token | Rust bij afspelen |
| --- | --- |
| `[//]` | kwart |
| `[//.]` | achtste |
| `[//..]` | zestiende |
| `[//_]` | half |
| `[//_.]` | gepunteerde half |
| `[//__]` | heel |
| `[//-.]` of `[//~.]` | gepunteerde kwart |

`[//~]` en `[//-]` zijn ook geldig (kwart); `normalize` maakt er `[//]` van.
{{< /tab >}}
{{< /tabs >}}

Voorbeelden:

```text
L: Eén is hei_-lig[//] | Eén is Heer,_[//] | Je-zus Chris_-tus_&_&_,[//] |
L: Heer_ [mf] ont-ferm_ [cresc] U__ [/cresc] ||
```

Sprongtekens (`[segno]` enzovoort) mag je **niet** combineren met `@speelplan` in hetzelfde bestand: er is maar een bron voor de navigatie.

## Taal en schrift

**Taal** is wat er gezongen wordt; **schrift** zijn de letters. Zie ook {{< begrip "taal-schrift" >}} en {{< begrip "transliteratie" >}}.
Norm: {{< vsadoc "formats/taal-en-schrift" "taal en schrift" >}}.

| Taal | Code | Schrift in de bron | Transliteratie (`--translit`) |
| --- | --- | --- | --- |
| Nederlands | `nl` | Latijns | Cyrillisch (`Heer` wordt `Хиир`) |
| Kerkslavisch | `ksl` | Cyrillisch | Latijns (`Господи` wordt `Gospodi`) |
| Andere taal (bijvoorbeeld Roemeens `ro`, Grieks `el`) | de taalcode | zoals je het schrijft | Geen; ook geen woordenlijst-controle |

| Je schrijft | Betekenis |
| --- | --- |
| Zonder `@taal` | Latijns schrift geldt als Nederlands, Cyrillisch als Kerkslavisch (`auto`: per lettergreep herkend). `Kyrie eleison` geldt als Nederlands |
| `@taal nl`, `@taal ksl`, `@taal auto` | Taal van de hele passage, tot je `@taal` opnieuw zet |
| `@taal ro` | Een andere taal: geen transliteratie voor die passage |
| `@taal Lap=aap Lus=noot` | Een vrij label per lyrics-laag (Coria-partnamen) |
| Frontmatter `taal: nl`, `ksl` of `[nl, ksl]` | Taal van het stuk als geheel |

Transliteratie verandert de taal niet: `Хиир` is Nederlands in Cyrillisch schrift. De schrijfwijzen staan in
{{< vsadoc "plans/transliteraties-keuzes" "transliteraties-keuzes" >}}. De namen `latn` en `cyrl` zijn de enige geldige; `nls` en `ksl` als
schriftnaam zijn vervallen. Geen aparte uitvoeringsvormen nodig? Dan volstaat `@taal`; verschilt de melodie of de lettergreepdeling, maak dan
een eigen uitvoeringsvorm (`-nl`, `-ksl`).

## Commando's

Klik op een commando voor uitleg, voorbeelden en wat het wel en niet doet. `PAD` is een bestand of een map. De opties van de omzetters
verderop gelden voor allemaal: `-o` (uitvoerbestand), `--section id`, `--translit`, `--translit-modus latn|cyrl`, `--bibliotheek-id`. Volledige
referentie: {{< vsadoc "reference/cli/mvsa" "mvsa" >}}.

{{< commandos >}}
{{< commando "mvsa validate PAD" "controleert een bestand of map" >}}
Controleert de structuur, de maatstrepen en of elke regel in elke maat even veel posities heeft, en vergelijkt de lyrics met de lettergreeplijst.
Exitcode 0 betekent: geen fouten.

```cmd
mvsa validate content-source\catalogus\tropaar\8-nederlands\hemelum
```

Opties: `--lyrics-lang {auto,nl,ksl}`, `--syllable-dictionary PAD`, `--require-zoektekst`. Schrijft niets; wijzigt niets. Waarschuwingen
(zoals een onbekend keyword) geven geen foutcode.
{{< /commando >}}
{{< commando "mvsa kuiser PAD" "brengt het bestand in de vaste schrijfvorm" >}}
Strepen synchroniseren, woordstreepjes zetten, uitlijnen, banners en controle (contract Q1-Q9). De betekenis verandert niet.

```cmd
mvsa kuiser lied.mvsa --check
mvsa kuiser lied.mvsa
```

Opties: `--check` (alleen kijken), `--dry-run`, `--verbose`, `--pitch`, `--octave-style`, `--no-align`, `--werkbank`. Zie
{{< vsadoc "formats/kuiser" "kuiser" >}}. In de bibliotheek gebruik je meestal `scripts\fix.cmd`.
{{< /commando >}}
{{< commando "mvsa normalize PAD" "canonieke uitlijning en schrijfwijze van hoogtes" >}}
Zet een bestaand `.mvsa` in de canonieke vorm (uitlijning, optioneel een andere hoogte-spelling). De lyrics, ELM, recite en melisma blijven gelijk.

```cmd
mvsa normalize lied.mvsa --pitch doremi --dry-run
```

Opties: `-o`, `--pitch {preserve,doremi,a-g,vsa,ag-vsa}`, `--octave-style {@oct,none,marker}`, `--no-align`, `--dry-run`. Zonder `-o` wordt het
bestand zelf overschreven.
{{< /commando >}}
{{< commando "mvsa transpose --to TOON PAD" "verplaatst een heel stuk naar een andere toon" >}}
Verandert `@do` en past de absolute stemtonen mee aan; `@mode` blijft. Dat is iets anders dan alleen `@do` aanpassen.

```cmd
mvsa transpose lied.mvsa --to F4
```

Opties: `-o`, `--pitch`, `--octave-style`, `--no-align`, `--dry-run`.
{{< /commando >}}
{{< commando "mvsa syllabify PAD" "zet of haalt lettergreepstreepjes weg" >}}
Zet de zachte `-` in de recite en cadens van de lyrics (Pyphen plus de lettergreeplijst), zonder de uitlijning te breken.

```cmd
mvsa syllabify lied.mvsa --dry-run
```

Opties: `--dry-run`, `--in-place`, `--unsyllabify` (streepjes weghalen), `--lyrics-lang`, `--syllable-dictionary`. Een woord dat je aan de lijst
`data\syllable_dictionary.nl.txt` toevoegt moet je eerst aan de beheerder laten zien.
{{< /commando >}}
{{< commando "mvsa import PAD" "haalt een partituur binnen als .mvsa" >}}
Zet een `.mscz` of MusicXML om naar een werkbank-`.mvsa`. Plaatst niets in de catalogus: dat doe je daarna zelf.

```cmd
mvsa import lied.mscz
mvsa import lied.mxl -o generated\uit-mxl.mvsa
```

Dit is hetzelfde als `mscz mvsa` en `mxl mvsa`. Andere extensies geven een foutmelding. Opties: `-o`, `--pitch`, `--musescore PAD`. In de bibliotheek:
`scripts\import-mvsa.cmd`.
{{< /commando >}}
{{< commando "mvsa text PAD" "haalt de gezongen tekst eruit" >}}
Schrijft de doorlopende gezongen tekst naar `{stam}.mvsa.lyrics.txt`, voor zoeken en controle.

```cmd
mvsa text lied.mvsa
```

Werkt alleen voor `.mvsa` (voor `.vsa` en `.mscz` zijn er eigen commando's).
{{< /commando >}}
{{< commando "mvsa vsa PAD" "haalt een stem eruit als eenstemmige .vsa" >}}
Maakt `{bron}.vsa` uit een stem; standaard de sopraan. Een product, geen tweede bron.

```cmd
mvsa vsa lied.mvsa --voice A
mvsa vsa lied.mvsa --voice all
```

Opties: `--voice ID|all` (bij `all` een bestand per stem), `-o`, `--allow-noncanonical`. Invoer en uitvoer worden gecontroleerd. Elke maat wordt
een strofe.
{{< /commando >}}
{{< commando "mvsa mxl PAD" "maakt het MusicXML-bestand voor Coria" >}}
Schrijft de playback-`.mxl` uit een `.mvsa`: de klank voor Coria. Een speelplan wordt uitgeschreven.

```cmd
mvsa mxl lied.mvsa
mvsa mxl lied.mvsa --section openingsfrase --translit -o generated\opening.mxl
```

Opties: `-o`, `--section`, `--translit`, `--translit-modus`, `--translit-as-parts` (partnamen per stem en tekstlaag), `--bibliotheek-id`,
`--musescore`, `--allow-noncanonical`. Alleen de eerste lyrics-laag gaat mee naar MusicXML.
{{< /commando >}}
{{< commando "mvsa score-ir PAD" "maakt het tussenbestand voor de schermpartituur" >}}
Schrijft {{< formaat "score-ir" >}}: een tussenmodel waaruit de schermpartituur ({{< formaat "from-ir" >}}) wordt gemaakt. Het blijft een tussenstap: het
bestand staat niet in git en niemand leest de inhoud. Met `--musicxml` schrijft het commando meteen ook `{bron}.from-ir.musicxml`.

```cmd
mvsa score-ir lied.mvsa --musicxml
```
{{< /commando >}}
{{< commando "mvsa mscz PAD" "maakt een MuseScore-partituur" >}}
Zet de `.mvsa` om naar een `.mscz`; MuseScore 4 is nodig. Een afgeleide: de bron blijft de `.mvsa`.

```cmd
mvsa mscz lied.mvsa --layout partituur
```

Opties: `-o`, `--section`, `--layout PROFIEL`, `--compact`, afstanden (`--min-system-distance`, `--max-system-distance`, `--staff-distance`),
marges (`--page-margin-top`, `--page-margin-bottom`), lettertypen (`--lyrics-font`, `--lyrics-font-size`, `--cue-font`, `--cue-font-size`),
`--keep-mxl`, `--translit`.
{{< /commando >}}
{{< commando "mvsa pdf PAD" "maakt een los PDF-blad" >}}
Print-PDF via MuseScore. Een los gereedschap; de blad-PDF van de site komt van de Pages-bouw (`scripts\pdf.cmd`).

```cmd
mvsa pdf lied.mvsa -o generated\lied.pdf
```

Heeft dezelfde opmaakopties als `mvsa mscz`.
{{< /commando >}}
{{< commando "mvsa svg PAD" "maakt het plaatje van de partituur" >}}
Schrijft {{< formaat "svg" "{bron}.svg" >}}: alleen de muziek, voor de pagina. Voor de bibliotheek doet de {{< begrip "ci" >}} dit; lokaal alleen met
`--force-musescore` of `BIEB_MUSESCORE_LOKAAL=1`.

```cmd
mvsa svg lied.mvsa --translit --translit-modus latn
```

Opties: `--engine {musescore,eigen}`, `--no-trim`, `--transparent`, `--translit`, `--keep-mscz`, `--keep-mxl`.

Met `--engine eigen` tekent de eigen muziekrenderer het plaatje, zonder MuseScore. Dan horen daar ook `--view {notes,vsa-notes,vsa}` (partituur zonder streepjes, met streepjes, of alleen de kale VSA) en `--system-width` (regelbreedte; `none` breekt alleen op `@nieuw-systeem`) bij. `--no-trim`, `--keep-mscz` en `--keep-mxl` gelden alleen voor `--engine musescore`.
{{< /commando >}}
{{< commando "mvsa mp3 | ogg | wav PAD" "maakt een beluisterbestand" >}}
Een korte preview om de klank te horen; niet om per stem mee te oefenen (dat is Coria).

```cmd
mvsa mp3 lied.mvsa
```

Opties: `-o`, `--section`, `--musescore`, `--keep-mxl`.
{{< /commando >}}
{{< commando "mvsa products PAD" "maakt alle gewone producten van een bron" >}}
Schrijft de standaardproducten (Coria-`.mxl`, schermpartituur, SVG, tekst, audio) en de {{< formaat "products-meta" >}} met de herkomst. Geen PDF.

```cmd
mvsa products lied.mvsa --dry-run
```

Opties: `--force`, `--dry-run`, `--quiet`, `--skip-svg`, `--musescore`. In de bibliotheek gebruik je `scripts\products.cmd --kinds mvsa`: dat
zet ook de stempels die `check` eist.
{{< /commando >}}
{{< commando "scripts\import-mvsa.cmd" "bibliotheek: .mscz.mvsa naast een basispartituur" >}}
Maakt of vernieuwt `{stam}.mscz.mvsa`, de bewerkvorm van een basispartituur. Standaard alleen bestaande exemplaren die verouderd zijn;
`--create` maakt ontbrekende aan.

```cmd
scripts\import-mvsa.cmd content-source\catalogus\...\lied.mscz
```

Opties: `--force`, `--dry-run`, `--create`, `--pitch a-g|doremi|abc|vsa`. Slaat `input\`, `.print.mscz` en `manueel: true` over. MuseScore 4 is
nodig; de CI doet dit niet.
{{< /commando >}}
{{< /commandos >}}

## Omzettingen

Wat je uit een `.mvsa` kunt maken. Ga op een bestandsnaam staan voor een uitleg van het formaat; klik erop voor de formaatpagina in
VSA-tooling.

| Naar | Waarvoor | Door | Wie maakt het |
| --- | --- | --- | --- |
| {{< formaat "mxl" "{stam}.mvsa.mxl" >}} | Afspelen en oefenen in Coria | `mvsa mxl` | Lokaal |
| {{< formaat "from-ir" "{stam}.mvsa.from-ir.musicxml" >}} | Schermpartituur en de Inzet-knop | `mvsa score-ir --musicxml` | Lokaal |
| {{< formaat "score-ir" "{stam}.mvsa.score-ir.json" >}} | Tussenstap naar from-ir; staat niet in git | `mvsa score-ir` | Lokaal, tijdelijk |
| Plaatje van de partituur (ook met transliteratie) | Op de pagina en in de blad-pdf | `mvsa svg --engine eigen` | Eigen muziekrenderer bij het bouwen; geen bestand in git |
| {{< formaat "mscz" "{stam}.mvsa.mscz" >}} | MuseScore-partituur om na te kijken | `mvsa mscz` | Lokaal, op verzoek |
| {{< formaat "pdf" "{stam}.pdf" >}} | Blad om te printen | `mvsa pdf` of Pages-bouw | Pc of Pages-bouw |
| {{< formaat "mp3" "{stam}.mvsa.mp3" >}} | Beluisteren | `mvsa mp3` | Lokaal |
| {{< formaat "lyrics" "{stam}.mvsa.lyrics.txt" >}} | Zoeken en controle | `mvsa text` | Lokaal |
| {{< formaat "mvsa-vsa" "{stam}.mvsa.vsa" >}} | Een stem als eenstemmige tekst | `mvsa vsa` | Lokaal |
| {{< formaat "products-meta" "{stam}.mvsa.products-meta.json" >}} | Administratie van de producten | `mvsa products` | Lokaal |

## Waardenlijsten

| Lijst | Waarden |
| --- | --- |
| Pitch-stijl bij `mxl mvsa --pitch` | `doremi`, `a-g`, `vsa`, `ag-vsa` (default) |
| Octaafstijl `--octave-style` | `@oct` (default), `none`, `marker` |
| SVG-engine `--engine` | `musescore` (standaard), `eigen` (muziekrenderer) |
| SVG-weergave `--view` (alleen `--engine eigen`) | `notes` (standaard), `vsa-notes`, `vsa` |
| Transliteratiemodus | `latn` (Latijns schrift), `cyrl` (Cyrillisch schrift) |
| Taalcode bij `@taal` en `--lyrics-lang` | `nl`, `ksl`, `auto`; andere codes (`ro`, `el`) zonder transliteratie |
| Ernst bij validatie | error, warning, info |
| Modus `@mode` | `major`, `minor` |

## Meldingen

| Melding | Betekenis | Pagina |
| --- | --- | --- |
| error: aantal posities | Regels van een maat tellen niet gelijk | [Als het misgaat](../als-het-misgaat/) |
| warning: onbekend keyword (`MVSA-DIRECTIVE`) | Directive onbekend; export gaat door | [Als het misgaat](../als-het-misgaat/) |
| `MVSA-SPEELPLAN-...` | Fout in speelplan of blokken (zie [Speelplan](#speelplan)) | [Als het misgaat](../als-het-misgaat/) |
| `MVSA-MARK` | Fout bij een uitvoeraanwijzing | [Als het misgaat](../als-het-misgaat/) |
| "wacht op CI" | Alleen voor een blad-pdf: de Pages-bouw maakt die | [Als het misgaat](../als-het-misgaat/) |

Alle codes met uitleg: {{< vsadoc "specification-mvsa/validation" "validatie" >}}.

{{< navbuttons "Als het misgaat|/handleiding/mvsa/als-het-misgaat/" "mvsa|/handleiding/mvsa/" >}}
