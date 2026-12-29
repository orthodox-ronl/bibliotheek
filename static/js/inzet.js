/**
 * Knop "Inzet": laat de beginnoten van S, A, T en B (of van de enige stem) na
 * elkaar klinken. Het knopje ernaast opent de keuzes van de koorleider; die
 * blijven in localStorage op dit apparaat.
 * Orgel, fluit en stemfluit maakt de browser zelf (Web Audio); de andere
 * klanken zijn korte opnamen uit static/inzet-klanken/.
 * Contract: docs/specs/schermpartituur.md §2.4.
 */
(function () {
  var Kern = window.__inzetKern;
  var AudioCtx = window.AudioContext || window.webkitAudioContext;
  if (!Kern || !AudioCtx) return;

  var context = null;
  var klinkt = []; /* oscillatoren van de lopende inzet */
  var knop = null; /* knop van de lopende inzet */
  var einde = 0;
  var beurt = 0; /* alleen de laatste klik mag nog gaan klinken */
  var cache = {};
  var buffers = {}; /* opgehaalde opnamen */
  var KLANKMAP = new URL("../inzet-klanken/", document.currentScript.src).href;
  var OPSLAG = "bibliotheek-inzet";
  var stand = lees();
  var paneel = null; /* open paneel */

  function lees() {
    try {
      return Kern.instellingen(JSON.parse(window.localStorage.getItem(OPSLAG)));
    } catch (e) {
      return Kern.instellingen(null);
    }
  }

  function bewaar() {
    try {
      window.localStorage.setItem(OPSLAG, JSON.stringify(stand));
    } catch (e) {
      /* privemodus: de keuze geldt dan alleen zolang de pagina open is */
    }
  }

  function stop() {
    klinkt.forEach(function (osc) {
      try {
        osc.stop();
      } catch (e) {
        /* al gestopt */
      }
    });
    klinkt = [];
    window.clearTimeout(einde);
    if (knop) knop.setAttribute("aria-pressed", "false");
    knop = null;
  }

  /*
   * Sterkte per boventoon (index 1 = grondtoon). Boventonen houden lage noten
   * hoorbaar op een telefoonluidspreker; de fluit heeft er bewust weinig.
   */
  var KLANKEN = {
    orgel: { naam: "Orgel", volume: 0.5, sterkte: [0, 1, 0.5, 0.3, 0.15, 0.08] },
    fluit: { naam: "Fluit", volume: 0.6, sterkte: [0, 1, 0.12, 0.05] },
    stemfluit: {
      naam: "Stemfluit",
      volume: 0.4,
      sterkte: [0, 1, 0.8, 0.75, 0.6, 0.5, 0.4, 0.3, 0.22, 0.16, 0.1],
    },
    piano: { naam: "Piano" },
    fmpiano: { naam: "Elektrische piano" },
    klavecimbel: { naam: "Klavecimbel" },
    vibrafoon: { naam: "Vibrafoon" },
  };

  function haalOpname(bestand) {
    if (!buffers[bestand]) {
      buffers[bestand] = fetch(KLANKMAP + bestand)
        .then(function (antwoord) {
          if (!antwoord.ok) throw new Error("HTTP " + antwoord.status);
          return antwoord.arrayBuffer();
        })
        .then(function (data) {
          return context.decodeAudioData(data);
        });
      buffers[bestand].catch(function () {
        delete buffers[bestand];
      });
    }
    return buffers[bestand];
  }

  /* Per toon de opname, of null als de klank door de browser wordt gemaakt. */
  function haalOpnamen(schema, klankNaam) {
    if (!Kern.OPNAMEN[klankNaam]) return null;
    return Promise.all(
      schema.map(function (toon) {
        var opname = Kern.opname(klankNaam, toon.midi);
        return haalOpname(opname.bestand).then(function (buffer) {
          return { buffer: buffer, snelheid: opname.snelheid, piek: opname.piek };
        });
      })
    );
  }

  /* opnamen: null = de browser maakt de klank zelf. */
  function speel(schema, opnamen, keuze) {
    var gekozen = KLANKEN[keuze.klank];
    if (!opnamen && !gekozen.sterkte) gekozen = KLANKEN.orgel;
    var klank =
      !opnamen &&
      context.createPeriodicWave(
        new Float32Array(gekozen.sterkte.length),
        new Float32Array(gekozen.sterkte)
      );
    var nu = context.currentTime + 0.05;
    schema.forEach(function (toon, i) {
      var bron;
      var hard;
      var aanzet = 0.02;
      if (opnamen) {
        bron = context.createBufferSource();
        bron.buffer = opnamen[i].buffer;
        bron.playbackRate.value = opnamen[i].snelheid;
        hard = Kern.sterkte(0.5, keuze.volume) / opnamen[i].piek;
        aanzet = 0.002; /* de aanslag van de opname niet wegvegen */
      } else {
        bron = context.createOscillator();
        bron.setPeriodicWave(klank);
        bron.frequency.value = toon.frequentie;
        hard = Kern.sterkte(gekozen.volume, keuze.volume);
      }
      var volume = context.createGain();
      var begin = nu + toon.start;
      var slot = begin + toon.duur;
      /* Zacht in en uit, anders hoor je klikken. */
      volume.gain.setValueAtTime(0, begin);
      volume.gain.linearRampToValueAtTime(hard, begin + aanzet);
      volume.gain.setValueAtTime(hard, slot - 0.05);
      volume.gain.linearRampToValueAtTime(0, slot);
      bron.connect(volume);
      volume.connect(context.destination);
      bron.start(begin);
      bron.stop(slot);
      klinkt.push(bron);
    });
    var laatste = schema[schema.length - 1];
    einde = window.setTimeout(stop, (laatste.start + laatste.duur) * 1000 + 100);
  }

  /* "F,0,4" uit data-inzet-*: {step, alter, octave}. */
  function toon(tekst) {
    var deel = String(tekst || "").split(",");
    if (deel.length !== 3) return null;
    return { step: deel[0], alter: Number(deel[1]), octave: Number(deel[2]) };
  }

  /* {noten, dootje, mode} van een stuk, zoals genoteerd. */
  function gegevens(vak) {
    /* De oefenspeler levert de beginnoten zelf (van de stemmen die je hoort). */
    if (vak.inzetGegevens) return Promise.resolve(vak.inzetGegevens());
    var url = vak.getAttribute("data-inzet-src");
    if (!url) {
      var noot = toon(vak.getAttribute("data-inzet-noot")) || {};
      noot.stem = "";
      noot.midi = parseInt(vak.getAttribute("data-inzet-midi"), 10);
      return Promise.resolve({
        noten: [noot],
        dootje: noot.step ? toon(vak.getAttribute("data-inzet-do")) : null,
        mode: vak.getAttribute("data-inzet-mode") || null,
      });
    }
    if (!cache[url]) {
      cache[url] = fetch(url)
        .then(function (antwoord) {
          if (!antwoord.ok) throw new Error("HTTP " + antwoord.status);
          return antwoord.text();
        })
        .then(function (xml) {
          var gevonden = Kern.beginnoten(xml);
          if (!gevonden) throw new Error("geen vier beginnoten");
          return { noten: gevonden, dootje: Kern.doUitKruizen(xml), mode: "majeur" };
        });
      cache[url].catch(function () {
        delete cache[url];
      });
    }
    return cache[url];
  }

  function keuzeVan(vak) {
    var keuze = Kern.geldend(stand, vak.getAttribute("data-inzet-id"));
    /* In de oefenspeler volgt de hoogte de instelling bij 'Afspelen'. */
    if (vak.inzetVerschuiving)
      keuze = Object.assign({}, keuze, { verschuiving: vak.inzetVerschuiving() });
    return keuze;
  }

  function klinkend(uit, keuze) {
    return Kern.verschuif(uit.noten, keuze.verschuiving, keuze.octaaf);
  }

  function start(button) {
    var vak = button.closest("[data-inzet]");
    var wasDeze = knop === button;
    stop();
    var mijnBeurt = ++beurt;
    if (wasDeze) return; /* tweede klik = stoppen */

    var voorbeeld = document.getElementById("score-audio-bar-element");
    if (voorbeeld && !voorbeeld.paused) voorbeeld.pause();

    /* iPhone: ook klinken met de stilschakelaar aan. */
    if (navigator.audioSession) navigator.audioSession.type = "playback";
    /* Aanmaken en hervatten moet direct in de klik gebeuren (iOS). */
    if (!context) context = new AudioCtx();
    var wakker = context.resume();

    knop = button;
    knop.setAttribute("aria-pressed", "true");
    Promise.all([gegevens(vak), wakker])
      .then(function (uit) {
        if (mijnBeurt !== beurt) return;
        var keuze = keuzeVan(vak);
        var schema = Kern.speelschema(klinkend(uit[0], keuze), keuze.lengte);
        var laden = haalOpnamen(schema, keuze.klank);
        if (!laden) return speel(schema, null, keuze);
        return laden.then(
          function (opnamen) {
            if (mijnBeurt === beurt) speel(schema, opnamen, keuze);
          },
          function (fout) {
            /* Liever een orgeltoon dan geen inzet. */
            if (window.console) console.warn("Inzet: opname niet geladen", fout);
            if (mijnBeurt === beurt) speel(schema, null, keuze);
          }
        );
      })
      .catch(function (fout) {
        if (mijnBeurt !== beurt) return;
        stop();
        button.textContent = "Geen inzet";
        button.disabled = true;
        if (window.console) console.warn("Inzet:", fout);
      });
  }

  /* {id: regel} van de stukken op deze pagina met een verschoven toonhoogte. */
  function verschovenRegels() {
    var regels = {};
    var werk = [];
    stand = lees();
    document.querySelectorAll("[data-inzet]").forEach(function (vak) {
      var keuze = keuzeVan(vak);
      if (!keuze.verschuiving) return;
      werk.push(
        gegevens(vak).then(function (uit) {
          regels[vak.getAttribute("data-inzet-id")] = Kern.downloadRegel(uit, keuze);
        })
      );
    });
    return Promise.all(werk).then(function () {
      return regels;
    });
  }
  /*
   * Inzetregel op het scherm, zolang de knop Inzetregel aan staat. Naast de
   * knop Inzet; past dat niet, dan op een eigen regel eronder.
   */
  function plaatsRegel(vak) {
    var bundel = vak.parentNode;
    var regel = bundel.querySelector(":scope > .score-inzetregel");
    var blad = bundel.querySelector(":scope > .score-partituur");
    if (!regel || !blad) return;
    blad.style.paddingTop = "";
    if (regel.hidden) return;
    regel.classList.remove("score-inzetregel--onder");
    var links = vak.offsetLeft + vak.offsetWidth + 10;
    regel.style.left = links + "px";
    regel.style.top = vak.offsetTop + "px";
    if (links + regel.offsetWidth <= bundel.clientWidth) return;
    regel.classList.add("score-inzetregel--onder");
    var boven = vak.offsetTop + vak.offsetHeight + 4;
    regel.style.left = "";
    regel.style.top = boven + "px";
    blad.style.paddingTop = boven + regel.offsetHeight + 4 + "px";
  }

  function werkRegelsBij() {
    var keuzevak = document.querySelector("[data-inzetregel-keuze]");
    document.querySelectorAll("[data-inzet]").forEach(function (vak) {
      var bundel = vak.parentNode;
      var regel = bundel.querySelector(":scope > .score-inzetregel");
      if (!regel) return;
      if (!keuzevak || !keuzevak.checked) {
        regel.hidden = true;
        plaatsRegel(vak);
        return;
      }
      gegevens(vak).then(
        function (uit) {
          if (!keuzevak.checked) return;
          regel.textContent = Kern.bladRegel(uit, keuzeVan(vak));
          regel.hidden = false;
          plaatsRegel(vak);
        },
        function (fout) {
          if (window.console) console.warn("Inzetregel:", fout);
        }
      );
    });
  }

  /* Opnieuw plaatsen als de breedte verandert (draaien, tabblad openen). */
  if (window.ResizeObserver) {
    var breedtes = new WeakMap();
    var kijker = new ResizeObserver(function (lijst) {
      lijst.forEach(function (item) {
        var breed = item.contentRect.width;
        if (breedtes.get(item.target) === breed) return;
        breedtes.set(item.target, breed);
        var vak = item.target.querySelector(":scope > [data-inzet]");
        if (vak) plaatsRegel(vak);
      });
    });
    document.querySelectorAll("[data-inzet]").forEach(function (vak) {
      kijker.observe(vak.parentNode);
    });
  }

  window.__bibliotheekInzet = {
    stop: function () {
      beurt++;
      stop();
    },
    ververs: function () {
      ververs();
    },
    verschovenRegels: verschovenRegels,
    werkRegelsBij: werkRegelsBij,
  };

  /* Knopje naast Inzet: toont de verschuiving; oranje = eigen instelling. */
  function werkKnoppenBij() {
    document.querySelectorAll("[data-inzet]").forEach(function (vak) {
      var id = vak.getAttribute("data-inzet-id");
      var eigen = Kern.heeftEigen(stand, id);
      var n = vak.inzetVerschuiving ? 0 : keuzeVan(vak).verschuiving;
      var kies = vak.querySelector("[data-inzet-kies]");
      vak.classList.toggle("score-inzet--eigen", eigen);
      kies.textContent = eigen ? "eigen " + Kern.kortTeken(n) : n ? Kern.kortTeken(n) : "\u00b1";
      kies.setAttribute(
        "aria-label",
        "Inzet instellen. Nu " +
          Kern.verschuivingTekst(n) +
          (eigen ? ", eigen instelling voor dit stuk" : ", algemene instelling")
      );
    });
    werkRegelsBij();
  }

  function element(tag, klasse, tekst) {
    var el = document.createElement(tag);
    if (klasse) el.className = klasse;
    if (tekst) el.textContent = tekst;
    return el;
  }

  function keuzeknop(tekst, actie, ingedrukt) {
    var b = element("button", "", tekst);
    b.type = "button";
    b.setAttribute("data-inzet-actie", actie);
    if (ingedrukt !== undefined) b.setAttribute("aria-pressed", String(ingedrukt));
    return b;
  }

  /* Kleine keuzelijst; opties als [waarde, tekst]. */
  function keuzelijst(titel, veld, opties, waarde) {
    var label = element("label", "", titel);
    var lijst = element("select");
    lijst.setAttribute("data-inzet-veld", veld);
    opties.forEach(function (optie) {
      var o = element("option", "", optie[1]);
      o.value = optie[0];
      o.selected = String(optie[0]) === String(waarde);
      lijst.appendChild(o);
    });
    label.appendChild(lijst);
    return label;
  }

  /* Naamsvermelding die de licentie van de pianoklank vraagt (CC BY 3.0). */
  function pianoBron() {
    var p = element("p", "inzet-uitleg", "Piano: ");
    var bron = element("a", "", "Salamander Grand Piano");
    bron.href = "https://github.com/sfzinstruments/SalamanderGrandPiano";
    var licentie = element("a", "", "CC BY 3.0");
    licentie.href = "https://creativecommons.org/licenses/by/3.0/";
    p.appendChild(bron);
    p.appendChild(document.createTextNode(" van Alexander Holm, bewerkt, "));
    p.appendChild(licentie);
    return p;
  }

  /* Regel met titel, −, waarde en +: zelfde vorm voor elke trapsgewijze keuze. */
  function stapper(titel, veld, waarde, opMin, opMax, minTekst, plusTekst) {
    var groep = element("div", "inzet-stapper");
    groep.setAttribute("role", "group");
    groep.setAttribute("aria-label", titel);
    groep.appendChild(element("span", "inzet-titel", titel));
    var min = keuzeknop("−", veld + ":-1");
    min.setAttribute("aria-label", minTekst);
    min.setAttribute("aria-disabled", String(opMin));
    var plus = keuzeknop("+", veld + ":1");
    plus.setAttribute("aria-label", plusTekst);
    plus.setAttribute("aria-disabled", String(opMax));
    var uit = element("output", "", waarde);
    uit.setAttribute("aria-live", "polite");
    groep.appendChild(min);
    groep.appendChild(uit);
    groep.appendChild(plus);
    return groep;
  }

  function tekenPaneel() {
    var vak = paneel.parentNode;
    var id = vak.getAttribute("data-inzet-id");
    var eigen = Kern.heeftEigen(stand, id);
    var keuze = keuzeVan(vak);
    var n = keuze.verschuiving;
    var vierstemmig =
      !!vak.getAttribute("data-inzet-src") || vak.hasAttribute("data-inzet-meerstemmig");
    var focus = paneel.contains(document.activeElement)
      ? document.activeElement.getAttribute("data-inzet-actie")
      : null;
    var veld = paneel.contains(document.activeElement)
      ? document.activeElement.getAttribute("data-inzet-veld")
      : null;
    paneel.textContent = "";

    if (!vierstemmig) {
      paneel.appendChild(
        element("p", "inzet-let-op", "Alleen de melodie is bekend: je hoort één toon.")
      );
    }

    var regime = element("div", "inzet-regime");
    regime.setAttribute("role", "group");
    regime.setAttribute("aria-label", "Welke instellingen gelden voor dit stuk");
    regime.appendChild(keuzeknop("Algemeen", "algemeen", !eigen));
    regime.appendChild(keuzeknop("Alleen voor dit stuk", "eigen", eigen));
    paneel.appendChild(regime);

    var tonen = element("p", "inzet-tonen", " ");
    paneel.appendChild(tonen);
    var dit = paneel;
    gegevens(vak).then(
      function (uit) {
        if (paneel === dit) tonen.textContent = Kern.inzetRegel(uit, keuze);
      },
      function () {
        tonen.textContent = "De beginnoten konden niet worden geladen.";
      }
    );

    if (vierstemmig) {
      var octaaf = keuzelijst(
        "Octaaf",
        "octaaf",
        [
          ["geen", "Zoals in het zangstuk (SATB)"],
          ["tb", "Tenor en bas een octaaf hoger"],
          ["b", "Alleen de bas een octaaf hoger"],
        ],
        keuze.octaaf
      );
      octaaf.className = "inzet-klank";
      paneel.appendChild(octaaf);
    }

    if (vak.inzetVerschuiving) {
      paneel.appendChild(
        element("p", "inzet-uitleg", "Toonhoogte: zoals gekozen bij 'Afspelen'.")
      );
    } else {
      paneel.appendChild(
        stapper(
          "Toonhoogte",
          "verschuiving",
          Kern.verschuivingTekst(n),
          n <= -Kern.MAX_HALVE_TONEN,
          n >= Kern.MAX_HALVE_TONEN,
          "Halve toon lager",
          "Halve toon hoger"
        )
      );
    }
    paneel.appendChild(
      stapper(
        "Volume",
        "volume",
        Kern.VOLUMES[keuze.volume - 1][1],
        keuze.volume <= 1,
        keuze.volume >= Kern.VOLUMES.length,
        "Zachter",
        "Harder"
      )
    );
    paneel.appendChild(
      stapper(
        "Toonlengte",
        "lengte",
        String(keuze.lengte).replace(".", ",") + " s",
        keuze.lengte === Kern.LENGTES[0],
        keuze.lengte === Kern.LENGTES[Kern.LENGTES.length - 1],
        "Kortere tonen",
        "Langere tonen"
      )
    );
    var klank = keuzelijst(
      "Klank",
      "klank",
      Kern.KLANKEN.map(function (k) {
        return [k, KLANKEN[k].naam];
      }),
      keuze.klank
    );
    klank.className = "inzet-klank";
    paneel.appendChild(klank);
    if (keuze.klank === "piano") paneel.appendChild(pianoBron());

    if (focus || veld) {
      var terug = paneel.querySelector(
        focus ? '[data-inzet-actie="' + focus + '"]' : '[data-inzet-veld="' + veld + '"]'
      );
      if (terug) terug.focus();
    }
  }

  function sluitPaneel() {
    if (!paneel) return;
    var vak = paneel.parentNode;
    vak.querySelector("[data-inzet-kies]").setAttribute("aria-expanded", "false");
    vak.removeChild(paneel);
    paneel = null;
  }

  function openPaneel(kies) {
    var vak = kies.closest("[data-inzet]");
    var wasDit = paneel && paneel.parentNode === vak;
    sluitPaneel();
    if (wasDit) return;
    paneel = element("div", "inzet-paneel");
    paneel.setAttribute("role", "dialog");
    paneel.setAttribute("aria-label", "Inzet instellen");
    vak.appendChild(paneel);
    kies.setAttribute("aria-expanded", "true");
    tekenPaneel();
    /* Anders vallen Klank en Volume op een laag scherm buiten beeld. */
    paneel.scrollIntoView({ block: "nearest", behavior: "smooth" });
  }

  function doe(actie) {
    var id = paneel.parentNode.getAttribute("data-inzet-id");
    stop();
    beurt++;
    var deel = actie.split(":"); /* bijv. "volume:-1" */
    if (actie === "algemeen") Kern.zetEigen(stand, id, false);
    else if (actie === "eigen") Kern.zetEigen(stand, id, true);
    else Kern.stap(stand, id, deel[0], Number(deel[1]));
    bewaar();
    werkKnoppenBij();
    tekenPaneel();
  }

  document.addEventListener("change", function (event) {
    var veld = event.target.getAttribute("data-inzet-veld");
    if (!veld || !paneel) return;
    stop();
    beurt++;
    Kern.zet(stand, paneel.parentNode.getAttribute("data-inzet-id"), veld, event.target.value);
    bewaar();
    tekenPaneel();
  });
  /* Andere schermstand ({}-menu): het plaatje verandert, de regel opnieuw plaatsen. */
  document.addEventListener("bibliotheek:schermstand", function () {
    window.setTimeout(werkRegelsBij, 0);
  });
  document.addEventListener("click", function (event) {
    var doel = event.target;
    if (paneel && paneel.contains(doel)) {
      var actie = doel.closest("[data-inzet-actie]");
      if (actie) doe(actie.getAttribute("data-inzet-actie"));
      return;
    }
    var speelknop = doel.closest("[data-inzet-speel]");
    if (speelknop) {
      start(speelknop);
      return;
    }
    var kies = doel.closest("[data-inzet-kies]");
    if (kies) openPaneel(kies);
    else sluitPaneel();
  });
  document.addEventListener("keydown", function (event) {
    if (event.key !== "Escape" || !paneel) return;
    var kies = paneel.parentNode.querySelector("[data-inzet-kies]");
    sluitPaneel();
    kies.focus();
  });
  window.addEventListener("pagehide", stop);
  /* Ander tabblad of terug-knop: opnieuw uit de opslag lezen. */
  function ververs() {
    stand = lees();
    werkKnoppenBij();
    if (paneel) tekenPaneel();
  }
  window.addEventListener("storage", ververs);
  window.addEventListener("pageshow", ververs);
  werkKnoppenBij();
})();
