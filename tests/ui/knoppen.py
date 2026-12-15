"""Register van alle knoppen op de site en welke test ze dekt.

Dit is de enige plek waar staat welke knoppen er zijn. Drie dingen hangen eraan:
  * test_dekking.py faalt zodra er op de site een knop staat die hier niet in staat;
  * test_knoppensweep.py klikt elke knop uit dit register één keer aan op een steekproef van pagina's;
  * scripts/ui_testoverzicht.py maakt hiervan de tabel in de handleiding
    (Wat controleert de CI? > UI-tests).

Een knop toevoegen? Zet hem hier neer, schrijf (of breid uit) een test, en draai
`python scripts/ui_testoverzicht.py --schrijf` om de handleiding bij te werken.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Knop:
    id: str
    naam: str  # zoals een bezoeker het noemt
    waar: str  # op welke pagina's
    selector: str  # CSS-selector die alle exemplaren van deze knop vindt
    testen: tuple[str, ...]  # bestand::functie (alleen bestandsnaam bij meerdere)
    combinaties: str  # wat er precies gecontroleerd wordt


KNOPPEN: tuple[Knop, ...] = (
    Knop(
        "hoofdmenu",
        "Menu Catalogus / Koormappen / Handleiding",
        "elke pagina",
        "details.site-nav-group > summary",
        ("test_navigatie.py::test_hoofdmenu_klapt_open_en_dicht_en_alleen_een_tegelijk",
         "test_navigatie.py::test_hoofdmenu_op_telefoon_blijft_binnen_het_scherm"),
        "opent en sluit (ook bij klik ernaast); menu blijft binnen het scherm op laptop en telefoon",
    ),
    Knop(
        "uitlegbolletjes",
        "Uitleg die verschijnt bij een knop (hover)",
        "elke pagina",
        ".site-chrome-tip > a, .site-chrome-tip > button, .site-chrome-tip > label, .site-chrome-tip > details > summary, .site-chrome-tip > summary",
        ("test_navigatie.py::test_uitlegbolletjes_verschijnen_bij_hover_en_toetsenbord",),
        "uitleg verschijnt bij hover en is niet leeg",
    ),
    Knop(
        "zoeken",
        "Zoeken (venster, kruisje, zoekveld, filters)",
        "elke pagina; zoekpagina; handleiding",
        ".site-zoek-toggle, .site-zoek-close, .site-zoek-backdrop, .catalogus-zoek-input, "
        ".handleiding-zoek input[type=search], select[data-filter], .site-zoek-panel form button, form.catalogus-zoek-form button",
        ("test_zoeken.py", "test_overzichten.py::test_toets_enter_in_zoekveld"),
        "openen/sluiten (knop, kruisje, achtergrond, Escape); zoeken op woord en op onzin; filters alle opties; handleiding-zoeken; telefoon",
    ),
    Knop(
        "zoek-uitleg",
        "? in het zoekvenster",
        "zoekvenster",
        ".catalogus-zoek-tip-trigger",
        ("test_navigatie.py::test_uitleg_knopjes_in_het_zoekvenster",),
        "klapt open (aria-expanded) en sluit met Escape",
    ),
    Knop(
        "zoek-resultaat",
        "Afspelen, snelheid en id in een zoekresultaat",
        "zoekvenster en zoekpagina",
        ".catalogus-zoek-play, .catalogus-zoek-rate-trigger, .catalogus-zoek-rate-option, .catalogus-zoek-id",
        ("test_audio.py::test_afspeelknop_in_zoekresultaten",),
        "snelheidskeuze, afspeelknop, id-knop (alleen als de build audio bevat)",
    ),
    Knop(
        "translit",
        "Transliteratie (Ксл→Latn en Nls→Кирл)",
        "catalogus en koormappen",
        "input[data-translit-modus]",
        ("test_transliteratie.py",),
        "alle vier de standen (uit, Latijns, Cyrillisch, beide) en alle 12 overgangen; getoonde tekst; blijft na herladen en op andere pagina; "
        "samen met Noten, Weergave en Inzetregel",
    ),
    Knop(
        "translit-nvt",
        "Doorgekruiste transliteratieknop (niet beschikbaar)",
        "catalogus en koormappen",
        "button[data-translit-nvt]",
        ("test_transliteratie.py::test_richting_niet_beschikbaar_is_doorgekruist_en_keuze_blijft",
         "test_transliteratie.py::test_pagina_zonder_transliteratie_heeft_een_doorgekruiste_knop",
         "test_transliteratie.py::test_uitleg_van_doorgekruiste_knop_op_aanraakscherm"),
        "uitleg bij aanwijzen, klik en tik; de bewaarde keuze blijft behouden",
    ),
    Knop(
        "download",
        "Pagina als PDF downloaden",
        "catalogus en koormappen",
        "a[data-pagina-pdf-download]",
        ("test_transliteratie.py::test_downloadknop_volgt_de_transliteratie",
         "test_transliteratie.py::test_klik_op_download_levert_een_pdf",
         "test_schermstand_weergave.py::test_downloadknop_volgt_de_schermstand"),
        "welke PDF bij welke transliteratiestand en weergave; echte klik levert een .pdf-bestand op (elke stand)",
    ),
    Knop(
        "inzetregel",
        "Inzetregel (vinkje)",
        "catalogus en koormappen met een inzet",
        "input[data-inzetregel-keuze]",
        ("test_inzet_en_menus.py::test_inzetregel_knop_schakelt_de_regel",
         "test_inzet_en_menus.py::test_inzetregel_blijft_werken_bij_elke_transliteratiestand"),
        "standaard uit; aan/uit, blijft na herladen, samen met elke transliteratiestand",
    ),
    Knop(
        "inzet",
        "Inzet (beginnoten laten horen) en ± instellingen",
        "stukken met VSA",
        "button.score-inzet-speel, button.score-inzet-kies, .inzet-paneel button, .inzet-paneel select, .inzet-paneel input",
        ("test_inzet_en_menus.py::test_inzetknop_speelt_en_stopt",
         "test_inzet_en_menus.py::test_inzet_instellingen_openen_sluiten_en_wijzigen"),
        "speelt en stopt; paneel opent/sluit (knop, Escape, klik ernaast); elke knop in het paneel; wijziging blijft na herladen",
    ),
    Knop(
        "oefenen",
        "♪ Oefenen en beluisteren (Coria)",
        "catalogus",
        "summary.score-oefen-tip-trigger, a.coria-play",
        ("test_inzet_en_menus.py::test_oefenen_menu_opent_en_wijst_naar_een_bestaand_bestand",
         "test_transliteratie.py::test_oefenen_link_volgt_de_transliteratie"),
        "menu opent; Coria-link wijst naar een MusicXML-bestand dat echt in de site staat; link volgt de transliteratiestand",
    ),
    Knop(
        "bronnen",
        "{} Bronnen en scherm",
        "catalogus",
        "summary.score-bron-tip-trigger, .score-action-menu-trigger, a.score-bron-show",
        ("test_inzet_en_menus.py::test_bronnen_tonen_de_brontekst_en_terug_naar_de_partituur",),
        "brontekst tonen en terug naar de partituur",
    ),
    Knop(
        "schermstand",
        "VSA / Noten / Noten + VSA (menu {})",
        "catalogus en koormappen (de keuze geldt voor de hele pagina)",
        "button[data-schermstand-switch]",
        ("test_schermstand_weergave.py::test_schermstand_knoppen_tonen_het_juiste_blad",
         "test_schermstand_weergave.py::test_schermstand_wordt_niet_onthouden",
         "test_schermstand_weergave.py::test_schermstand_samen_met_elke_transliteratiestand",
         "test_schermstand_weergave.py::test_koormap_opent_met_de_stand_van_elk_stuk",
         "test_schermstand_weergave.py::test_geen_vsa_partituur_knoppen_meer",
         "test_schermstand_weergave.py::test_downloadknop_volgt_de_schermstand"),
        "elke stand: juiste blad zichtbaar, plaatjes geladen, menu sluit, niet onthouden na herladen; samen met elke transliteratiestand; de PDF-download volgt de stand",
    ),
    Knop(
        "kopieer",
        "Kopieerknoppen (id, bieb, pad)",
        "catalogus",
        "button.kopieer-knop",
        ("test_inzet_en_menus.py::test_kopieerknoppen_zetten_de_tekst_op_het_klembord",),
        "de juiste tekst staat op het klembord en de melding 'Gekopieerd' verschijnt",
    ),
    Knop(
        "status",
        "? bij de publicatiestatus",
        "catalogus",
        "summary.publicatiestatus-tip-trigger",
        ("test_inzet_en_menus.py::test_publicatiestatus_hulpje_klapt_open_en_dicht",),
        "klapt open met tekst en sluit bij klik ernaast",
    ),
    Knop(
        "audiobalk",
        "Audiobalk (afspelen, ±10 s, snelheid, sluiten)",
        "catalogus",
        "button.score-audio-bar-btn, select.score-audio-bar-rate-select, input.score-audio-bar-seek, a.score-audio-play",
        ("test_audio.py::test_audiobalk_opent_bedient_en_sluit",),
        "balk opent, alle knoppen, alle snelheden, sluit (alleen als de build audio bevat)",
    ),
    Knop(
        "niveau",
        "Niveau: Stap voor stap / Alle opties",
        "handleiding",
        "[data-niveau-nav] button",
        ("test_handleiding_ui.py::test_niveau_schakelaar_toont_het_gekozen_niveau",
         "test_handleiding_ui.py::test_niveau_blijft_na_herladen_en_volgt_het_adres"),
        "juiste blokken zichtbaar; keuze in het adres en onthouden; adres wint van onthouden keuze",
    ),
    Knop(
        "tabs",
        "Tabbladen",
        "handleiding",
        ".paginatabs-lijst [role=tab]",
        ("test_handleiding_ui.py::test_tabbladen_klik_toetsenbord_en_adres",),
        "klik, pijltjestoetsen, Home/End, adres met #tab",
    ),
    Knop(
        "uitleg-popup",
        "Uitleg bij een woord of bestandsformaat",
        "handleiding",
        ".uitleg",
        ("test_handleiding_ui.py::test_uitleg_popup_bij_muis_toetsenbord_en_escape",),
        "verschijnt bij muis en toetsenbord; sluit met Escape en klik ernaast",
    ),
    Knop(
        "commandos",
        "Alles uitklappen (commandolijsten)",
        "handleiding",
        "button.commandos-knop, details.commando > summary",
        ("test_handleiding_ui.py::test_alles_uitklappen_bij_commandos",),
        "alles open en weer dicht",
    ),
    Knop(
        "boom",
        "Uitklapbare lijsten (catalogus per soort/herkomst/speciaal, werkvoorraad)",
        "overzichten",
        "details.catalogus-boom-branch > summary, details.catalogus-boom-leaf > summary, details.werkvoorraad > summary",
        ("test_overzichten.py::test_uitklaplijsten_openen_en_sluiten",),
        "elke tak en elk blad opent met inhoud en sluit weer; geen fouten; knoppen in een blad zijn zichtbaar",
    ),
    Knop(
        "oefenspeler",
        "Oefenspeler (kiezen, menu's, afspelen, markeren, instellen)",
        "Catalogus > Speciaal > Oefenspeler; /oefenspeler/ (via ♪ Oefenen en het zoekvenster)",
        "#oefenspeler button, #oefenspeler input, #oefenspeler select",
        ("test_oefenspeler.py::test_lijst_zoeken_en_stuk_openen",
         "test_oefenspeler.py::test_titel_catalogus_id_en_terug",
         "test_oefenspeler.py::test_partituur_met_bogen_in_de_speler",
         "test_oefenspeler.py::test_stuk_openen_vanuit_het_oefenmenu",
         "test_oefenspeler.py::test_menus_en_knoppen_van_de_speler",
         "test_oefenspeler.py::test_eigen_bestand_openen"),
        "lijst met zoeken; stuk openen; drie menu's open/dicht; weergave; start/stop; markeren; stapknoppen; herstellen; handleiding; eigen bestand",
    ),
    Knop(
        "knoplinks",
        "Knoppen die een bestand of pagina openen (links)",
        "overal",
        "a.btn",
        ("test_knoplinks.py::test_interne_links_en_bestanden_bestaan",),
        "elke interne link, plaatje en script wijst naar iets dat bestaat",
    ),
)
