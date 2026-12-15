---
title: "UI-tests: welke knoppen worden getest"
linkTitle: "UI-tests"
weight: 20
---

<!-- Deze pagina wordt gemaakt door scripts/ui_testoverzicht.py uit tests/ui/knoppen.py.
     Niet met de hand wijzigen: pas het register aan en draai het script opnieuw. -->

# UI-tests: welke knoppen worden getest

De UI-tests openen de gebouwde site in een echte browser (Chromium, zonder
beeldscherm) en bedienen de knoppen zoals een koorlid dat doet. Zo merkt de CI
op dat een wijziging in de site een knop heeft stukgemaakt, ook als de
bouw zelf slaagt. De tests staan in de map `tests\ui`.

Hieronder staat per knop, of per groep knoppen, wat er gecontroleerd wordt.
Staat er op de site een knop die niet in deze lijst voorkomt, dan faalt de test
`test_dekking.py`. Een nieuwe knop kan dus niet ongemerkt buiten de tests blijven.

Naast deze knoppen controleert een algemene test of elke pagina laadt zonder
foutmeldingen in de browser, zonder kapotte afbeeldingen en zonder dat de
pagina breder wordt dan het scherm. Die test draait op een laptopscherm en op
een telefoonscherm.

## Welke knoppen worden getest

| Knop | Waar op de site | Wat wordt gecontroleerd | Testbestand |
| --- | --- | --- | --- |
| Menu Catalogus / Koormappen / Handleiding | elke pagina | Opent en sluit (ook bij klik ernaast); menu blijft binnen het scherm op laptop en telefoon. | `test_navigatie.py` |
| Uitleg die verschijnt bij een knop (hover) | elke pagina | Uitleg verschijnt bij hover en is niet leeg. | `test_navigatie.py` |
| Zoeken (venster, kruisje, zoekveld, filters) | elke pagina; zoekpagina; handleiding | Openen/sluiten (knop, kruisje, achtergrond, Escape); zoeken op woord en op onzin; filters alle opties; handleiding-zoeken; telefoon. | `test_overzichten.py`, `test_zoeken.py` |
| ? in het zoekvenster | zoekvenster | Klapt open (aria-expanded) en sluit met Escape. | `test_navigatie.py` |
| Afspelen, snelheid en id in een zoekresultaat | zoekvenster en zoekpagina | Snelheidskeuze, afspeelknop, id-knop (alleen als de build audio bevat). | `test_audio.py` |
| Transliteratie (Ксл→Latn en Nls→Кирл) | catalogus en koormappen | Alle vier de standen (uit, Latijns, Cyrillisch, beide) en alle 12 overgangen; getoonde tekst; blijft na herladen en op andere pagina; samen met Noten, Weergave en Inzetregel. | `test_transliteratie.py` |
| Doorgekruiste transliteratieknop (niet beschikbaar) | catalogus en koormappen | Uitleg bij aanwijzen, klik en tik; de bewaarde keuze blijft behouden. | `test_transliteratie.py` |
| Pagina als PDF downloaden | catalogus en koormappen | Welke PDF bij welke transliteratiestand en weergave; echte klik levert een .pdf-bestand op (elke stand). | `test_schermstand_weergave.py`, `test_transliteratie.py` |
| Inzetregel (vinkje) | catalogus en koormappen met een inzet | Standaard uit; aan/uit, blijft na herladen, samen met elke transliteratiestand. | `test_inzet_en_menus.py` |
| Inzet (beginnoten laten horen) en ± instellingen | stukken met VSA | Speelt en stopt; paneel opent/sluit (knop, Escape, klik ernaast); elke knop in het paneel; wijziging blijft na herladen. | `test_inzet_en_menus.py` |
| ♪ Oefenen en beluisteren (Coria) | catalogus | Menu opent; Coria-link wijst naar een MusicXML-bestand dat echt in de site staat; link volgt de transliteratiestand. | `test_inzet_en_menus.py`, `test_transliteratie.py` |
| {} Bronnen en scherm | catalogus | Brontekst tonen en terug naar de partituur. | `test_inzet_en_menus.py` |
| VSA / Noten / Noten + VSA (menu {}) | catalogus en koormappen (de keuze geldt voor de hele pagina) | Elke stand: juiste blad zichtbaar, plaatjes geladen, menu sluit, niet onthouden na herladen; samen met elke transliteratiestand; de PDF-download volgt de stand. | `test_schermstand_weergave.py` |
| Kopieerknoppen (id, bieb, pad) | catalogus | De juiste tekst staat op het klembord en de melding 'Gekopieerd' verschijnt. | `test_inzet_en_menus.py` |
| ? bij de publicatiestatus | catalogus | Klapt open met tekst en sluit bij klik ernaast. | `test_inzet_en_menus.py` |
| Audiobalk (afspelen, ±10 s, snelheid, sluiten) | catalogus | Balk opent, alle knoppen, alle snelheden, sluit (alleen als de build audio bevat). | `test_audio.py` |
| Niveau: Stap voor stap / Alle opties | handleiding | Juiste blokken zichtbaar; keuze in het adres en onthouden; adres wint van onthouden keuze. | `test_handleiding_ui.py` |
| Tabbladen | handleiding | Klik, pijltjestoetsen, Home/End, adres met #tab. | `test_handleiding_ui.py` |
| Uitleg bij een woord of bestandsformaat | handleiding | Verschijnt bij muis en toetsenbord; sluit met Escape en klik ernaast. | `test_handleiding_ui.py` |
| Alles uitklappen (commandolijsten) | handleiding | Alles open en weer dicht. | `test_handleiding_ui.py` |
| Uitklapbare lijsten (catalogus per soort/herkomst/speciaal, werkvoorraad) | overzichten | Elke tak en elk blad opent met inhoud en sluit weer; geen fouten; knoppen in een blad zijn zichtbaar. | `test_overzichten.py` |
| Oefenspeler (kiezen, menu's, afspelen, markeren, instellen) | Catalogus > Speciaal > Oefenspeler; /oefenspeler/ (via ♪ Oefenen en het zoekvenster) | Lijst met zoeken; stuk openen; drie menu's open/dicht; weergave; start/stop; markeren; stapknoppen; herstellen; handleiding; eigen bestand. | `test_oefenspeler.py` |
| Knoppen die een bestand of pagina openen (links) | overal | Elke interne link, plaatje en script wijst naar iets dat bestaat. | `test_knoplinks.py` |

## Combinaties

De tests bedienen niet alleen elke knop los, maar ook combinaties. De
transliteratieknop kent vier standen; de tests gaan door alle vier de standen en
alle overgangen daartussen, controleren dat de gekozen stand blijft staan na
verversen en op een andere pagina, en dat de downloadknop en de Coria-link bij
de gekozen stand horen. De schermstand (Noten, Noten + VSA, MuseScore) en de
weergave (VSA of Partituur) worden gecombineerd met elke transliteratiestand.
De inzetregel wordt gecombineerd met de transliteratie. Bij de downloadknop
wordt echt een bestand binnengehaald en gecontroleerd dat het een PDF is.

## Zelf draaien

Hoe de CI deze tests in GitHub draait, staat op de pagina [Wat doet de CI](../). Lokaal draai je de tests
met de opdrachten die in `tests\ui\conftest.py` bovenaan staan.
