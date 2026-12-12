---
title: "VSA naslag"
linkTitle: "Naslag"
weight: 50
---

# VSA naslag

Referentie voor `.vsa`: alle sleutels, tekens en commando's in tabellen. Deze pagina is voor
iedereen hetzelfde. De normatieve bronnen staan onder elke tabel; bij verschil wint de bron.

Op deze pagina: [Bestand](#bestand) - [Frontmatter](#frontmatter) -
[Notatie](#notatie) - [Frasegrenzen en lettergrepen](#frasegrenzen-en-lettergrepen) -
[Tempo](#tempo) - [Commandos](#commandos) - [Omzettingen](#omzettingen) - [Waardenlijsten](#waardenlijsten) -
[Meldingen](#meldingen)

## Bestand

| Onderwerp | Regel |
| --- | --- |
| Extensie | `.vsa` |
| Rol | Canonieke notatiebron voor eenstemmig werk (geen afgeleide) |
| Naam | Publicatiestam zonder spaties, bijvoorbeeld `eerste-antifoon-weekdagen.vsa` |
| Plaats | `content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>\` |
| Codering | UTF-8 |
| Geen markdown | Een `.vsa` is geen Markdown-pagina: geen `#`-koppen in de notatie |
| Meerstemmig | Niet in `.vsa`; zie [mvsa](../../mvsa/) |

Afgeleiden naast de bron (`{stam}` is de bestandsnaam zonder `.vsa`):

| Bestand | Rol | Gemaakt door |
| --- | --- | --- |
| `{stam}.vsa.svg` | Plaatje op de pagina; bevat de stempel `vsa-source-sha256` | `products --kinds vsa` |
| `{stam}.vsa.translit-latn.svg`, `{stam}.vsa.translit-cyrl.svg` | Transliteratie-plaatje | `vsa svg --translit-modus` |
| `{stam}.vsa.mvsa` | Meerstemmige schets (met zetting) | `products --kinds vsa` |
| `{stam}.vsa.mp3` | Preview-audio | `products --kinds audio` |
| `{stam}.vsa.lyrics.txt` | Zoektekst voor de site | `products --kinds lyrics` |
| `{stam}.vsa.products-meta.json` | Herkomst en versheid | `vsa products` |

Bron: {{< vsadoc "formats/vsa" "VSA-tooling: formaat .vsa" >}}, handleiding [Publicatiecontrole](../../start/publicatiecontrole/).

## Frontmatter

Een `.vsa` mag beginnen met YAML tussen `---`. Alleen gedocumenteerde sleutels zijn toegestaan;
ongedocumenteerde of lege sleutels worden in de catalogus weggehaald
(`scripts\frontmatter-canoniek.cmd`). In de werkbank staat het volledige skelet met `null`.

### Sleutels (bibliotheek-schema)

| Sleutel | Type | Verplicht | Betekenis | Voorbeeld |
| --- | --- | --- | --- | --- |
| `titel` | tekst | nee | Korte naam van het bronbestand | `"Nikolaas van Myra - tropaar toon 4"` |
| `taal` | tekst of lijst | aanbevolen | Taal van de gezongen tekst | `nl`, `ksl`, `[nl, ksl]` |
| `soort` | tekst | **ja** | Liturgische soort uit de catalogus (geen synoniemen) | `tropaar`, `derde-antifoon` |
| `toon` | geheel 1-8 | **ja** bij een Oktoechos-toon of `toon-N` in de naam | Toon van het stuk; direct onder `soort` | `4` |
| `formule` | tekst | nee | Melodieformule als die afwijkt van `soort` | `stichier` |
| `template` | tekst | alleen op afgeleide `.mvsa` | Gebruikte formule-id (na alias-oplossing) | `tropaar-toon-4-hemelum` |
| `template_opgegeven` | tekst | nee | Gevraagde template-id als die afwijkt van `template` | `kondak-toon-8` |
| `soorten` | lijst | nee | Meer dan een hoofdsoort; `soort` blijft de primaire | `[ tropaar, kleine-intocht ]` |
| `gelegenheid` | mapping of lijst | nee | Feest of gebeurtenis; `naam` verplicht per entry | zie hieronder |
| `gelegenheden` | lijst van tekst | nee | Oude, platte vorm | `[ "6 aug - Verheerlijking" ]` |
| `partituur.title` | tekst | nee | Titel op een los blad | `"Tropaar - H. Nikolaas (toon 4)"` |
| `partituur.subtitle` | tekst | nee | Ondertitel | `"Hemelum"` |
| `partituur.composer` | tekst | nee | Toeschrijving of `Traditioneel` | `"Traditioneel"` |
| `partituur.arranger` | tekst | nee | Wie de lokale zetting maakte | `"Groningen"` |
| `bron.uitgangspunt` | tekst | aanbevolen | Bronvermelding; gaat naar MusicXML `source` en MuseScore-meta | `"Liturgikon, p.58"` |
| `bron.tekst` | tekst | nee | Bron van de woorden, als die afwijkt | `"Liturgikon, p.271"` |
| `bron.melodie` | tekst | nee | Bron van de melodie, als die afwijkt | `"VOKN-25"` |
| `bron.bewerking` | tekst | nee | Wat er is aangepast | `"melodie: streepjes anders geplaatst"` |
| `bron.korte_vermelding` | tekst | nee | Een regel voor het colofon | `"Liturgikon / praktijk Hemelum"` |
| `corpus_id` | tekst | nee | Vaste id in een reeks; wordt gecontroleerd | `"T4-11"` |
| `gebruikt-in` | lijst van catalogus-id's | nee | Samengestelde leaves waar dit stuk in voorkomt | `[ "derde-antifoon/geboorte-moeder-gods/liturgikon" ]` |
| `zoek.aliases` | lijst | nee | Alternatieve zoeknamen | `[ "Nicolaas" ]` |
| `zoek.tags` | lijst | nee | Korte facetlabels | `[ "6-dec" ]` |
| `zoektekst` | tekst | catalogus | Platte gezongen tekst voor zoeken in de editor (de site gebruikt `*.lyrics.txt`) | |
| `do` | toonhoogte | nee | Grondtoon, naam plus octaaf | `F4` |
| `mode` | tekst | nee | Modus | `major`, `minor` |
| `tempo` | geheel | nee | Metronoomgetal; zie [Tempo](#tempo) voor de standaardwaarden 130/180 en 131/181 | `131` |

Voorkeursvolgorde: `titel`, `taal`, `soort`, `toon`, `formule`, `template`/`template_opgegeven`,
`partituur`, `bron`, `gelegenheid`, `zoektekst`, `do`/`mode`/`tempo`.

Deelvelden van `gelegenheid`:

| Deelveld | Verplicht | Betekenis | Voorbeeld |
| --- | --- | --- | --- |
| `naam` | **ja** | Herkenbare aanduiding, bruikbaar in titel of id | `Kruisverheffing` |
| `type` | nee | Soort dag of viering | `feest`, `heiligendag`, `zondag` |
| `datum` | nee | Kalenderdatum zonder jaartal | `14 sept` |
| `periode` | nee | Liturgische periode | `Grote Vasten` |
| `bron` | nee | Bron van de gegevens over deze gelegenheid | `Liturgikon` |

### Oudere vorm (muziek, identificatie, typografie)

Zelfstandige `.vsa`-bestanden mogen ook de geneste vorm van de VSA-specificatie gebruiken. In de
catalogus gaan deze sleutels naar de platte sleutels hierboven (migratiekaart).

| Sectie en sleutel | Betekenis | Standaard | Wordt in de catalogus |
| --- | --- | --- | --- |
| `muziek.do` | Grondtoon | `F4` | `do` |
| `muziek.mode` | Modus | `major` | `mode` |
| `muziek.tempo` | Tempo in BPM (zie [Tempo](#tempo)) | `130` | `tempo` |
| `muziek.meter` | Maatsoort, bijvoorbeeld `4/4` | geen | - |
| `muziek.reciting-mode` | Ongescopte tekst in MusicXML | `quarters` (of `whole`) | - |
| `muziek.musicxml-profile` | Exportprofiel | `playback` (of `engraving`) | - |
| `muziek.part-name` | Partijnaam in MusicXML | `Vocal` | - |
| `muziek.midi-sound`, `midi-channel`, `midi-program`, `midi-volume`, `midi-pan` | Afspeelinstellingen | piano, 1, 1, 78.7402, 0 | - |
| `identificatie.title` | Titel | | `titel` en `partituur.title` |
| `identificatie.composer` | Componist | | `partituur.composer` |
| `identificatie.language` | Taalcode | | `taal` |
| `identificatie.tone` of `tone` | Toon | | `toon` |
| `genre` | Soort | | `soort` |
| `typografie.lyric-font`, `lyric-size` | Lettertype en -grootte van de tekst | Source Sans 3, 13 | - |
| `typografie.word-font`, `word-size` | Tempo- en titeltekst | Source Sans 3, 12 | - |
| `typografie.music-font`, `music-size` | Notenkoppen | geen | - |

Bron: bibliotheek `docs/specs/vsa-frontmatter.md`; VSA-tooling `docs/specification/syntax.md`
(YAML frontmatter). De overige blokparameters van een `::: vsa-notatie`-blok zijn `validate-ending`
(`true`) en `duration-model` (`default`).

## Notatie

Een `.vsa` is gewone tekst waarin stukjes tekst voorzien zijn van markering. De gezongen tekst
staat in een **scope** `{...}`; tekst buiten scopes blijft gewone tekst.

| Element | Schrijfwijze | Betekenis | Let op |
| --- | --- | --- | --- |
| Scope | `{<hoogte><tekst><lengte>}` | Een zangpositie | Geen spatie binnen de scope; hoogte en lengte zijn optioneel; leestekens buiten de scope |
| Toonhoogte-markering | `[<EHM>:]` | Hier moet de zang op deze hoogte zitten, t.o.v. `do` | `[:]` is de neutrale hoogte |
| Toonhoogte-overgang | `[<oud>:<nieuw>]` | Bewuste sprong tussen stukken; alleen voor controle en export | Rechterkant niet leeg; `[//:]` blijft een gewone markering |
| Samengesteld | `{/&\tekst}`, `{tekst_&_}` | Meerdere noten op een lettergreep | Elke deel is een muzikale positie |
| Commentaar | `# ...` (hele regel) of `<!-- ... -->` | Genegeerd | Geldt ook in `.mvsa` |
| Insluiten | `refrein: @include-vsa id=...` of `lokaal=...` | Plakt een ander `.vsa` in | `zoek=` bestaat niet meer |

### Hoogte-modifiers (EHM)

| Teken | Voorbeeld | Betekenis |
| --- | --- | --- |
| `/` t/m `/////` | `{/tekst}` | 1 t/m 5 ladderstappen omhoog |
| `\` t/m `\\\\\` | `{\tekst}` | 1 t/m 5 ladderstappen omlaag |
| `-` | `{-tekst}` | Zelfde toonhoogte (streepje zichtbaar) |
| `~` | `{~tekst}` | Zelfde toonhoogte (niets zichtbaar) |
| `/n`, `\n` | `{/7tekst}` | n stappen omhoog of omlaag; n is 1 of hoger, zonder voorloopnul; niet combineren met gestapelde tekens (`//3` is ongeldig); groter dan 5 alleen als cijfer |
| `#` (ook `+`, `♯`) | `{#/tekst}` | Kruis op de aankomsttoon; staat direct voor een basisbeweging |
| `b` (ook `♭`) | `{b\tekst}` | Mol op de aankomsttoon; staat direct voor een basisbeweging |

`vsa format` schrijft `/1` t/m `/5` en `\1` t/m `\5` om naar gestapelde tekens.

### Lengte-modifiers (ELM)

| Teken | Voorbeeld | Duur | Zichtbaar |
| --- | --- | --- | --- |
| `_` | `{tekst_}` | 2 x standaard | een lijn onder de tekst |
| `_.` | `{tekst_.}` | 3 x standaard | lijn met halve lijn |
| `__` | `{tekst__}` | 4 x standaard | twee lijnen |
| `.` | `{tekst.}` | 1/2 x standaard | een punt |
| `..` | `{tekst..}` | 1/4 x standaard | twee punten |
| `-` | `{tekst-}` | standaard | standaardteken |
| `~` | `{tekst~}` | standaard | niets |
| `-.`, `~.` | `{tekst-.}` | 1,5 x standaard | halve lijn |

Tekens die als modifier dienen (`&`, `~`, `+`, `-`, `\`, `/`, `_`, `.`) mogen niet in de tekst
van een scope staan.

### Absolute toonhoogte (in `do`)

| Onderdeel | Toegestaan |
| --- | --- |
| Toonnaam | `A B C D E F G` |
| Alteratie | `#`, `♯`, `b`, `♭` (optioneel) |
| Octaaf | `0` t/m `8` |
| Voorbeelden | `C4`, `F#3`, `Bb2` |

Bron: {{< vsadoc "specification/syntax" "VSA-tooling: syntax" >}} en {{< vsadoc "specification/directives" "directives" >}} (commentaar, include).

## Frasegrenzen en lettergrepen

| Teken | Betekenis | Let op |
| --- | --- | --- |
| `*` | Gewone frasegrens | Standaardstijl van `vsa format` |
| `**` | Sterke frasegrens | Blijft behouden |
| `/` | Gewone frasegrens (slash-stijl) | Buiten een scope |
| `//` | Sterke frasegrens (slash-stijl) | Buiten een scope |
| `-` in gewone tekst | Zachte lettergreepscheiding (soft) | Verplicht in platte woorden met meer lettergrepen |
| `=` | Hard koppelteken in de spelling | Telt niet als lettergreepscheiding |
| Voortzettingsregel | Regel die met witruimte begint hoort bij de vorige frase | Bij `--wrap` precies 4 spaties |

Opties van `vsa format`:

| Optie | Waarden | Standaard | Betekenis |
| --- | --- | --- | --- |
| `--boundary` | `star`, `slash`, `newline` | `star` | Hoe een frase eindigt in de bron |
| `--layout` | `lines`, `flow` | `lines` | Een frase per regel, of doorlopend (`flow` niet met `newline`) |
| `--wrap N` | N van 4 of hoger | uit | Regels afbreken op zichtbare-tekstbudget |

Bron: {{< vsadoc "formats/vsa-format" "vsa-format" >}} en {{< vsadoc "formats/syllabificatie" "syllabificatie" >}}.

## Tempo

Het tempo is een getal (BPM) in de frontmatter (`tempo`) of, in `.mvsa`, op een `@tempo`-regel.
Er zijn twee soorten waarden: **standaardwaarden van het programma** (als je niets opgeeft) en
**standaardwaarden van de opkuis** (`kuiser`). De opkuiswaarden eindigen op een 1, zodat je aan
het getal ziet dat het de standaard is.

| Waarde | Wat het betekent | Waar het vandaan komt |
| --- | --- | --- |
| geen tempo opgegeven | Programma neemt 130 BPM | `.vsa` en `.mvsa` -> MusicXML en Score-IR (blokparameter `tempo`, standaard 130) |
| 130 | Standaard van het programma (voor eenstemmig en algemeen) | idem |
| 180 | Standaard van het programma voor de schets `vsa mvsa` van tropaar en kondak (ook met `--tempo` te wijzigen) | `vsa mvsa` |
| **131** | Opkuis-standaard voor de meeste soorten | `vsa kuiser`, `mvsa kuiser` |
| **181** | Opkuis-standaard voor de soorten `tropaar`, `kondak` en `stichier` | `vsa kuiser`, `mvsa kuiser` |
| ander getal (bijv. 120, 135, 190) | Door jou gekozen; wordt nooit overschreven | handmatig |

Wat `kuiser` doet: ontbreekt het tempo, of staat er 130 of 180 (de programma-standaarden), dan
zet het 131, of 181 bij tropaar, kondak en stichier. Elk ander getal blijft staan. Het
resultaat wordt ook in `@tempo` en de frontmatter gelijkgetrokken.

Let op bij een eigen tempo:

- Kies een getal dat **niet** 130 of 180 is. Staat er 130 of 180, dan ziet `kuiser` dat als "niet
  gekozen" en maakt er 131 of 181 van. Wil je dus bijna 130, kies dan bijvoorbeeld 129 of 132.
- Een tempo van 131 of 181 is dus meestal een teken dat niemand het getal bewust heeft gekozen.
- De schets die `vsa mvsa` maakt gebruikt altijd 180 (of de waarde van `--tempo`); het tempo uit
  de `.vsa` wordt daarbij genegeerd. Daarna kan `mvsa kuiser` er 181 van maken.

Bron: VSA-tooling `src/vsa/mvsa_kuiser_q23.py` (`kuiser_tempo_for_soort`, `should_replace_tempo`),
{{< vsadoc "reference/cli/kuiser" "CLI kuiser" >}}, {{< vsadoc "formats/kuiser" "kuiser" >}} en {{< vsadoc "reference/cli/vsa-mvsa" "CLI vsa-mvsa" >}}.

## Commandos

Klik op een commando voor uitleg en voorbeelden. `PAD` is een bestand of een map. Volledige referentie per commando:
{{< vsadoc "reference/cli/index" "VSA-tooling: commando-overzicht" >}}.

{{< commandos >}}
{{< commando "vsa validate PAD" "controleert syntaxis, semantiek en lettergrepen" >}}
Leest het bestand zonder iets te wijzigen en meldt fouten met plaats en oplossing.

```cmd
vsa validate content-source\catalogus\<zangstuk>\<variant>\<uitvoeringsvorm>
```

Opties: bestand of map, `--lyrics-lang {auto,nl,ksl}`. Waarschuwingen geven geen foutcode.
{{< /commando >}}
{{< commando "vsa parse" "toont de interne structuur" >}}
Handig als je wilt zien hoe de tool je bestand leest (frasen, lettergrepen, hoogtes). Schrijft niets.
{{< /commando >}}
{{< commando "vsa svg" "maakt het plaatje" >}}
Zet een `.vsa` om naar {{< formaat "vsa-svg" >}}, het plaatje op de pagina. Standaard via `scripts\products.cmd --kinds vsa`.

```cmd
vsa svg lied.vsa --translit --translit-modus latn
```

Opties: `-o`, `--max-line-width`, `--translit`, `--translit-modus latn|cyrl`, `--translit-alleen`. Op het plaatje staan geen
lettergreepstreepjes.
{{< /commando >}}
{{< commando "vsa mxl" "maakt MusicXML" >}}
Zet de `.vsa` om naar {{< formaat "mxl" "MusicXML" >}}, bijvoorbeeld voor Coria.

```cmd
vsa mxl lied.vsa -o generated\lied.mxl
```

Opties: `-o`, `--syllabify`. De zingdeling hoort in de bron; `--syllabify` is de uitzondering.
{{< /commando >}}
{{< commando "vsa mvsa" "maakt een meerstemmige schets met een formule" >}}
Maakt uit een `.vsa` met een formule ({{< begrip "zetting" >}}) de schets {{< formaat "vsa-mvsa" >}}: een startpunt voor Oefenen en Beluisteren.

```cmd
vsa mvsa --list-templates
vsa mvsa lied.vsa --template tropaar-toon-4 --melody S
```

Opties: `--template`, `--melody {S,A,T,B}`, `--tempo`, `--list-templates`. Controleer de schets altijd na.
{{< /commando >}}
{{< commando "vsa pdf" "maakt een los PDF-blad" >}}
Een {{< formaat "pdf" "partituur-PDF" >}} voor jezelf. Geen onderdeel van de site; `vsa products` schrijft geen `.vsa.pdf`.

Opties: `-o`, `--musescore`.
{{< /commando >}}
{{< commando "vsa audio" "maakt een beluisterbestand" >}}
Maakt {{< formaat "mp3" >}}, {{< formaat "ogg" >}} of {{< formaat "wav" >}} met de eigen audio-generator; MuseScore is niet nodig.

```cmd
vsa audio lied.vsa --format mp3
```

Opties: `--format`, `--section`. Standaard via `products --kinds audio`.
{{< /commando >}}
{{< commando "vsa syllabify" "zet of haalt lettergreepstreepjes weg" >}}
```cmd
vsa syllabify lied.vsa --dry-run
```

Opties: `--dry-run`, `--in-place`, `--unsyllabify`. Een woord dat je aan de lettergreeplijst toevoegt moet je eerst laten zien aan de beheerder.
{{< /commando >}}
{{< commando "vsa format" "regelt de layout van de frasen" >}}
Past de indeling van frasen in het bestand aan zonder de betekenis te wijzigen.

Opties: `--boundary`, `--layout`, `--wrap`.
{{< /commando >}}
{{< commando "vsa kuiser" "brengt het bestand in de vaste schrijfvorm" >}}
Opkuis volgens V1-V8; zet onder meer tempo 131 of 181 (zie [Tempo](#tempo)). Zie ook {{< vsadoc "formats/kuiser" "kuiser" >}}. In de bibliotheek gebruik je meestal `scripts\fix.cmd`.

```cmd
vsa kuiser lied.vsa --check
```

Opties: `--check` (alleen kijken), `--dry-run`, `--verbose`, `--werkbank`.
{{< /commando >}}
{{< commando "vsa taal | vsa zoektekst" "vult velden in de frontmatter in of controleert ze" >}}
`vsa taal` vult `taal` in (of controleert hem); `vsa zoektekst` doet hetzelfde voor `zoektekst`. Zie {{< vsadoc "formats/zoektekst" "zoektekst" >}}
en [Taal en schrift](../../mvsa/naslag/#taal-en-schrift).
{{< /commando >}}
{{< commando "vsa text" "haalt de gezongen tekst eruit" >}}
Schrijft {{< formaat "lyrics" "de platte gezongen tekst" >}} voor zoeken en controle.
{{< /commando >}}
{{< commando "vsa products" "maakt alle gewone producten met herkomst" >}}
Opties: `--force`, `--dry-run`. In de bibliotheek gebruik je `scripts\products.cmd --kinds vsa`: dat zet ook de stempels die `check` eist.

Opties van dat script: `--only-missing`, `--only-stale`, `--force`, `--dry-run`, `--verbose`.
{{< /commando >}}
{{< commando "scripts\check.cmd --strict" "controleert producten en bouwt de site" >}}
Schrijft zelf geen producten; meldt wat ontbreekt. Een blad-pdf die de Pages-bouw nog moet maken ("wacht op CI") is geen fout.
{{< /commando >}}
{{< commando "scripts\frontmatter-canoniek.cmd" "zet de frontmatter in de canonieke vorm" >}}
Opties: `--check` (alleen kijken), `--in-place` (bestand wijzigen).
{{< /commando >}}
{{< /commandos >}}

Bron: {{< vsadoc "reference/cli/index" "VSA-tooling: commando-overzicht" >}} en de pagina per commando;
bibliotheek [Scripts](../../scripts/).

## Omzettingen

| Naar | Commando | Verlies of let op |
| --- | --- | --- |
| {{< formaat "vsa-svg" >}} | `vsa svg` | Geen lettergreepstreepjes op het plaatje |
| {{< formaat "vsa-mvsa" >}} | `vsa mvsa` | Schets; formule bepaald door `template`, `formule` of `soort` + `toon` |
| {{< formaat "mxl" "MusicXML" >}} | `vsa mxl` | Zingdeling hoort in de bron |
| {{< formaat "mp3" "Audio" >}} | `vsa audio` | eigen generator |
| {{< formaat "pdf" "PDF" >}} | `vsa pdf` | Los gereedschap |
| {{< formaat "mvsa-vsa" "Terug uit .mvsa" >}} | `mvsa vsa --voice` | Een stem; regels E1-E6 |

Alle bestandsvormen: [Omzetten: van-naar](../../omzetten/#van-vsa).

## Waardenlijsten

| Veld | Waarden |
| --- | --- |
| `mode` | `major`, `minor` |
| `taal` | `nl`, `ksl` (Kerkslavisch, altijd in Cyrillisch); bij gemengd werk een lijst |
| `schrift` (transliteratie) | `latn`, `cyrl` |
| `toon` | 1 t/m 8 |
| `muziek.reciting-mode` | `quarters` (standaard), `whole` |
| `muziek.musicxml-profile` | `playback` (standaard), `engraving` |
| `vsa mvsa --melody` | `S`, `A`, `T`, `B` |
| `vsa audio --format` | `mp3`, `ogg`, `wav` |
| `vsa mvsa --list-templates` | Toont de beschikbare formule-id's |

Standaardwaarden zonder opgave: `do` `F4`, `mode` `major`, `tempo` `130` (zie [Tempo](#tempo) voor 131 en 181).

## Meldingen

De codes en oplossingen staan op [Als het misgaat](../als-het-misgaat/); algemene uitleg van de
opbouw van een melding: [Foutmeldingen](../../scripts/foutmeldingen/).

{{< navbuttons "Als het misgaat|/handleiding/vsa/als-het-misgaat/" "VSA|/handleiding/vsa/" >}}
