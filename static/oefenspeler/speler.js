/*
 * Oefenspeler: bediening. Zelfde knoppen en sneltoetsen als Coria
 * (https://coria.nl/instellingen.html). Plan: docs/plan-oefenspeler.md.
 *
 * Aanroep:  index.html?url=<pad of adres van een .mxl of .musicxml>
 * Zonder url: een lijst (stukken.json van scripts/oefenspeler.py, of
 * window.__oefenBundel in de proefpagina) en "eigen bestand openen".
 */
(function () {
  "use strict";
  var Kern = window.__oefenKern;
  var bundel = window.__oefenBundel || null;
  var OPSLAG = "bibliotheek-oefenspeler";
  var VOORUIT = 1.2; /* zoveel seconden geluid wordt vooraf klaargezet */

  function $(id) { return document.getElementById(id); }

  var stuk = null;
  var gekozen = 0;
  var plan = null;
  var balk = null;
  var context = null;
  var klank = null;
  var speelt = false;
  var bezig = 0; /* alleen de laatste start mag gaan klinken */
  var pos = 0; /* plaats in seconden bij tempo 100% */
  var startKlok = 0;
  var startPos = 0;
  var gepland = []; /* per stem de index van de volgende noot */
  var klok = 0;
  var merk = null;
  var gedempt = false;
  var meeluisteren = false;
  var instel;

  function standaard() {
    var laag = stuk && /^(t|b)/i.test(stuk.partijen[gekozen].stem);
    return {
      eigen: 90, anderen: 35, klank: laag ? "square" : "triangle", tempo: 100,
      transpose: 0, stereo: 0, echo: 0, volume: 80, vibrato: 0, octaaf: 0,
    };
  }

  function leesInstel() {
    var s = standaard();
    try {
      var bewaard = JSON.parse(window.localStorage.getItem(OPSLAG)) || {};
      Object.keys(s).forEach(function (k) {
        if (typeof bewaard[k] === typeof s[k]) s[k] = bewaard[k];
      });
    } catch (e) { /* geen opslag: standaard */ }
    return s;
  }

  function meld(tekst) {
    $("melding").textContent = tekst || "";
    $("melding").hidden = !tekst;
  }

  function scherm(naam) {
    ["kies-stuk", "kies-partij", "speler"].forEach(function (id) {
      $(id).hidden = id !== naam;
    });
  }

  /* ---- bestand inlezen ---- */

  /* .mxl is een zip; .musicxml is gewone tekst. */
  function naarXml(data) {
    var bytes = new Uint8Array(data);
    if (!(bytes[0] === 0x50 && bytes[1] === 0x4b))
      return Promise.resolve(new TextDecoder("utf-8").decode(bytes));
    var v = new DataView(data);
    var eind = bytes.length - 22;
    while (eind >= 0 && v.getUint32(eind, true) !== 0x06054b50) eind--;
    if (eind < 0) return Promise.reject(new Error("Dit .mxl-bestand is beschadigd."));
    var p = v.getUint32(eind + 16, true);
    for (var i = 0; i < v.getUint16(eind + 10, true); i++) {
      var methode = v.getUint16(p + 10, true);
      var lengte = v.getUint32(p + 20, true);
      var naamLengte = v.getUint16(p + 28, true);
      var lokaal = v.getUint32(p + 42, true);
      var naam = new TextDecoder().decode(bytes.subarray(p + 46, p + 46 + naamLengte));
      p += 46 + naamLengte + v.getUint16(p + 30, true) + v.getUint16(p + 32, true);
      if (/^META-INF\//.test(naam) || !/\.(xml|musicxml)$/i.test(naam)) continue;
      var begin = lokaal + 30 + v.getUint16(lokaal + 26, true) + v.getUint16(lokaal + 28, true);
      var inhoud = bytes.subarray(begin, begin + lengte);
      if (methode === 0) return Promise.resolve(new TextDecoder().decode(inhoud));
      if (!window.DecompressionStream)
        return Promise.reject(new Error("Deze browser kan .mxl niet uitpakken. Werk de browser bij."));
      return new Response(
        new Blob([inhoud]).stream().pipeThrough(new DecompressionStream("deflate-raw"))
      ).text();
    }
    return Promise.reject(new Error("In dit .mxl-bestand zit geen partituur."));
  }

  function openXml(xml) {
    stuk = Kern.leesStuk(xml);
    meld("");
    $("titel").textContent = stuk.titel;
    document.title = stuk.titel + " - oefenen";
    var doos = $("partijen");
    doos.textContent = "";
    stuk.partijen.forEach(function (p, i) {
      var label = document.createElement("label");
      var keuze = document.createElement("input");
      keuze.type = "radio";
      keuze.name = "partij";
      keuze.value = String(i);
      keuze.required = true;
      if (stuk.partijen.length === 1) keuze.checked = true;
      label.appendChild(keuze);
      label.appendChild(document.createTextNode(" " + p.naam));
      doos.appendChild(label);
    });
    scherm("kies-partij");
  }

  function openUrl(url) {
    meld("");
    return fetch(url)
      .then(function (a) {
        if (!a.ok) throw new Error("Niet gevonden (HTTP " + a.status + "): " + url);
        return a.arrayBuffer();
      })
      .then(naarXml)
      .then(openXml)
      .catch(function (e) { meld("Dit stuk kan niet worden geopend. " + e.message); });
  }

  /* ---- afspelen ---- */

  function tempo() { return instel.tempo / 100; }

  function nu() {
    if (!speelt) return pos;
    return Math.min(plan.duur, startPos + Math.max(0, context.currentTime - startKlok) * tempo());
  }

  function toonHoogte(midi, isEigen) {
    return midi + instel.transpose + (isEigen ? instel.octaaf : 0);
  }

  function planVooruit() {
    var tot = startPos + (context.currentTime + VOORUIT - startKlok) * tempo();
    plan.stemmen.forEach(function (stem, i) {
      var isEigen = stem.partij === gekozen;
      var soort = isEigen ? instel.klank : "piano";
      while (gepland[i] < stem.noten.length && stem.noten[gepland[i]].t < tot) {
        var n = stem.noten[gepland[i]++];
        var over = Math.max(n.t, startPos); /* halverwege begonnen: de rest */
        var begin = startKlok + (over - startPos) / tempo();
        var duur = (n.t + n.duur - over) / tempo();
        if (duur > 0.02)
          klank.speel(toonHoogte(n.midi, isEigen), Math.max(begin, context.currentTime), duur, soort, isEigen);
      }
    });
    if (nu() >= plan.duur) {
      stopSpelen();
      zetPlek(plan.duur);
    }
  }

  function nodigeTonen() {
    var set = {};
    plan.stemmen.forEach(function (stem) {
      var isEigen = stem.partij === gekozen;
      if (isEigen && instel.klank !== "piano") return;
      stem.noten.forEach(function (n) { set[toonHoogte(n.midi, isEigen)] = true; });
    });
    return Object.keys(set).map(Number);
  }

  function stopSpelen() {
    pos = nu();
    speelt = false;
    bezig++;
    window.clearInterval(klok);
    if (klank) klank.stil();
    $("start").setAttribute("aria-pressed", "false");
  }

  function start() {
    if (!plan) return;
    var Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return meld("Deze browser kan geen geluid maken (geen Web Audio).");
    if (speelt) return;
    if (!context) {
      context = new Ctx();
      klank = window.__oefenKlank.maak(context, laadOpname);
    }
    context.resume();
    if (pos >= plan.duur - 0.01) pos = 0;
    var mijn = ++bezig;
    $("start").setAttribute("aria-pressed", "true");
    klank.meng(instel, !gedempt || meeluisteren);
    klank.laad(nodigeTonen()).then(
      function () {
        if (mijn !== bezig) return;
        speelt = true;
        startPos = pos;
        startKlok = context.currentTime + 0.08;
        gepland = plan.stemmen.map(function (stem) {
          var i = 0;
          while (i < stem.noten.length && stem.noten[i].t + stem.noten[i].duur <= pos + 0.001) i++;
          return i;
        });
        planVooruit();
        klok = window.setInterval(planVooruit, 100);
        teken();
      },
      function () {
        $("start").setAttribute("aria-pressed", "false");
        meld("De pianoklank kan niet worden geladen. Kies onder Settings een andere klank of probeer opnieuw.");
      }
    );
  }

  function laadOpname(bestand) {
    if (bundel && bundel.klanken) {
      var b64 = bundel.klanken[bestand];
      if (!b64) return Promise.reject(new Error("opname ontbreekt: " + bestand));
      return Promise.resolve(Uint8Array.from(atob(b64), function (c) { return c.charCodeAt(0); }).buffer);
    }
    return fetch("../inzet-klanken/" + bestand).then(function (a) {
      if (!a.ok) throw new Error("HTTP " + a.status);
      return a.arrayBuffer();
    });
  }

  function spring(t) {
    var door = speelt || $("start").getAttribute("aria-pressed") === "true";
    stopSpelen();
    zetPlek(t);
    if (door) start();
  }

  /* Na een wijziging in tempo, toonhoogte of klank: verder vanaf hier. */
  function opnieuw() {
    if ($("start").getAttribute("aria-pressed") === "true") spring(nu());
  }

  function zetPlek(t) {
    pos = Math.max(0, Math.min(plan.duur, t));
    teken();
  }

  var beeld = 0;
  function teken() {
    window.cancelAnimationFrame(beeld);
    var t = nu();
    balk.toon(plan.plaats(t).q);
    $("plek").value = String(t);
    if (speelt) beeld = window.requestAnimationFrame(teken);
  }

  /* ---- speler openen ---- */

  function openSpeler(i) {
    gekozen = i;
    instel = leesInstel();
    plan = Kern.speelplan(stuk, gekozen);
    pos = 0;
    merk = null;
    gedempt = false;
    $("naar-merk").disabled = true;
    scherm("speler");
    $("partijnaam").textContent = stuk.partijen[gekozen].naam;
    $("bron").textContent = stuk.bron ? "bron: " + stuk.bron : "";
    $("plek").max = String(plan.duur);
    balk = window.__oefenBalk.maak($("balk"), stuk.partijen[gekozen].maten);
    toonInstel();
    toonDemp();
    teken();
  }

  function toonInstel() {
    document.querySelectorAll("[data-s]").forEach(function (v) {
      v.value = String(instel[v.getAttribute("data-s")]);
    });
    $("tempo-uit").textContent = instel.tempo + "%";
  }

  function toonDemp() {
    $("demp").setAttribute("aria-pressed", gedempt ? "true" : "false");
    $("demp").textContent = gedempt ? "Eigen partij gedempt" : "Eigen partij dempen";
    if (klank) klank.meng(instel, !gedempt || meeluisteren);
  }

  function wisselDemp() {
    gedempt = !gedempt;
    meeluisteren = false;
    toonDemp();
  }

  /* Gedempt: kort klikken zet weer aan; vasthouden = even meeluisteren. */
  var ingedrukt = 0;
  $("demp").addEventListener("pointerdown", function () {
    if (!gedempt) return;
    ingedrukt = Date.now();
    meeluisteren = true;
    toonDemp();
  });
  ["pointerup", "pointercancel", "pointerleave"].forEach(function (naam) {
    $("demp").addEventListener(naam, function () {
      if (!meeluisteren) return;
      meeluisteren = false;
      if (naam !== "pointerup" || Date.now() - ingedrukt > 400) ingedrukt = -1;
      toonDemp();
    });
  });
  $("demp").addEventListener("click", function () {
    var vastgehouden = ingedrukt === -1;
    ingedrukt = 0;
    if (!vastgehouden) wisselDemp();
  });

  var verschuif = $("plek");
  verschuif.addEventListener("input", function () { spring(Number(verschuif.value)); });
  $("vorige").addEventListener("click", function () { spring(Kern.maatStap(plan, nu(), -1)); });
  $("volgende").addEventListener("click", function () { spring(Kern.maatStap(plan, nu(), 1)); });
  $("start").addEventListener("click", start);
  $("stop").addEventListener("click", function () { stopSpelen(); teken(); });
  $("begin").addEventListener("click", function () { spring(0); });
  $("merk").addEventListener("click", function () {
    merk = nu();
    $("naar-merk").disabled = false;
  });
  $("naar-merk").addEventListener("click", function () { if (merk !== null) spring(merk); });

  function klap(knop, doos) {
    $(knop).addEventListener("click", function () {
      var open = $(doos).hidden;
      $(doos).hidden = !open;
      $(knop).setAttribute("aria-expanded", open ? "true" : "false");
    });
  }
  klap("instellingen", "paneel");
  klap("meer-knop", "meer");

  var keuze = document.querySelector('[data-s="transpose"]');
  [4, 3, 2, 1, 0, -1, -2, -3, -4].forEach(function (n) {
    var o = document.createElement("option");
    o.value = String(n);
    o.textContent = n === 0 ? "-" :
      Math.abs(n) + (Math.abs(n) === 1 ? " halve toon " : " halve tonen ") + (n > 0 ? "hoger" : "lager");
    keuze.appendChild(o);
  });

  var OPNIEUW = { klank: 1, transpose: 1, octaaf: 1 };
  document.querySelectorAll("[data-s]").forEach(function (v) {
    var naam = v.getAttribute("data-s");
    v.addEventListener("input", function () {
      var t = nu(); /* eerst: tempo() verandert hieronder */
      var waarde = naam === "klank" ? v.value : Number(v.value);
      var door = $("start").getAttribute("aria-pressed") === "true";
      if (naam === "tempo" || OPNIEUW[naam]) {
        stopSpelen();
        pos = t;
      }
      instel[naam] = waarde;
      $("tempo-uit").textContent = instel.tempo + "%";
      if (klank) klank.meng(instel, !gedempt || meeluisteren);
      if (door && (naam === "tempo" || OPNIEUW[naam])) start();
    });
  });
  $("bewaar").addEventListener("click", function () {
    try {
      window.localStorage.setItem(OPSLAG, JSON.stringify(instel));
      $("bewaar").textContent = "Bewaard";
    } catch (e) {
      $("bewaar").textContent = "Bewaren lukt niet";
    }
    window.setTimeout(function () { $("bewaar").textContent = "Bewaar settings"; }, 1500);
  });
  $("herstel").addEventListener("click", function () {
    try { window.localStorage.removeItem(OPSLAG); } catch (e) { /* geen opslag */ }
    var t = nu();
    var door = $("start").getAttribute("aria-pressed") === "true";
    stopSpelen();
    pos = t;
    instel = standaard();
    toonInstel();
    if (klank) klank.meng(instel, !gedempt || meeluisteren);
    if (door) start();
  });

  document.addEventListener("keydown", function (e) {
    if ($("speler").hidden || e.ctrlKey || e.metaKey || e.altKey) return;
    var doel = e.target.tagName;
    if (doel === "SELECT") return;
    /* Enter op een knop hoort bij die knop */
    if (e.key === "Enter" && doel === "BUTTON") return;
    var knop = { Enter: "start", Escape: "stop", Home: "begin", m: "merk", b: "naar-merk" }[e.key];
    if (knop) {
      e.preventDefault();
      $(knop).click();
    } else if (e.key === "s") wisselDemp();
  });

  window.addEventListener("resize", function () {
    if (balk && !$("speler").hidden) balk.herteken();
  });

  $("kies-partij").addEventListener("submit", function (e) {
    e.preventDefault();
    var v = document.querySelector('input[name="partij"]:checked');
    if (v) openSpeler(Number(v.value));
  });

  $("terug").addEventListener("click", function (e) {
    e.preventDefault();
    if (plan) stopSpelen();
    if (!$("speler").hidden) scherm("kies-partij");
    else if (bijUrl) window.history.back();
    else toonLijst();
  });

  /* ---- lijst met stukken ---- */

  var stukken = [];
  function vulLijst() {
    var zoek = $("zoek").value.toLowerCase().split(/\s+/);
    var ul = $("stukken");
    ul.textContent = "";
    stukken
      .filter(function (s) {
        return zoek.every(function (w) { return s.naam.toLowerCase().indexOf(w) >= 0; });
      })
      .slice(0, 200)
      .forEach(function (s) {
        var li = document.createElement("li");
        var b = document.createElement("button");
        b.type = "button";
        b.textContent = s.naam;
        b.addEventListener("click", function () {
          if (s.xml) openXml(s.xml);
          else openUrl(s.url);
        });
        li.appendChild(b);
        ul.appendChild(li);
      });
  }

  function toonLijst() {
    meld("");
    $("titel").textContent = "Oefenspeler";
    scherm("kies-stuk");
  }

  $("zoek").addEventListener("input", vulLijst);
  $("bestand").addEventListener("change", function () {
    var f = this.files[0];
    if (!f) return;
    f.arrayBuffer().then(naarXml).then(openXml).catch(function (e) {
      meld("Dit bestand kan niet worden geopend. " + e.message);
    });
    this.value = "";
  });

  var bijUrl = new URLSearchParams(window.location.search).get("url");
  if (bijUrl) openUrl(bijUrl);
  else {
    toonLijst();
    (bundel
      ? Promise.resolve(bundel.stukken)
      : fetch("stukken.json").then(function (a) { return a.ok ? a.json() : []; })
    ).then(
      function (lijst) { stukken = lijst; vulLijst(); },
      function () { /* geen lijst: eigen bestand openen kan altijd */ }
    );
  }
})();
