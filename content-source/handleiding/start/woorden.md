---
title: "Woorden en bestanden"
linkTitle: "Woorden"
weight: 30
---

# Woorden en bestanden

{{< cue >}}
- **basispartituur** / basispartituur-`.mscz` = canonieke MuseScore-partituur (hier bewerk je; daarna normaliseren). Bronextensie `.mscz`; afgeleiden `{stam}.mscz.mxl` / `{stam}.mscz.svg`
- **handmatig MuseScore-blad** = gewone `{stam}.mscz` in een map met `manueel: true` (vervangt het oude `.print.mscz`)
- **versheidscontrole** = sibling bestaat + herkomststempel past bij bron; meet/meldt alleen
- **publicatiecontrole** = versheidscontrole op site-producten; zie [Publicatiecontrole](../publicatiecontrole/)
- **importcontrole** = versheidscontrole op bewerk-/importvorm (bijv. `.mscz.mvsa`); zie [import-mvsa](/handleiding/scripts/import-mvsa/)
- **geldigheidscontrole** = `vsa validate` / `mvsa validate` / …
- **manueel** / **manual** = frontmatter op catalogus-`index.md` (`manueel: true` of `manual: true`): PDF/MXL niet auto-bijwerken
- **gebreken** = frontmatter op catalogus-leaf of variant-/zangstuk-`_index` (`gebreken: true` / `false`): ernstige inhoudsfouten met overerving naar leaves; vaste stempel op scherm, SVG en `index.md.pdf` — zie [Status en check](/handleiding/publiceren/status-en-check/)
- `.mxl` / `.mvsa.mxl` / `.mscz.mxl` = MusicXML voor Coria (**afgeleide**; niet terug importeren om te layouten)
- `index.md.pdf` = de blad-PDF achter het **download-icoon**; losse A4-PDF's per uitvoeringsvorm worden niet meer gemaakt
- `.mp3` / `.mvsa.mp3` / `.mscz.mp3` / `.vsa.mp3` = preview-audio voor **Beluisteren** (zelfde bronnen als Coria-`.mxl`; zie [audio](/handleiding/werktrajecten/audio/))
- **taal** = wat gezongen wordt: Nederlands (`nl`), Kerkslavisch (`ksl`), …
- **schrift** = de letters: Latijns schrift of Cyrillisch schrift. Nederlands staat in de bron in Latijns schrift, Kerkslavisch in Cyrillisch schrift
- **transliteratie** (translit) = dezelfde tekst in het andere schrift, om mee te lezen; de taal blijft gelijk. Zie [Taal en schrift](https://github.com/orthodox-ronl/VSA-tooling/blob/development/docs/formats/taal-en-schrift.md)
- `.vsa` / `.mvsa` = tekstbronnen (VSA / meerstemmig); overzicht: [Werktrajecten](/handleiding/werktrajecten/)
- **werktraject** = vaste pijplijn (waartoe, eindresultaat, CI, handmatige `.cmd`); catalogus: [Werktrajecten](/handleiding/werktrajecten/)
- **tekstblad** = bron `{stam}.tekstblad.md` → product `{stam}.tekstblad.scherm.html`; zie [Tekstblad](/handleiding/werktrajecten/tekstblad/)
- **audio** = preview-`.mp3` naast `.mvsa` / `.mscz` / `.vsa`; zie [audio](/handleiding/werktrajecten/audio/)
- **opkuisen** = inhoud opschonen (stemmen/balken, lettergreep↔noot); script of handmatig in MuseScore
- **normaliseren** / **layouten** = basispartituur-standaard met `scripts\layout.cmd` (zelfde scriptstap; “layouten” is de gewone naam)
- **catalogus-id** = `zangstuk/variant/uitvoeringsvorm` (drie lagen); zichtbaar op bibliotheek-leaves en in het colofon van basispartituur-`.mscz`/PDF
- **`bieb`** (shortcode) = tip-iconen (♪ / op catalogus ook {}) + partituur van een catalogus-id; **`bieb`** (CLI) = `accepteer`, `hernoem`, `verwijder`, `kopieer` (`bieb zoek` komt later)
- **`bieb accepteer`** = overgang Werkbank → Catalogus (bestand opnemen); zie [Opnemen](/handleiding/werktrajecten/opnemen-in-catalogus/)
- **Werkbank** = lifecycle pre-productie (`input\`, `_werk\`); zie [Werkbank](/handleiding/start/werkbank/)
- **Catalogus** (lifecycle) = canonieke bron in `catalogus\…`; zie [Catalogus](/handleiding/start/catalogus/)
- **publicatiestatus** = wat koorleden op een catalogus- of koormap-**leaf**
  mogen verwachten (`?` naast de titel); intern *Stap* in de werkvoorraad én
  lifecycle-fase zijn iets anders
{{< /cue >}}

**Wat je nu doet:** dezelfde namen gebruiken als de rest van de keten, zodat
commando’s en mappen kloppen.

## Bestanden

| Extensie | In het kort | Wat jij ermee doet |
| --- | --- | --- |
| basispartituur-`.mscz` | MuseScore 4-bestand; bron voor Coria | Openen, nakijken, opslaan; daarna `scripts\layout.cmd`; afgeleide `{stam}.mscz.mxl`. Voor het plaatje op de site zet je hem om naar `.mvsa` (`mscz mvsa`) |
| handmatig `.mscz` | Zelfde soort MuseScore-bestand, map met `manueel: true` | Alleen in MuseScore bewerken; PDF handmatig; geen automatische publicatiecontrole — zie [Publicatiecontrole](../publicatiecontrole/) |
| `.mxl` / `.mvsa.mxl` / `.mscz.mxl` | Samengeperste MusicXML (**afgeleide**) | Naar Coria; of (na opkuisen) als start voor een nieuwe basispartituur. Nooit roundtrip: `.mscz` → `.mxl` → weer `.mscz` gooit de layout weg. |
| `index.md.pdf` | Blad-PDF | **Download-icoon** in de nav; zie [pdf](/handleiding/scripts/pdf/) |
| `.mp3` / `.mvsa.mp3` e.d. | Preview-audio (afgeleide) | Beluisteren op de site; maken met `products --kinds audio` |
| `.vsa` | VSA-notatie | Schrijven in een editor; `products --kinds vsa` maakt `.vsa.svg` (scherm) en met zetting `.vsa.mvsa`; `check` controleert die — zie [.vsa schrijven](/handleiding/vsa/maken-en-wijzigen/) |
| `.mvsa` | Meerstemmige tekstbron | Schrijven/valideren met `mvsa`; producten via `products --kinds mvsa` (Coria-`.mxl`, koormap-SVG, MusicXML voor Inzet) — zie [mvsa](/handleiding/werktrajecten/mvsa/) |

**Namen en publicatiecontrole:** [Publicatiecontrole](../publicatiecontrole/) (bron vs afgeleide,
sha-stamps, wat CI controleert). Repo-kort: `docs/publicatiecontrole.md`.

**Opkuisen** = inhoudelijke opschoning: stemmen en notenbalken goed zetten,
lettergrepen synchroon met noten. MusicXML: `scripts\opkuisen.cmd`. Bij een
`.mscz`: vaak handmatig in MuseScore. Zie
[Opkuisen](/handleiding/mscz/opkuisen/).

**Normaliseren** (gangbaar: **layouten**) = de basispartituur-standaard toepassen met
`scripts\layout.cmd` (A4, fonts, reciteertoon). Zie
[Standaard-.mscz](/handleiding/mscz/standaard-mscz/) en
[Reviewen](/handleiding/mscz/reviewen/).

## Plaatsen en status

| Woord | Betekenis |
| --- | --- |
| **Bibliotheek** | Deze repository / de site als geheel (`github.com/orthodox-ronl/bibliotheek`) |
| **Catalogus** (sectie) | Hugo-sectie onder `catalogus\`: alle oefenbestanden per uitvoeringsvorm; mag stukken bevatten zonder koormap |
| **Catalogus-id** | Drie segmenten `[a-z0-9_-]+`, bijv. `trisagion/8a-nederlands/hemelum` (colofon in `.mscz`: regel `Bibliotheek-id:`) |
| **Variant-id `default`** | Middelste laag als er maar één variant is (bijv. `eniggeboren-zoon/default/hemelum`) |
| **Taal-suffix** | Op **uitvoeringsvorm-id** (leaf): geen suffix = Nederlands; andere talen als suffix (`-ksl`, later `-en`, …); `-nl-ksl` = mengvorm (zeldzaam). Geen losse `-nl`. Legacy: taal in variant (`8a-nederlands`). Zie [Catalogus en koormappen](../catalogus-en-koormappen/#taalvarianten-op-de-uitvoeringsvorm) |
| **Koormap** | Geordende view (navigatieboom) voor een gelegenheid; geen basispartituur-bestanden in de slotmappen |
| **Koormap-sectie** | Map met `_index.md` in de koormap: liturgische plek / hoofdstuk (kindlijst of eigen TOC) |
| **Slot-pagina** | Map met `index.md` in de koormap: markdown plus `bieb` (geen catalogus-include in de oefenhoek) |
| **Compositieblad** | Slot-pagina met proza en **meerdere** `bieb`-shortcodes (bijv. prokimens van de week) |
| **Alias-variant** | Variant zonder eigen uitvoeringsvorm-bestanden; op de variant-`_index.md` staat `alias_van: zangstuk/canonieke-variant` |
| **Diversen** | (verouderd als zangstuk-id) Losse gezangen hebben nu een eigen zangstuk-id, bv. `tropaar/nikolaas-van-myra-toon-4/hemelum` |
| **Tropaar** / **kondak** | Nederlandse termen voor die gezangen (niet “troparion” / “kondakion”) |
| **Special page** | Automatisch overzicht onder `catalogus\speciaal\` (werkbank, voorzien, ongerefereerd, oefenbaar, handmatig) |
| **Werkvoorraad** | Tabel in `input\werkvoorraad.md`: per *input* hoe ver de conversie is |
| **Stap** (werkvoorraad) | Intern: `ontvangen`, `opkuisen`, `layout`, `gepubliceerd`, … — niet zichtbaar voor koorleden |
| **Werkbank** | Lifecycle-fase pre-productie: reserveren, binnenhalen, opkuisen, proefdraaien — [Werkbank](/handleiding/start/werkbank/) |
| **Catalogus** (lifecycle) | Lifecycle-fase: canonieke bron + producten in `catalogus\…` — [Catalogus](/handleiding/start/catalogus/) |
| **Levenscyclus** | Case per uitvoeringsvorm door fases; los van `publicatiestatus` — [Levenscyclus](/handleiding/start/levenscyclus/) |
| **Publicatiestatus** | Op leaf-`index.md` in catalogus én koormap: `voorzien`, `reviewable`, `concept`, `productie` (`?` naast de titel; niet raden) |
| **manueel** / **manual** | Frontmatter (`manueel:` of `manual:`): afgeleiden in die catalogusmap niet auto; gele banner voor beheerders |
| **gebreken** | Frontmatter op leaf/variant/zangstuk (`gebreken: true`/`false`, optioneel toelichting): ernstige gebreken met overerving; rode stempel op scherm/SVG/PDF — niet hetzelfde als `publicatiestatus` |
| **SATB** | Sopraan, alt, tenor, bas — de vier stemmen op één partituur |
| **Coria** | Online oefenen; via tip-icoon **♪** → **Oefenen** bij shortcode `bieb`; heeft een schone `.mxl` nodig |
| **Uitvoeringsvorm** | Een concrete manier om een zangstuk uit te voeren (schrijf het woord uit; gebruik niet de afkorting “uv”) |
| **Werktraject** | Pijplijn van bron naar eindproduct (site of PDF); zie [Werktrajecten](/handleiding/werktrajecten/) |
| **Tekstblad** | Catalogus-spoor: `{stam}.tekstblad.md` → `{stam}.tekstblad.scherm.html` (geen Hugo-pagina); [Tekstblad](/handleiding/werktrajecten/tekstblad/) |

Org-brede termen: [glossary in bron](https://github.com/orthodox-ronl/bron/blob/main/docs/specs/terminologie.md).

Bestaand id: [Zoeken](/overzichten/zoeken/) of de catalogus.
Hemelum-naslag/reserveringen: [Id-register](/overzichten/id-register/).
Model: [Catalogus en koormappen](/handleiding/start/catalogus-en-koormappen/).
Pijplijnen: [Werktrajecten](/handleiding/werktrajecten/).

## Klaar als

Je kunt een mail “hier is de Capella” vertalen naar: input in
`input\capella\`, later een basispartituur-`.mscz` in de catalogus, plus
`{stam}.mscz.mxl` (of liever omgezet naar `.mvsa`) — slot-pagina met `bieb`. Voor een
handmatig MuseScore-blad: `{stam}.mscz` + handmatige PDF (+
`manueel: true`) in de catalogus, slot-pagina in de koormap.
Voor een eenstemmige VSA: `.vsa` plus `.vsa.svg` (en met zetting `.vsa.mvsa`) via `products --kinds vsa` (daarna `check`).
Namen en publicatiecontrole: [Publicatiecontrole](/handleiding/start/publicatiecontrole/). Model van
secties en compositiebladen:
[Catalogus en koormappen](/handleiding/start/catalogus-en-koormappen/).

{{< navbuttons "Publicatiecontrole|/handleiding/start/publicatiecontrole/" "Werktrajecten|/handleiding/werktrajecten/" >}}
