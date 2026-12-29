/*
 * Oefenspeler: bediening. Sneltoetsen als bij Coria
 * (https://coria.nl/instellingen.html). Plan: docs/plan-oefenspeler.md.
 *
 * Aanroep:  /oefenspeler/?url=<pad of adres van een .mxl of .musicxml>
 *           (optioneel &translit=<...> en &vsa=<...json>)
 * Zonder url: een lijst (lijst.json van de site-build, of stukken.json van
 * scripts/oefenspeler.py, of window.__oefenBundel in de proefpagina) en
 * "eigen bestand openen".
 */
(function () {
  "use strict";
  var Kern = window.__oefenKern;
  var bundel = window.__oefenBundel || null;
  var OPSLAG = "bibliotheek-oefenspeler";
  var KEUZE = OPSLAG + "-keuze";
  var VOORUIT = 1.2; /* zoveel seconden geluid wordt vooraf klaargezet */

  function $(id) { return document.getElementById(id); }

  /* Op de site hangt de speler aan een pagina; adressen in de lijst zijn relatief aan /oefenspeler/. */
  var plek = document.querySelector("[data-oefen-basis]");
  var BASIS = plek ? new URL(plek.getAttribute("data-oefen-basis"), window.location.href).href : "";
  var DOORVERWIJS = plek ? plek.getAttribute("data-doorverwijs") : "";
  var KEUZE_PAGINA = plek ? plek.getAttribute("data-keuze") || DOORVERWIJS : "";
  function adres(u) { return u && BASIS ? new URL(u, BASIS).href : u; }

  var zoekDelen = new URLSearchParams(window.location.search);
  var bijUrl = zoekDelen.get("url");

  var stuk = null;
  var gekozen = 0;
  var plan = null;
  var balk = null;
  var balkNr = 0; /* welke maakBalk-aanroep geldt (het plaatje komt later binnen) */
  var svgBron = null; /* {basis, oefen}: plaatjes van de site-renderer bij dit stuk */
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
  var stemmenUit = {}; /* andere stemmen die niet klinken: {partijnummer: true} */
  var instel;
  var keuze = { stem: "", zicht: "", cyrl: false, latn: false, vsa: false };
  try { Object.assign(keuze, JSON.parse(window.localStorage.getItem(KEUZE)) || {}); } catch (e) { /* geen opslag */ }
  var translit = {};
  var vsa = null; /* lettergrepen uit de .vsa-bron */
  var stemmen = []; /* de partijen die samen klinken */
  var weg = []; /* stukken van de route: {stap, tot, label} */

  function meng() {
    if (klank) klank.meng(instel, !gedempt || meeluisteren, stemmenUit);
  }

  function onthoud() {
    try { window.localStorage.setItem(KEUZE, JSON.stringify(keuze)); } catch (e) { /* geen opslag */ }
  }

  function standaard() {
    var eerste = stuk && stuk.partijen[gekozen].maten[0];
    var laag = !!(eerste && eerste.sleutel && eerste.sleutel.teken === "F");
    return {
      eigen: 90, anderen: 35, klank: laag ? "square" : "triangle", klankAnderen: "piano", tempo: 100,
      transpose: 0, stereo: 0, volume: 80, octaaf: 0,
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
    if (eind < 0) return Promise.reject(new Error("Het bestand is beschadigd."));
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
        return Promise.reject(new Error("Deze browser is te oud om dit bestand te openen. Werk de browser bij."));
      return new Response(
        new Blob([inhoud]).stream().pipeThrough(new DecompressionStream("deflate-raw"))
      ).text();
    }
    return Promise.reject(new Error("In dit bestand staat geen muziek."));
  }

  /* De partituurgetrouwe versie (bogen, volta's, tekens, zoals in de catalogus) gaat voor
     de afspeelversie; is hij er niet of kan hij niet gelezen worden, dan de afspeelversie. */
  function kiesWeergave(xml, partituurXml) {
    if (!partituurXml) return xml;
    try { Kern.speelplan(Kern.leesStuk(partituurXml), 0); return partituurXml; }
    catch (e) { return xml; }
  }

  /* De knoppenreeks staat boven en onder de noten; elke knop heeft een data-k, de onderste ook een id. */
  function zet(naam, doe) {
    document.querySelectorAll('[data-k="' + naam + '"]').forEach(doe);
  }
  function opKlik(naam, doe) {
    zet(naam, function (b) { b.addEventListener("click", doe); });
  }

  /* Kop: de kruimelbalk is Terug / catalogus-id / "Uit: ..." (de pagina waar je vandaan kwam),
     of de titel van het stuk als je ergens anders vandaan komt. */
  function zetKop(kop) {
    var plekTitel = $("titel");
    plekTitel.textContent = kop;
    document.title = kop + " - oefenen";
    var cat = zoekDelen.get("cat");
    var plekCat = $("kruimel-cat");
    plekCat.textContent = "";
    if (cat && BASIS) {
      var a = document.createElement("a");
      a.href = new URL("../catalogus/" + cat + "/", BASIS).href;
      a.textContent = cat;
      a.title = "Dit stuk in de catalogus";
      plekCat.appendChild(a);
      plekCat.appendChild(document.createTextNode(" / "));
    }
    var vanaf = zoekDelen.get("vanaf");
    if (vanaf) {
      plekTitel.textContent = "Uit: ";
      var vu = zoekDelen.get("vanafurl");
      if (vu && BASIS) {
        var b = document.createElement("a");
        b.href = new URL(vu, window.location.href).href;
        b.textContent = vanaf;
        plekTitel.appendChild(b);
      } else plekTitel.appendChild(document.createTextNode(vanaf));
    }
  }

  function openXml(xml, translitXml, vsaData, partituurXml, svgInfo) {
    vsa = vsaData || null;
    svgBron = svgInfo || null;
    stuk = Kern.leesStuk(kiesWeergave(xml, partituurXml));
    translit = Kern.translitKaart(stuk);
    if (translitXml) Object.assign(translit, Kern.translitKaart(Kern.leesStuk(translitXml), true));
    meld("");
    zetKop(zoekDelen.get("titel") || stuk.titel);
    openSpeler();
  }

  function haal(url) {
    return fetch(url)
      .then(function (a) {
        if (!a.ok) throw new Error("Het bestand is niet gevonden.");
        return a.arrayBuffer();
      })
      .then(naarXml);
  }

  function openUrl(url, translitUrl, vsaUrl, partituurUrl, svgInfo) {
    meld("");
    var tekens = vsaUrl
      ? fetch(vsaUrl).then(function (a) { return a.ok ? a.json() : null; }).catch(function () { return null; })
      : Promise.resolve(null);
    /* zonder omschrijving kan het stuk ook */
    var extra = translitUrl ? haal(translitUrl).catch(function () { return ""; }) : Promise.resolve("");
    var partituur = partituurUrl ? haal(partituurUrl).catch(function () { return ""; }) : Promise.resolve("");
    return Promise.all([haal(url), extra, tekens, partituur])
      .then(function (x) { openXml(x[0], x[1], x[2], x[3], svgInfo); })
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
          klank.speel(toonHoogte(n.midi, isEigen), Math.max(begin, context.currentTime), duur, soort, isEigen, n.sterkte, stem.partij);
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
      var klankNaam = isEigen ? instel.klank : instel.klankAnderen;
      stem.noten.forEach(function (n) {
        var midi = toonHoogte(n.midi, isEigen);
        set[klankNaam + midi] = [klankNaam, midi];
      });
    });
    return Object.keys(set).map(function (k) { return set[k]; });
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
    zet("start", function (b) {
      b.setAttribute("aria-pressed", aan ? "true" : "false");
      b.setAttribute("aria-label", aan ? "Stop" : "Start");
    });
  }

  function start() {
    if (!plan) return;
    var Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return meld("Deze browser kan geen geluid maken. Probeer een andere of nieuwere browser.");
    if (speelt) return;
    stopInzet();
    if (!context) {
      context = new Ctx();
      klank = window.__oefenKlank.maak(context, laadOpname);
    }
    context.resume();
    if (pos >= plan.duur - 0.01) pos = 0;
    var mijn = ++bezig;
    zetSpeelt(true);
    meng();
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
        meld("Het instrument kan niet worden geladen. Kies onder 'Afspelen' een ander instrument, of probeer het opnieuw.");
      }
    );
  }

  function laadOpname(bestand) {
    if (bundel && bundel.klanken) {
      var b64 = bundel.klanken[bestand];
      if (!b64) return Promise.reject(new Error("opname ontbreekt: " + bestand));
      return Promise.resolve(Uint8Array.from(atob(b64), function (c) { return c.charCodeAt(0); }).buffer);
    }
    return fetch((BASIS || "") + "../inzet-klanken/" + bestand).then(function (a) {
      if (!a.ok) throw new Error("HTTP " + a.status);
      return a.arrayBuffer();
    });
  }

  function spring(t) {
    var door = speelt || $("start").getAttribute("aria-pressed") === "true";
    stopSpelen();
    if (balk) balk.volg();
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
    var met = stemmen.filter(function (i) { return stemSleutel(i) === keuze.stem; })[0];
    /* "B" bij een stuk met B1 en B2 (of andersom): dezelfde stemsoort */
    if (met === undefined && keuze.stem)
      met = stemmen.filter(function (i) { return stemSleutel(i).charAt(0) === keuze.stem.charAt(0); })[0];
    gekozen = met === undefined ? stemmen[0] : met;
    instel = leesInstel();
    plan = Kern.speelplan(stuk, gekozen);
    pos = 0;
    merk = null;
    gedempt = false;
    stemmenUit = {};
    scherm("speler");
    /* een Bibliotheek-id zegt een zanger niets */
    $("bron").textContent = stuk.bron && !/^Bibliotheek-id/i.test(stuk.bron) ? "bron: " + stuk.bron : "";
    $("plek").max = String(plan.duur);
    toonKnoppen();
    maakWeg();
    maakBalk();
    toonInstel();
    toonDemp();
    toonInzet();
    teken();
  }

  function stemSleutel(i) {
    return stuk.partijen[i].letter || stuk.partijen[i].stem;
  }

  function kiesStem(i) {
    var door = $("start").getAttribute("aria-pressed") === "true";
    var t = nu();
    stopSpelen();
    var klankWas = standaard().klank;
    gekozen = i;
    delete stemmenUit[i]; /* je eigen stem dempen gaat met 'mijzelf' */
    keuze.stem = stemSleutel(i);
    onthoud();
    /* de instellingen blijven; alleen een niet gewijzigde klank gaat mee met de stem */
    if (instel.klank === klankWas) instel.klank = standaard().klank;
    plan = Kern.speelplan(stuk, gekozen);
    pos = Math.min(t, plan.duur);
    toonKnoppen();
    maakBalk();
    toonInstel();
    meng();
    teken();
    if (door) start();
  }

  function zicht() {
    return keuze.zicht || "alle";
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
    document.querySelectorAll("[data-meerstemmig]").forEach(function (e) { e.hidden = alleen; });
    zet("demp", function (b) { b.hidden = alleen; });
    var eigenNaam = stuk.partijen[gekozen].stem;
    $("m-stem").textContent = alleen ? "Oefenpartij" : "Oefenpartij (" + stemSleutel(gekozen) + ")";
    $("m-stem").setAttribute("aria-label", alleen ? "Oefenpartij" : "Oefenpartij: " + eigenNaam);
    var doos = $("stemmen");
    doos.textContent = "";
    stemmen.forEach(function (i) {
      var p = stuk.partijen[i];
      var b = document.createElement("button");
      b.type = "button";
      b.className = "os-knop";
      b.textContent = stemSleutel(i) || "Stem " + (i + 1);
      b.setAttribute("aria-label", p.stem);
      b.setAttribute("data-uitleg", "stem");
      b.setAttribute("aria-pressed", i === gekozen ? "true" : "false");
      b.addEventListener("click", function () { if (i !== gekozen) kiesStem(i); });
      doos.appendChild(b);
    });
    document.querySelectorAll("[data-zicht]").forEach(function (b) {
      b.setAttribute("aria-pressed", b.getAttribute("data-zicht") === zicht() ? "true" : "false");
    });
    toonStemKnoppen();
    ["cyrl", "latn"].forEach(function (soort) {
      var kan = heeftOm(soort);
      kruis($(soort), !kan);
      $(soort).setAttribute("aria-pressed", kan && keuze[soort] ? "true" : "false");
    });
    kruis($("vsa"), !vsa);
    $("vsa").setAttribute("aria-pressed", vsa && keuze.vsa ? "true" : "false");
  }

  function andereStemmen() {
    return stemmen.filter(function (i) { return i !== gekozen; });
  }

  /* Mute: een knop per andere stem, voor de knop 'anderen'. Met een andere
     stem is 'anderen' genoeg. */
  function toonStemKnoppen() {
    var andere = andereStemmen();
    zet("demp-anderen", function (alles) {
      var groep = alles.parentNode;
      groep.querySelectorAll("[data-stem-uit]").forEach(function (b) { groep.removeChild(b); });
      if (andere.length < 2) return;
      andere.forEach(function (i) {
        var b = document.createElement("button");
        b.type = "button";
        b.className = "os-knop os-stemknop";
        b.textContent = stemSleutel(i) || String(i + 1);
        b.setAttribute("aria-label", stuk.partijen[i].stem + " dempen");
        b.setAttribute("data-uitleg", "dempstem");
        b.setAttribute("data-stem-uit", String(i));
        b.addEventListener("click", function () {
          if (stemmenUit[i]) delete stemmenUit[i];
          else stemmenUit[i] = true;
          toonDempAnderen();
        });
        groep.insertBefore(b, alles);
      });
    });
    toonDempAnderen();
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
    /* elke positie van een melisma hoort bij een eigen noot van de melodie */
    var melodie = stuk.partijen[stemmen[0]].maten[mi];
    function merken(i, v) {
      if (!v || !(v.hoog || v.lang)) return null;
      var hoog = v.hoog.split("&");
      var lang = v.lang.split("&");
      var aantal = Math.max(hoog.length, lang.length);
      var van = noten[i].q;
      var tot = i + 1 < noten.length ? noten[i + 1].q : maat.duur;
      var plekken = (melodie ? melodie.noten : []).filter(function (n) {
        return !n.rust && !n.akkoord && n.q >= van - 1e-4 && n.q < tot - 1e-4;
      }).map(function (n) { return n.q; });
      if (plekken.length !== aantal) {
        plekken = [];
        for (var k = 0; k < aantal; k++) plekken.push(van + ((tot - van) * k) / aantal);
      }
      return plekken.map(function (q, k) { return { q: q, hoog: hoog[k] || "", lang: lang[k] || "" }; });
    }
    function rij(teksten) {
      return noten.map(function (n, i) {
        var v = bron[i];
        var streep = v ? v.woordverder : n.lettergreep === "begin" || n.lettergreep === "middle";
        return {
          q: n.q, tekst: teksten[i] ? teksten[i] + (streep ? "-" : "") : "",
          merken: merken(i, v), strofe: v && v.regeleind,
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
    else if (stemmen.some(function (i) { return stuk.partijen[i].balk; })) {
      /* gesplitste stemmen: wat in het bestand op een balk staat, blijft samen */
      balken = [];
      var vorige = null;
      stemmen.forEach(function (i) {
        var b = stuk.partijen[i].balk;
        if (b && b === vorige) balken[balken.length - 1].push(stem(i));
        else balken.push([stem(i)]);
        vorige = b;
      });
    }
    else if (letters === "SATB") balken = [[stem(stemmen[0]), stem(stemmen[1])], [stem(stemmen[2]), stem(stemmen[3])]];
    else balken = stemmen.map(function (i) { return [stem(i)]; });
    function tik(mi, q) {
      /* de eerstvolgende keer dat deze maat klinkt, anders de eerste */
      var vanaf = plan.plaats(nu()).stap;
      var seg = plan.segmenten;
      var i = -1;
      for (var k = 0; k < seg.length; k++)
        if (seg[k].maat === mi && (i < 0 || (k >= vanaf && seg[i].maat === mi && i < vanaf))) i = k;
      if (i < 0) return;
      var deel = stuk.partijen[gekozen].maten[mi].duur;
      spring(seg[i].t + (deel ? (q / deel) * seg[i].duur : 0));
    }
    function oud() {
      return window.__oefenBalk.maak($("balk"), {
        maten: stuk.partijen[gekozen].maten,
        balken: balken,
        tekstRegels: tekstRegels,
        vsa: !!(vsa && keuze.vsa),
        wisMerk: wisMerk,
        tik: tik,
      });
    }
    var nr = ++balkNr;
    var eigenLetter = stuk.partijen[gekozen].svg || stuk.partijen[gekozen].letter;
    if (!svgBron || !window.__oefenBalkSvg || !eigenLetter) {
      balk = oud();
      toonMerk();
      return;
    }
    /* Zoals op de site: de SVG van de eigen muziekrenderer. Tot hij er is, een lege balk;
       ontbreekt hij (of past hij niet), dan tekent de speler zelf. */
    var echt = { toon: function () {}, herteken: function () {}, markeer: function () {}, volg: function () {} };
    balk = {
      toon: function (a, b) { echt.toon(a, b); },
      herteken: function (x) { echt.herteken(x); },
      markeer: function (x) { echt.markeer(x); },
      volg: function () { echt.volg(); },
    };
    $("balk").textContent = "Noten laden\u2026";
    var tr = keuze.cyrl && keuze.latn ? "beide" : keuze.cyrl ? "cyrl" : keuze.latn ? "latn" : "";
    window.__oefenBalkSvg
      .maak($("balk"), {
        basis: svgBron.basis,
        oefen: svgBron.oefen,
        ingebed: svgBron.ingebed,
        vsa: !!keuze.vsa,
        translit: tr,
        letters: letters,
        eigen: eigenLetter,
        mijn: zicht() === "mijn",
        tik: tik,
        wisMerk: wisMerk,
      })
      .then(function (b) {
        if (nr !== balkNr) return;
        echt = b;
        toonMerk();
        teken();
      })
      .catch(function () {
        if (nr !== balkNr) return;
        $("balk").textContent = "";
        echt = oud();
        toonMerk();
        teken();
      });
  }

  /* ---- markering ---- */

  function toonMerk() {
    zet("naar-merk", function (b) { b.disabled = merk === null; });
    zet("wis-merk", function (b) { b.disabled = merk === null; });
    if (!balk) return;
    var p = merk === null ? null : plan.plaats(merk + 0.001);
    balk.markeer(p && [p.maat, p.binnen]);
  }

  /* Aan het begin van de noot die nu bij de eigen stem klinkt. */
  function zetMerk() {
    var t = nu();
    var begin = plan.segmenten[plan.plaats(t).stap].t;
    var eigen = plan.stemmen.filter(function (s) { return s.partij === gekozen; })[0];
    eigen.noten.forEach(function (n) {
      if (n.t <= t + 0.001 && t < n.t + n.duur - 0.001) t = Math.max(n.t, begin);
    });
    merk = t;
    toonMerk();
  }

  function wisMerk() {
    merk = null;
    toonMerk();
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
    weg.forEach(function (w) {
      var van = maten[seg[w.stap].maat].nr;
      var tot = maten[seg[w.tot].maat].nr;
      var b = document.createElement("button");
      b.type = "button";
      b.className = "os-knop";
      b.setAttribute("data-uitleg", "weg");
      b.textContent = (w.reden ? w.reden + ": " : "") + "maat " + van + (tot !== van ? "-" + tot : "");
      b.addEventListener("click", function () { spring(plan.segmenten[w.stap].t); });
      doos.appendChild(b);
    });
  }

  function toonWeg(stap) {
    var nu = -1;
    weg.forEach(function (w, n) {
      if (stap >= w.stap && stap <= w.tot) nu = n;
    });
    var knoppen = $("weg").children;
    weg.forEach(function (w, n) {
      if (knoppen[n]) knoppen[n].setAttribute("aria-current", n === nu ? "step" : "false");
    });
  }

  /* Trapsgewijze keuzes: -, waarde, +, zoals bij Inzet. */
  function volume(v) { return v + "%"; }
  var STAPPEN = {
    tempo: { min: 30, max: 170, stap: 5, tekst: volume },
    transpose: { min: -4, max: 4, stap: 1, tekst: function (v) {
      return v ? (v > 0 ? "+" : "\u2212") + ["\u00bd", "1", "1\u00bd", "2"][Math.abs(v) - 1] + " toon" : "gelijk";
    } },
    volume: { min: 0, max: 100, stap: 10, tekst: volume },
    eigen: { min: 0, max: 100, stap: 10, tekst: volume },
    anderen: { min: 0, max: 100, stap: 10, tekst: volume },
    octaaf: { min: -12, max: 12, stap: 12, tekst: function (v) {
      return v ? (v > 0 ? "1 hoger" : "1 lager") : "gelijk";
    } },
    stereo: { min: -100, max: 100, stap: 25, tekst: function (v) {
      return v ? (v > 0 ? "rechts " : "links ") + Math.abs(v) : "midden";
    } },
  };
  /* Verhouding tussen de oefenpartij en de rest: [eigen volume, andere volume]. */
  var VERHOUDING = [
    [0, 100, "alleen de anderen"], [15, 100, "anderen veel harder"], [35, 90, "anderen harder"],
    [50, 80, "anderen iets harder"], [70, 70, "even hard"], [80, 50, "ik iets harder"],
    [90, 35, "ik harder"], [100, 15, "ik veel harder"], [100, 0, "alleen ik"],
  ];
  STAPPEN.verhouding = { min: 0, max: VERHOUDING.length - 1, stap: 1,
    tekst: function (v) { return VERHOUDING[v][2]; } };

  function lees(naam) {
    if (naam !== "verhouding") return instel[naam];
    var beste = 0;
    function afstand(v) { return Math.abs(v[0] - instel.eigen) + Math.abs(v[1] - instel.anderen); }
    VERHOUDING.forEach(function (v, i) { if (afstand(v) < afstand(VERHOUDING[beste])) beste = i; });
    return beste;
  }

  var OPNIEUW = { tempo: 1, klank: 1, klankAnderen: 1, transpose: 1, octaaf: 1 };
  /* eerst de instrumenten van Inzet, dan de eenvoudige klanken */
  var KLANKEN = [
    ["Instrumenten", [["orgel", "Orgel"], ["fluit", "Fluit"], ["stemfluit", "Stemfluit"], ["piano", "Piano"],
      ["fmpiano", "Elektrische piano"], ["klavecimbel", "Klavecimbel"], ["vibrafoon", "Vibrafoon"]]],
    ["Eenvoudige klanken", [["sine", "Zacht"], ["triangle", "Helder"], ["square", "Duidelijk"], ["sawtooth", "Scherp"]]],
  ];

  /* Op de knop 'Afspelen' staat hoeveel hele tonen het hoger of lager klinkt. */
  function afwijking(halveTonen) {
    if (!halveTonen) return "";
    var a = Math.abs(halveTonen);
    return (halveTonen > 0 ? "+" : "\u2212") + (Math.floor(a / 2) || "") + (a % 2 ? "\u00bd" : "");
  }

  function toonInstel() {
    var knop = $("m-opties");
    var anders = afwijking(instel.transpose);
    knop.textContent = anders ? "Afspelen " + anders : "Afspelen";
    knop.setAttribute("aria-label", anders ? "Afspelen, " + STAPPEN.transpose.tekst(instel.transpose) +
      (instel.transpose > 0 ? " hoger" : " lager") : "Afspelen");
    document.querySelectorAll("select[data-s]").forEach(function (v) {
      v.value = instel[v.getAttribute("data-s")];
    });
    document.querySelectorAll("[data-stap]").forEach(function (doos) {
      var naam = doos.getAttribute("data-stap");
      var def = STAPPEN[naam];
      var waarde = lees(naam);
      doos.querySelector("output").textContent = def.tekst(waarde);
      doos.querySelector("[data-min]").setAttribute("aria-disabled", String(waarde <= def.min));
      doos.querySelector("[data-plus]").setAttribute("aria-disabled", String(waarde >= def.max));
    });
  }

  function zetInstel(naam, waarde) {
    var t = nu(); /* eerst: tempo() verandert hieronder */
    var door = $("start").getAttribute("aria-pressed") === "true";
    if (OPNIEUW[naam]) {
      stopSpelen();
      pos = t;
    }
    if (naam === "verhouding") {
      instel.eigen = VERHOUDING[waarde][0];
      instel.anderen = VERHOUDING[waarde][1];
    } else instel[naam] = waarde;
    try { window.localStorage.setItem(OPSLAG, JSON.stringify(instel)); } catch (e) { /* geen opslag */ }
    toonInstel();
    if (naam === "transpose") toonInzet();
    meng();
    if (door && OPNIEUW[naam]) start();
  }

  document.querySelectorAll("[data-stap]").forEach(function (doos) {
    var naam = doos.getAttribute("data-stap");
    var def = STAPPEN[naam];
    var titel = doos.querySelector("span").textContent;
    function knop(teken, richting, attr, label) {
      var b = document.createElement("button");
      b.type = "button";
      b.textContent = teken;
      b.setAttribute(attr, "");
      b.setAttribute("aria-label", titel + " " + label);
      b.addEventListener("click", function () {
        var v = Math.max(def.min, Math.min(def.max, lees(naam) + richting * def.stap));
        if (v !== lees(naam)) zetInstel(naam, v);
      });
      doos.appendChild(b);
    }
    knop("\u2212", -1, "data-min", "lager");
    doos.appendChild(document.createElement("output"));
    knop("+", 1, "data-plus", "hoger");
  });
  document.querySelectorAll("select[data-s]").forEach(function (v) {
    KLANKEN.forEach(function (groep) {
      var g = document.createElement("optgroup");
      g.label = groep[0];
      groep[1].forEach(function (k) {
        var o = document.createElement("option");
        o.value = k[0];
        o.textContent = k[1];
        g.appendChild(o);
      });
      v.appendChild(g);
    });
    v.addEventListener("change", function () { zetInstel(v.getAttribute("data-s"), v.value); });
  });

  function toonDemp() {
    zet("demp", function (b) { b.setAttribute("aria-pressed", gedempt ? "true" : "false"); });
    meng();
  }

  function toonDempAnderen() {
    var andere = andereStemmen();
    var alles = andere.length > 0 && andere.every(function (i) { return stemmenUit[i]; });
    zet("demp-anderen", function (b) { b.setAttribute("aria-pressed", alles ? "true" : "false"); });
    document.querySelectorAll("[data-stem-uit]").forEach(function (b) {
      b.setAttribute("aria-pressed", stemmenUit[b.getAttribute("data-stem-uit")] ? "true" : "false");
    });
    stopInzet();
    meng();
  }

  /* ---- Inzet: dezelfde knop als bij de partituren (static/js/inzet.js) ---- */

  var inzetVak = document.querySelector("#oefenspeler [data-inzet]");

  function stopInzet() {
    if (window.__bibliotheekInzet && window.__bibliotheekInzet.stop) window.__bibliotheekInzet.stop();
  }

  /* De eerste noot van elke stem die je hoort; je eigen stem altijd, ook als
     'mijzelf' uit staat: die noot moet je zingen. */
  function beginnoten() {
    var noten = [];
    stemmen.forEach(function (i) {
      if (i !== gekozen && stemmenUit[i]) return;
      var maten = stuk.partijen[i].maten;
      for (var m = 0; m < maten.length; m++) {
        var n = maten[m].noten.filter(function (x) { return !x.rust && !x.akkoord; })[0];
        if (!n) continue;
        noten.push({
          stem: stemSleutel(i).charAt(0) || "S", step: n.step, alter: n.alter, octave: n.octave,
          midi: 12 * (n.octave + 1) + { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 }[n.step] + n.alter,
        });
        return;
      }
    });
    return noten;
  }

  function inzetGegevens() {
    var eerste = stuk.partijen[gekozen].maten[0];
    var kruizen = eerste && eerste.toonsoort !== null ? eerste.toonsoort : null;
    return {
      noten: beginnoten(),
      dootje: kruizen === null ? null : window.__inzetKern.doUitKruizen("<fifths>" + kruizen + "</fifths>"),
      mode: "majeur",
    };
  }

  function toonInzet() {
    if (!inzetVak) return;
    var kan = !!(window.__bibliotheekInzet && window.__bibliotheekInzet.ververs);
    inzetVak.hidden = !kan;
    if (!kan) return;
    var cat = zoekDelen.get("cat");
    inzetVak.setAttribute("data-inzet-id", cat ? "catalogus/" + cat : "oefenspeler/" + (stuk.titel || ""));
    if (stemmen.length > 1) inzetVak.setAttribute("data-inzet-meerstemmig", "");
    else inzetVak.removeAttribute("data-inzet-meerstemmig");
    inzetVak.inzetGegevens = inzetGegevens;
    inzetVak.inzetVerschuiving = function () { return instel.transpose; };
    stopInzet();
    window.__bibliotheekInzet.ververs();
  }

  function wisselDemp() {
    gedempt = !gedempt;
    meeluisteren = false;
    toonDemp();
  }

  /* Gedempt: kort klikken zet weer aan; vasthouden = even meeluisteren. */
  var ingedrukt = 0;
  zet("demp", function (knop) {
    knop.addEventListener("pointerdown", function () {
      if (!gedempt) return;
      ingedrukt = Date.now();
      meeluisteren = true;
      toonDemp();
    });
    ["pointerup", "pointercancel", "pointerleave"].forEach(function (naam) {
      knop.addEventListener(naam, function () {
        if (!meeluisteren) return;
        meeluisteren = false;
        if (naam !== "pointerup" || Date.now() - ingedrukt > 400) ingedrukt = -1;
        toonDemp();
      });
    });
    knop.addEventListener("click", function () {
      var vastgehouden = ingedrukt === -1;
      ingedrukt = 0;
      if (!vastgehouden) wisselDemp();
    });
  });

  var verschuif = $("plek");
  verschuif.addEventListener("input", function () { spring(Number(verschuif.value)); });
  $("vorige").addEventListener("click", function () { spring(Kern.maatStap(plan, nu(), -1)); });
  $("volgende").addEventListener("click", function () { spring(Kern.maatStap(plan, nu(), 1)); });
  opKlik("start", function () {
    if ($("start").getAttribute("aria-pressed") !== "true") return start();
    stopSpelen();
    teken();
  });
  opKlik("begin", function () { spring(0); });
  opKlik("merk", zetMerk);
  opKlik("naar-merk", function () { if (merk !== null) spring(merk); });
  opKlik("wis-merk", wisMerk);
  opKlik("demp-anderen", function () {
    var andere = andereStemmen();
    var alles = andere.every(function (i) { return stemmenUit[i]; });
    stemmenUit = {};
    if (!alles) andere.forEach(function (i) { stemmenUit[i] = true; });
    toonDempAnderen();
  });
  /* Inzet tijdens het afspelen: eerst stoppen, anders hoor je de tonen niet. */
  if (inzetVak) inzetVak.querySelector("[data-inzet-speel]").addEventListener("click", function () {
    if ($("start").getAttribute("aria-pressed") !== "true") return;
    stopSpelen();
    teken();
  });

  /* ---- de drie menu's ---- */

  var menuKnoppen = document.querySelectorAll("[data-menu]");
  function openMenu(welk) {
    menuKnoppen.forEach(function (b) {
      var open = b === welk;
      b.setAttribute("aria-expanded", open ? "true" : "false");
      $(b.getAttribute("data-menu")).hidden = !open;
    });
  }
  menuKnoppen.forEach(function (b) {
    b.addEventListener("click", function () {
      openMenu(b.getAttribute("aria-expanded") === "true" ? null : b);
    });
  });
  /* klik of tik ernaast (ook in de notenbalk) sluit menu en uitleg */
  document.addEventListener("pointerdown", function (e) {
    if (!e.target.closest(".os-paneel, [data-menu], #ballon")) openMenu(null);
    if (!e.target.closest("[data-uitleg], #ballon")) sluitUitleg();
  }, true);
  window.addEventListener("blur", function () { openMenu(null); }); /* klik buiten het kader */

  $("herstel").addEventListener("click", function () {
    try { window.localStorage.removeItem(OPSLAG); } catch (e) { /* geen opslag */ }
    var t = nu();
    var door = $("start").getAttribute("aria-pressed") === "true";
    stopSpelen();
    pos = t;
    instel = standaard();
    toonInstel();
    toonInzet();
    meng();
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
      openMenu(null);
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
    openMenu(null);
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
    var niet = knop.getAttribute("aria-disabled") === "true" && knop.getAttribute("data-niet");
    ballon.textContent = niet || kort.textContent;
    if (!niet && kort.nextElementSibling && kort.nextElementSibling.tagName === "P") {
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
    } else if (vraag && knop && knop.hasAttribute("data-menu")) {
      toonUitleg(knop); /* het menu gaat ook open, om de knoppen erin te kunnen vragen */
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
    /* Kwam je van een pagina van deze site: daar terug (catalogus, koormap, zoeken).
       Anders: naar de keuzepagina met de oefenbare stukken. */
    var kwamVanSite = false;
    try { kwamVanSite = !!document.referrer && new URL(document.referrer).origin === window.location.origin; } catch (x) { /* geen */ }
    if (bijUrl && kwamVanSite && window.history.length > 1) window.history.back();
    else if (bijUrl && KEUZE_PAGINA) window.location.href = KEUZE_PAGINA;
    else if (bijUrl) window.location.href = window.location.pathname;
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
      .slice(0, 500)
      .forEach(function (s) {
        var li = document.createElement("li");
        var b = document.createElement("button");
        b.type = "button";
        b.textContent = s.naam;
        b.addEventListener("click", function () {
          if (s.xml) openXml(s.xml, s.translitXml, s.vsa, "", s.svg ? { basis: s.svg, oefen: !!s.oefen, ingebed: s.svgIngebed } : null);
          else openUrl(adres(s.url), adres(s.translit), adres(s.vsa), adres(s.partituur), s.svg ? { basis: adres(s.svg), oefen: !!s.oefen } : null);
        });
        li.appendChild(b);
        ul.appendChild(li);
      });
  }

  function toonLijst() {
    meld("");
    $("titel").textContent = "Oefenspeler";
    $("kruimel-cat").textContent = "";
    scherm("kies-stuk");
    /* Op de site vervangt het zoekvenster van de catalogus de eenvoudige lijst. */
    var zoekVenster = document.querySelector(".os-zoekplek .catalogus-zoek");
    if (zoekVenster) {
      $("kies-stuk").appendChild(zoekVenster);
      ["zoek", "stukken"].forEach(function (id) { $(id).hidden = true; });
      var kop = document.querySelector(".os-lijstkop");
      if (kop) kop.hidden = true;
    }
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

  if (bijUrl)
    openUrl(bijUrl, zoekDelen.get("translit"), zoekDelen.get("vsa"), zoekDelen.get("partituur"),
      zoekDelen.get("svg") ? { basis: zoekDelen.get("svg"), oefen: zoekDelen.get("oefen") === "1" } : null);
  else if (DOORVERWIJS) {
    /* /oefenspeler/ zonder stuk: de keuzepagina staat bij Catalogus > Speciaal */
    window.location.replace(DOORVERWIJS);
  } else {
    toonLijst();
    (bundel
      ? Promise.resolve(bundel.stukken)
      : fetch((BASIS || "") + "lijst.json")
        .then(function (a) { if (!a.ok) throw new Error("geen lijst.json"); return a.json(); })
        .catch(function () { return fetch((BASIS || "") + "stukken.json").then(function (a) { return a.ok ? a.json() : []; }); })
    ).then(
      function (lijst) { stukken = lijst; vulLijst(); },
      function () { /* geen lijst: eigen bestand openen kan altijd */ }
    );
  }
})();
