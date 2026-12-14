/*
 * Oefenspeler: bediening. Sneltoetsen als bij Coria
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
  var KEUZE = OPSLAG + "-keuze";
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
  var keuze = { stem: "", zicht: "", cyrl: false, latn: false, vsa: false };
  try { Object.assign(keuze, JSON.parse(window.localStorage.getItem(KEUZE)) || {}); } catch (e) { /* geen opslag */ }
  var translit = {};
  var vsa = null; /* lettergrepen uit de .vsa-bron */
  var doel = null; /* aangeklikt vakje in de weg: blijft gemarkeerd tijdens de aanloop */
  var stemmen = []; /* de partijen die samen klinken */
  var weg = []; /* stukken van de route: {stap, tot, label} */

  function onthoud() {
    try { window.localStorage.setItem(KEUZE, JSON.stringify(keuze)); } catch (e) { /* geen opslag */ }
  }

  function standaard() {
    var laag = stuk && /^(t|b)/i.test(stuk.partijen[gekozen].stem);
    return {
      eigen: 90, anderen: 35, klank: laag ? "square" : "triangle", klankAnderen: "piano", tempo: 100,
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
    ["kies-stuk", "speler"].forEach(function (id) {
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

  function openXml(xml, translitXml, vsaData) {
    vsa = vsaData || null;
    stuk = Kern.leesStuk(xml);
    translit = Kern.translitKaart(stuk);
    if (translitXml) Object.assign(translit, Kern.translitKaart(Kern.leesStuk(translitXml)));
    meld("");
    $("titel").textContent = stuk.titel;
    document.title = stuk.titel + " - oefenen";
    openSpeler();
  }

  function haal(url) {
    return fetch(url)
      .then(function (a) {
        if (!a.ok) throw new Error("Niet gevonden (HTTP " + a.status + "): " + url);
        return a.arrayBuffer();
      })
      .then(naarXml);
  }

  function openUrl(url, translitUrl, vsaUrl) {
    meld("");
    var tekens = vsaUrl
      ? fetch(vsaUrl).then(function (a) { return a.ok ? a.json() : null; }).catch(function () { return null; })
      : Promise.resolve(null);
    /* zonder omschrijving kan het stuk ook */
    var extra = translitUrl ? haal(translitUrl).catch(function () { return ""; }) : Promise.resolve("");
    return Promise.all([haal(url), extra, tekens])
      .then(function (x) { openXml(x[0], x[1], x[2]); })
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
      var soort = isEigen ? instel.klank : instel.klankAnderen;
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
      if ((isEigen ? instel.klank : instel.klankAnderen) !== "piano") return;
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
    zetSpeelt(false);
  }

  /* Start en Stop zijn een knop. */
  function zetSpeelt(aan) {
    $("start").setAttribute("aria-pressed", aan ? "true" : "false");
    $("start").textContent = aan ? "Stop" : "Start";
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
    zetSpeelt(true);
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
        zetSpeelt(false);
        meld("De pianoklank kan niet worden geladen. Kies onder Geluid een andere klank of probeer opnieuw.");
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
    $("plek").value = String(t);
    var p = plan.plaats(t);
    balk.toon(p.maat, p.binnen);
    toonWeg(p.stap);
    if (speelt) beeld = window.requestAnimationFrame(teken);
  }

  /* ---- speler openen ---- */

  function openSpeler() {
    if (plan) stopSpelen();
    stemmen = Kern.samen(stuk, 0);
    var met = stemmen.filter(function (i) { return stuk.partijen[i].letter === keuze.stem; })[0];
    gekozen = met === undefined ? stemmen[0] : met;
    instel = leesInstel();
    plan = Kern.speelplan(stuk, gekozen);
    pos = 0;
    merk = null;
    gedempt = false;
    $("naar-merk").disabled = true;
    scherm("speler");
    $("bron").textContent = stuk.bron ? "bron: " + stuk.bron : "";
    $("plek").max = String(plan.duur);
    toonKnoppen();
    maakWeg();
    maakBalk();
    toonInstel();
    toonDemp();
    teken();
  }

  function kiesStem(i) {
    var door = $("start").getAttribute("aria-pressed") === "true";
    var t = nu();
    stopSpelen();
    var klankWas = standaard().klank;
    gekozen = i;
    keuze.stem = stuk.partijen[i].letter;
    doel = null;
    onthoud();
    /* de instellingen blijven; alleen een niet gewijzigde klank gaat mee met de stem */
    if (instel.klank === klankWas) instel.klank = standaard().klank;
    plan = Kern.speelplan(stuk, gekozen);
    pos = Math.min(t, plan.duur);
    toonKnoppen();
    maakBalk();
    toonInstel();
    if (klank) klank.meng(instel, !gedempt || meeluisteren);
    teken();
    if (door) start();
  }

  function zicht() {
    return keuze.zicht || (window.innerWidth < 600 ? "mijn" : "alle");
  }

  /* Knop die bij dit stuk niets doet: doorgestreept, met de reden in de uitleg. */
  function kruis(knop, niet) {
    knop.classList.toggle("os-kruis", niet);
    knop.setAttribute("aria-disabled", niet ? "true" : "false");
  }

  function heeftOm(soort) {
    if (translit[soort]) return true;
    var schrift = soort === "cyrl" ? /[\u0400-\u04FF]/ : /[A-Za-z]/;
    return !!vsa && vsa.lettergrepen.some(function (l) { return schrift.test(l.om); });
  }

  function toonKnoppen() {
    var alleen = stemmen.length < 2;
    ["stemmen", "zichtgroep", "demp", "rij-anderen"].forEach(function (id) { $(id).hidden = alleen; });
    var doos = $("stemmen");
    doos.textContent = "";
    stemmen.forEach(function (i) {
      var p = stuk.partijen[i];
      var b = document.createElement("button");
      b.type = "button";
      b.className = "os-knop";
      b.textContent = p.letter || p.naam || "Stem " + (i + 1);
      b.setAttribute("aria-label", p.naam);
      b.setAttribute("data-uitleg", "stem");
      b.setAttribute("aria-pressed", i === gekozen ? "true" : "false");
      b.addEventListener("click", function () { if (i !== gekozen) kiesStem(i); });
      doos.appendChild(b);
    });
    document.querySelectorAll("[data-zicht]").forEach(function (b) {
      b.setAttribute("aria-pressed", b.getAttribute("data-zicht") === zicht() ? "true" : "false");
    });
    ["cyrl", "latn"].forEach(function (soort) {
      var kan = heeftOm(soort);
      kruis($(soort), !kan);
      $(soort).setAttribute("aria-pressed", kan && keuze[soort] ? "true" : "false");
    });
    kruis($("vsa"), !vsa);
    $("vsa").setAttribute("aria-pressed", vsa && keuze.vsa ? "true" : "false");
  }

  /* De tekst onder de noten: van de eigen stem, anders van een stem die hem wel heeft. */
  function tekstVan(mi) {
    var volg = [gekozen].concat(stemmen);
    for (var k = 0; k < volg.length; k++) {
      var maat = stuk.partijen[volg[k]].maten[mi];
      if (maat && Kern.lettergrepen(maat).length) return maat;
    }
    return null;
  }

  function tekstRegels(mi) {
    var aan = ["cyrl", "latn"].filter(function (s) { return keuze[s] && heeftOm(s); });
    var maat = tekstVan(mi);
    var noten = maat ? maat.noten.filter(function (n) { return n.tekst && !n.akkoord; }) : [];
    var bron = Kern.vsaBij(vsa, noten.map(function (n) { return n.tekst; }));
    function rij(teksten) {
      return noten.map(function (n, i) {
        var v = bron[i];
        var streep = v ? v.woordverder : n.lettergreep === "begin" || n.lettergreep === "middle";
        return {
          q: n.q, tekst: teksten[i] ? teksten[i] + (streep ? "-" : "") : "",
          hoog: v && v.hoog, lang: v && v.lang, strofe: v && v.regeleind,
        };
      });
    }
    var rijen = [rij(noten.map(function (n) { return n.tekst; }))];
    /* een maat heeft hoogstens een omschrijving: die staat op de tweede regel */
    if (aan.length) {
      var sleutel = maat ? Kern.lettergrepen(maat).join("|") : "";
      var om = aan.map(function (s) { return translit[s] && translit[s][sleutel]; }).filter(Boolean)[0];
      if (!om)
        om = bron.map(function (v) {
          var soort = v && /[\u0400-\u04FF]/.test(v.om) ? "cyrl" : "latn";
          return v && v.om && aan.indexOf(soort) >= 0 ? v.om : "";
        });
      rijen.push(rij(om));
    }
    return rijen;
  }

  function maakBalk() {
    var balken;
    function stem(i) { return { maten: stuk.partijen[i].maten, mijn: i === gekozen }; }
    var letters = stemmen.map(function (i) { return stuk.partijen[i].letter; }).join("");
    if (zicht() === "mijn") balken = [[stem(gekozen)]];
    else if (letters === "SATB") balken = [[stem(stemmen[0]), stem(stemmen[1])], [stem(stemmen[2]), stem(stemmen[3])]];
    else balken = stemmen.map(function (i) { return [stem(i)]; });
    balk = window.__oefenBalk.maak($("balk"), {
      maten: stuk.partijen[gekozen].maten,
      balken: balken,
      tekstRegels: tekstRegels,
      vsa: !!(vsa && keuze.vsa),
      tik: function (mi, q) {
        /* de eerstvolgende keer dat deze maat klinkt, anders de eerste */
        var vanaf = plan.plaats(nu()).stap;
        var seg = plan.segmenten;
        var i = -1;
        for (var k = 0; k < seg.length; k++)
          if (seg[k].maat === mi && (i < 0 || (k >= vanaf && seg[i].maat === mi && i < vanaf))) i = k;
        if (i < 0) return;
        var deel = stuk.partijen[gekozen].maten[mi].duur;
        spring(seg[i].t + (deel ? (q / deel) * seg[i].duur : 0));
      },
    });
  }

  /* ---- de weg door het stuk (herhaling, slot, D.S.) ---- */

  function maakWeg() {
    var seg = plan.segmenten;
    var maten = stuk.partijen[gekozen].maten;
    weg = [];
    seg.forEach(function (s, k) {
      var vorige = weg[weg.length - 1];
      if (!vorige || s.reden || s.maat !== seg[k - 1].maat + 1)
        weg.push({ stap: k, tot: k, reden: s.reden });
      else vorige.tot = k;
    });
    var doos = $("weg");
    doos.textContent = "";
    doos.hidden = weg.length < 2;
    weg.forEach(function (w, n) {
      var van = maten[seg[w.stap].maat].nr;
      var tot = maten[seg[w.tot].maat].nr;
      var b = document.createElement("button");
      b.type = "button";
      b.className = "os-knop";
      b.setAttribute("data-uitleg", "weg");
      b.textContent = (w.reden ? w.reden + ": " : "") + "maat " + van + (tot !== van ? "-" + tot : "");
      b.addEventListener("click", function () {
        /* met een aanloop van een maat, om de sprong zelf te oefenen */
        doel = n;
        spring(plan.segmenten[Math.max(0, w.stap - (n ? 1 : 0))].t);
      });
      doos.appendChild(b);
    });
  }

  function toonWeg(stap) {
    var nu = -1;
    weg.forEach(function (w, n) {
      if (stap >= w.stap && stap <= w.tot) nu = n;
    });
    /* tijdens de aanloop (de maat ervoor) blijft het gekozen vakje aan */
    if (doel !== null && weg[doel] && stap === weg[doel].stap - 1) nu = doel;
    else if (nu !== doel) doel = null;
    var knoppen = $("weg").children;
    weg.forEach(function (w, n) {
      if (knoppen[n]) knoppen[n].setAttribute("aria-current", n === nu ? "step" : "false");
    });
  }

  function toonInstel() {
    document.querySelectorAll("[data-s]").forEach(function (v) {
      v.value = String(instel[v.getAttribute("data-s")]);
    });
    $("tempo-uit").textContent = instel.tempo + "%";
  }

  function toonDemp() {
    $("demp").setAttribute("aria-pressed", gedempt ? "true" : "false");
    $("demp").textContent = gedempt ? "Eigen stem gedempt" : "Eigen stem dempen";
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
  $("start").addEventListener("click", function () {
    if ($("start").getAttribute("aria-pressed") !== "true") return start();
    stopSpelen();
    teken();
  });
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

  var toon = document.querySelector('[data-s="transpose"]');
  [4, 3, 2, 1, 0, -1, -2, -3, -4].forEach(function (n) {
    var o = document.createElement("option");
    o.value = String(n);
    o.textContent = n === 0 ? "-" :
      Math.abs(n) + (Math.abs(n) === 1 ? " halve toon " : " halve tonen ") + (n > 0 ? "hoger" : "lager");
    toon.appendChild(o);
  });

  var OPNIEUW = { klank: 1, klankAnderen: 1, transpose: 1, octaaf: 1 };
  document.querySelectorAll("[data-s]").forEach(function (v) {
    var naam = v.getAttribute("data-s");
    v.addEventListener("input", function () {
      var t = nu(); /* eerst: tempo() verandert hieronder */
      var waarde = /^klank/.test(naam) ? v.value : Number(v.value);
      var door = $("start").getAttribute("aria-pressed") === "true";
      if (naam === "tempo" || OPNIEUW[naam]) {
        stopSpelen();
        pos = t;
      }
      instel[naam] = waarde;
      try { window.localStorage.setItem(OPSLAG, JSON.stringify(instel)); } catch (e) { /* geen opslag */ }
      $("tempo-uit").textContent = instel.tempo + "%";
      if (klank) klank.meng(instel, !gedempt || meeluisteren);
      if (door && (naam === "tempo" || OPNIEUW[naam])) start();
    });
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
    var knop = { Enter: "start", Home: "begin", m: "merk", b: "naar-merk" }[e.key];
    if (knop) {
      e.preventDefault();
      $(knop).click();
    } else if (e.key === "Escape") {
      stopSpelen();
      teken();
    } else if (e.key === "s") wisselDemp();
  });

  window.addEventListener("resize", function () {
    if (balk && !$("speler").hidden) balk.herteken(true);
  });

  document.querySelectorAll("[data-zicht]").forEach(function (b) {
    b.addEventListener("click", function () {
      keuze.zicht = b.getAttribute("data-zicht");
      onthoud();
      toonKnoppen();
      maakBalk();
      teken();
    });
  });
  ["cyrl", "latn"].forEach(function (soort) {
    $(soort).addEventListener("click", function () {
      if (!heeftOm(soort)) return toonUitleg($(soort));
      keuze[soort] = !keuze[soort];
      onthoud();
      toonKnoppen();
      maakBalk();
      teken();
    });
  });
  $("vsa").addEventListener("click", function () {
    if (!vsa) return toonUitleg($("vsa"));
    keuze.vsa = !keuze.vsa;
    onthoud();
    toonKnoppen();
    maakBalk();
    teken();
  });
  $("handknop").addEventListener("click", function () {
    $("handleiding").hidden = !$("handleiding").hidden;
    if (!$("handleiding").hidden) $("handleiding").scrollIntoView({ behavior: "smooth" });
  });

  /* ---- uitleg bij de knoppen ---- */

  var ballon = document.createElement("div");
  ballon.id = "ballon";
  ballon.setAttribute("role", "tooltip");
  ballon.hidden = true;
  document.body.appendChild(ballon);
  var ballonKlok = 0;

  function sluitUitleg() {
    window.clearTimeout(ballonKlok);
    ballon.hidden = true;
  }

  function toonUitleg(knop) {
    var naam = knop.getAttribute("data-uitleg");
    var kop = $("uitleg-" + naam);
    if (!kop) return;
    sluitUitleg();
    var kort = kop.nextElementSibling;
    ballon.textContent = kort.textContent;
    if (kort.nextElementSibling && kort.nextElementSibling.tagName === "P") {
      var meer = document.createElement("a");
      meer.href = "#uitleg-" + naam;
      meer.textContent = "Meer uitleg";
      meer.addEventListener("click", function (e) {
        e.preventDefault();
        $("handleiding").hidden = false;
        sluitUitleg();
        kop.scrollIntoView({ behavior: "smooth", block: "start" });
      });
      ballon.appendChild(document.createElement("br"));
      ballon.appendChild(meer);
    }
    ballon.hidden = false;
    var r = knop.getBoundingClientRect();
    var links = Math.max(8, Math.min(r.left, document.documentElement.clientWidth - ballon.offsetWidth - 8));
    var boven = r.top - ballon.offsetHeight - 6;
    if (boven < 4) boven = r.bottom + 6;
    ballon.style.left = links + window.scrollX + "px";
    ballon.style.top = boven + window.scrollY + "px";
    ballonKlok = window.setTimeout(sluitUitleg, 9000);
  }

  var metMuis = window.matchMedia && window.matchMedia("(hover: hover)").matches;
  var wacht = 0;
  if (metMuis) {
    document.addEventListener("mouseover", function (e) {
      var knop = e.target.closest && e.target.closest("[data-uitleg]");
      window.clearTimeout(wacht);
      if (knop) wacht = window.setTimeout(function () { toonUitleg(knop); }, 700);
      else if (ballon.contains(e.target)) window.clearTimeout(ballonKlok);
      else if (!ballon.hidden) wacht = window.setTimeout(sluitUitleg, 700);
    });
  }
  /* In de ?-stand legt een tik op een knop uit wat hij doet, zonder dat te doen. */
  var vraag = false;
  function zetVraag(aan) {
    vraag = aan;
    $("uitlegknop").setAttribute("aria-pressed", aan ? "true" : "false");
  }
  document.addEventListener("click", function (e) {
    window.clearTimeout(wacht);
    var knop = e.target.closest("[data-uitleg]");
    if (knop && knop.id === "uitlegknop") {
      e.stopPropagation();
      zetVraag(!vraag);
      if (vraag) toonUitleg(knop);
      else sluitUitleg();
    } else if (vraag && knop) {
      e.stopPropagation();
      e.preventDefault();
      zetVraag(false);
      toonUitleg(knop);
    } else if (!ballon.contains(e.target) && !(knop && knop.getAttribute("aria-disabled") === "true"))
      sluitUitleg();
  }, true);
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") { sluitUitleg(); zetVraag(false); }
  });

  $("terug").addEventListener("click", function (e) {
    e.preventDefault();
    if (plan) stopSpelen();
    if (bijUrl) window.history.back();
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
          if (s.xml) openXml(s.xml, s.translitXml, s.vsa);
          else openUrl(s.url, s.translit, s.vsa);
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
    f.arrayBuffer().then(naarXml).then(function (x) { openXml(x); }).catch(function (e) {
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
