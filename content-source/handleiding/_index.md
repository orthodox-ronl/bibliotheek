---
title: "Handleiding voor beheerders"
linkTitle: "Handleiding"
weight: 90
hide_page_list: true
hide_section_list: true
---

Deze handleiding is bedoeld voor **beheerders**: mensen die zangmateriaal
klaarzetten in deze bibliotheek. Het einddoel is een pagina waarop koorleden
kunnen oefenen (of, bij een printvel, een PDF in de koormap).

Koorleden die alleen willen zingen, gebruiken de
[bibliotheek](/overzichten/) of een [koormap](/koormappen/), niet deze handleiding.

Je hoeft geen programmeur te zijn. Om het werk uit te voeren heb je drie
dingen nodig: het programma **MuseScore 4**; de repository-map
**`bibliotheek`** op je pc; en het **Windows-opdrachtvenster** (`cmd`).
Detail: [Wat heb je nodig](start/wat-heb-je-nodig/).

## Wat vind je waar

| Onderdeel | Voor wie / waartoe |
| --- | --- |
| [Start](start/) | Beginnende beheerder: programma’s, mappen, woorden, model bibliotheek/koormap |
| [Levenscyclus](start/levenscyclus/) | Werkbank vs catalogus: status per uitvoeringsvorm, overgang, scripts |
| [Werktrajecten](werktrajecten/) | Per productpijplijn: waartoe, eindresultaat, wanneer wel/niet |
| [Welk brontype?](welk-brontype/) | Keuzehulp: wat heb je, welke sectie hoort erbij |
| [Zoeken in de handleiding](start/zoeken-in-de-handleiding/) | Zoeken op woorden en op syntax zoals `@tekst` of `{{</* bieb */>}}`, met categorieen |
| [Overzichten](start/overzichten/) | De automatische lijsten voor beheerders: werkbank, voorzien, ongerefereerd, oefenbaar |
| [Frontmatter-sleutels](start/frontmatter-sleutels/) | Alle sleutels bovenin een bestand (`weergave:`, `soort:`, ...): wat ze doen en welke waarden mogen |
| [Begrippen](begrippen/) | Woorden uit de handleiding in gewone taal |
| [VSA](vsa/), [mvsa](mvsa/), [MuseScore](mscz/), [MusicXML](mxl/), [Handmatig](handmatig/), [Tekstblad](tekstblad/) | Per brontype: maken, binnenhalen, omzetten, publiceren, naslag |
| [Omzetten: van-naar](omzetten/) | Alle omzettingen tussen bestandsvormen |
| [Publiceren](publiceren/) | Opnemen met `bieb accepteer`, koormap-slot, publicatiestatus |
| [Scripts](scripts/) | Man-pages van `scripts\….cmd` |
| [Wat doet de CI](ci/) | Welke controles GitHub automatisch draait, en welke knoppen de UI-tests bedienen |

**Bibliotheek** = catalogus van oefenbestanden. **Koormap** = geordende
route (nu vooral de Hemelum-liturgiemap) met slots die via `bieb`
verwijzen. Model: [Catalogus en koormappen](start/catalogus-en-koormappen/).
Lifecycle: [Levenscyclus](start/levenscyclus/) (Werkbank → Catalogus).

Bestaand id: [Zoeken](/overzichten/zoeken/). Hemelum-naslag: [Id-register](/overzichten/id-register/).

{{< navbuttons "Start|/handleiding/start/" "Levenscyclus|/handleiding/start/levenscyclus/" >}}
