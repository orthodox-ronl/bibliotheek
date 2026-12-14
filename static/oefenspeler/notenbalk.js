/*
 * Oefenspeler, notenbalk: tekent de gekozen partij als een lange regel die
 * onder een vaste afspeellijn doorschuift (zoals Coria).
 *
 * Dit is bewust het vervangbare onderdeel. De rest van de speler gebruikt
 * alleen: var balk = maak(element, maten); balk.toon(q); balk.herteken().
 * Een latere versie (met melisma's, bindbogen en VSA-lyrics, uit de
 * muziekrenderer) hoeft alleen die drie te bieden.
 */
(function () {
  "use strict";
  var NS = "http://www.w3.org/2000/svg";
  var SS = 9; /* afstand tussen twee notenbalklijnen, in px */
  var HOOGTE = 210;
  var ONDER = 100; /* y van de onderste lijn */
  var TEKSTY = 156;
  var T = null;

  function el(naam, attr, ouder) {
    var e = document.createElementNS(NS, naam);
    for (var k in attr) e.setAttribute(k, attr[k]);
    if (ouder) ouder.appendChild(e);
    return e;
  }

  function teken(ouder, naam, x, y) {
    var g = T[naam];
    var s = SS / 250;
    el("path", { d: g[0], transform: "translate(" + x + " " + y + ") scale(" + s + " " + -s + ")" }, ouder);
    return (g[3] - g[1]) * s;
  }

  function breedte(naam) {
    return ((T[naam][3] - T[naam][1]) * SS) / 250;
  }

  function lijn(ouder, x1, y1, x2, y2, dik) {
    el("line", { x1: x1, y1: y1, x2: x2, y2: y2, "stroke-width": dik || 1 }, ouder);
  }

  var LETTERS = "CDEFGAB";

  /* Trede op de balk: 0 = onderste lijn, +1 per letternaam omhoog. */
  function trede(noot, sleutel) {
    var d = noot.octave * 7 + LETTERS.indexOf(noot.step);
    var onderste = sleutel.teken === "F" ? 2 * 7 + 4 : 4 * 7 + 2; /* G2 of E4 */
    return d - (onderste + sleutel.octaaf * 7);
  }

  function y(t) {
    return ONDER - (t * SS) / 2;
  }

  var VOORTEKENS = {
    flat: "accidentalFlat",
    sharp: "accidentalSharp",
    natural: "accidentalNatural",
  };

  function toonsoortTekens(ouder, fifths, sleutel, x) {
    var kruisen = [8, 5, 9, 6, 3, 7, 4];
    var mollen = [4, 7, 3, 6, 2, 5, 1];
    var lijst = fifths > 0 ? kruisen : mollen;
    var naam = fifths > 0 ? "accidentalSharp" : "accidentalFlat";
    var zak = sleutel.teken === "F" ? -2 : 0;
    for (var i = 0; i < Math.min(Math.abs(fifths), 7); i++)
      x += teken(ouder, naam, x, y(lijst[i] + zak)) + 2;
    return x;
  }

  function sleutelTeken(ouder, sleutel, x) {
    var naam = sleutel.teken === "F" ? "fClef" : "gClef";
    var opLijn = sleutel.teken === "F" ? y(6) : y(2);
    var w = teken(ouder, naam, x, opLijn);
    if (sleutel.octaaf)
      el("text", { x: x + w / 2, y: opLijn + SS * 4.2, "class": "ob-octaaf", "text-anchor": "middle" }, ouder).textContent = "8";
    return x + w + 6;
  }

  var meetdoek = null;
  function tekstbreedte(s) {
    if (!meetdoek) meetdoek = document.createElement("canvas").getContext("2d");
    meetdoek.font = "16px Georgia, 'Times New Roman', serif";
    return meetdoek.measureText(s).width;
  }

  function basisBreedte(n) {
    return 18 + 16 * Math.sqrt(Math.max(n.duur, 0.25));
  }

  function rust(ouder, n, x) {
    if (n.type === "whole" || n.type === "breve") el("rect", { x: x, y: y(6), width: 12, height: SS / 2 }, ouder);
    else if (n.type === "half") el("rect", { x: x, y: y(4) - SS / 2, width: 12, height: SS / 2 }, ouder);
    else if (n.type === "eighth" || n.type === "16th") {
      el("circle", { cx: x + 3, cy: y(5), r: 2.6 }, ouder);
      el("path", { d: "M" + (x + 3) + " " + (y(5) + 2) + " q4 1 7 -3 l-5 16", "class": "ob-open", "stroke-width": 1.6 }, ouder);
    } else
      el("path", { d: "M" + (x + 2) + " " + y(7) + " l7 9 l-5 7 l6 8 q-10 -3 -5 7 q-12 -10 0 -10 l-6 -8 l6 -7 z" }, ouder);
  }

  function noot(ouder, n, sleutel, x) {
    var t = trede(n, sleutel);
    var kop =
      n.type === "whole" ? "noteheadWhole" :
      n.type === "breve" ? "noteheadDoubleWhole" :
      n.type === "half" ? "noteheadHalf" : "noteheadBlack";
    var w = breedte(kop);
    var v = VOORTEKENS[n.voorteken];
    if (v) teken(ouder, v, x - breedte(v) - 3, y(t));
    for (var l = -2; l >= t; l -= 2) lijn(ouder, x - 3, y(l), x + w + 3, y(l));
    for (var h = 10; h <= t; h += 2) lijn(ouder, x - 3, y(h), x + w + 3, y(h));
    teken(ouder, kop, x, y(t));
    for (var s = 0; s < n.stippen; s++)
      teken(ouder, "augmentationDot", x + w + 3 + s * 6, y(t % 2 === 0 ? t + 1 : t));
    if (kop === "noteheadWhole" || kop === "noteheadDoubleWhole") return;
    var op = t < 4;
    var sx = op ? x + w - 0.6 : x + 0.6;
    var eind = y(t) + (op ? -1 : 1) * SS * 3.3;
    lijn(ouder, sx, y(t), sx, eind, 1.2);
    if (n.type === "eighth") teken(ouder, op ? "flag8thUp" : "flag8thDown", sx - 0.5, eind);
    if (n.type === "16th") teken(ouder, op ? "flag16thUp" : "flag16thDown", sx - 0.5, eind);
  }

  function maatstreep(ouder, stijl, x, herhaalBegin, herhaalEind) {
    var boven = y(8);
    var onder = y(0);
    if (stijl === "none") return;
    if (stijl === "light-heavy") {
      lijn(ouder, x - 6, boven, x - 6, onder);
      lijn(ouder, x, boven, x, onder, 4);
    } else if (stijl === "heavy-light") {
      lijn(ouder, x, boven, x, onder, 4);
      lijn(ouder, x + 6, boven, x + 6, onder);
    } else if (stijl === "light-light") {
      lijn(ouder, x - 4, boven, x - 4, onder);
      lijn(ouder, x, boven, x, onder);
    } else lijn(ouder, x, boven, x, onder);
    var dx = herhaalBegin ? 10 : herhaalEind ? -14 : 0;
    if (dx) {
      teken(ouder, "repeatDot", x + dx, y(3));
      teken(ouder, "repeatDot", x + dx, y(5));
    }
  }

  function maak(houder, maten) {
    T = window.__oefenTekens;
    var svg = el("svg", { "class": "ob", height: HOOGTE, width: "100%" });
    houder.textContent = "";
    houder.appendChild(svg);
    var lijnen = el("g", { "class": "ob-lijnen" }, svg);
    var schuif = el("g", {}, svg);
    var kopwit = el("rect", { x: 0, y: y(14), height: y(-5) - y(14), "class": "ob-wit" }, svg);
    var kop = el("g", {}, svg);
    var cursor = el("line", { "class": "ob-cursor", y1: TEKSTY + 10, y2: TEKSTY + 38 }, svg);
    var ankers = []; /* [q, x] */
    var wissels = []; /* [q, sleutel, toonsoort] */
    var cursorX = 60;
    var kopSleutel = "";
    var laatsteQ = 0;

    function kopTeken(sleutel, fifths) {
      var sig = [sleutel.teken, sleutel.lijn, sleutel.octaaf, fifths].join();
      if (sig === kopSleutel) return;
      kopSleutel = sig;
      kop.textContent = "";
      var x = sleutelTeken(kop, sleutel, 6);
      x = toonsoortTekens(kop, fifths, sleutel, x);
      for (var i = 0; i <= 8; i += 2) lijn(kop, 0, y(i), x + 4, y(i));
      kopwit.setAttribute("width", x + 4);
      cursorX = x + 30;
    }

    function teken_alles() {
      schuif.textContent = "";
      ankers = [];
      wissels = [];
      var sleutel = { teken: "G", lijn: 2, octaaf: 0 };
      var fifths = 0;
      var x = 0;
      var vorigTekstEind = -1e9;
      maten.forEach(function (maat, mi) {
        var veranderd = false;
        if (maat.sleutel) { veranderd = mi > 0 && JSON.stringify(maat.sleutel) !== JSON.stringify(sleutel); sleutel = maat.sleutel; }
        if (maat.toonsoort !== null) { veranderd = veranderd || (mi > 0 && maat.toonsoort !== fifths); fifths = maat.toonsoort; }
        wissels.push([maat.q, sleutel, fifths]);
        if (veranderd) {
          x = sleutelTeken(schuif, sleutel, x);
          x = toonsoortTekens(schuif, fifths, sleutel, x) + 8;
        }
        if (maat.herhaalBegin) {
          maatstreep(schuif, "heavy-light", x - 4, true, false);
          x += 22;
        }
        maat.woorden.forEach(function (w) {
          var tekst = el("text", { x: x, y: 14, "class": "ob-woorden" }, schuif);
          w.tekst.split("\n").forEach(function (regel, i) {
            el("tspan", { x: x, dy: i ? 15 : 0 }, tekst).textContent = regel;
          });
        });
        maat.noten.forEach(function (n) {
          if (n.akkoord) return;
          var streep = n.lettergreep === "begin" || n.lettergreep === "middle" ? "-" : "";
          var tw = n.tekst ? tekstbreedte(n.tekst + streep) : 0;
          if (n.voorteken) x += 10;
          /* de tekst staat gecentreerd onder de noot: geen overlap links */
          if (tw) x = Math.max(x, vorigTekstEind + tw / 2 - 5);
          ankers.push([maat.q + n.q, x]);
          if (n.rust) rust(schuif, n, x);
          else noot(schuif, n, sleutel, x);
          if (tw) {
            el("text", { x: x + 5, y: TEKSTY, "class": "ob-tekst", "text-anchor": "middle" }, schuif).textContent = n.tekst + streep;
            vorigTekstEind = x + 5 + tw / 2 + 7;
          }
          x += basisBreedte(n);
        });
        ankers.push([maat.q + maat.duur - 1e-4, x - 12]);
        var stijl = maat.rechts || "regular";
        maatstreep(schuif, stijl, x, false, !!maat.herhaalEind);
        x += 22;
      });
    }

    function xVan(q) {
      if (!ankers.length) return 0;
      var laag = 0;
      var hoog = ankers.length - 1;
      while (laag < hoog) {
        var mid = (laag + hoog + 1) >> 1;
        if (ankers[mid][0] <= q) laag = mid;
        else hoog = mid - 1;
      }
      var a = ankers[laag];
      var b = ankers[laag + 1];
      if (!b || b[0] <= a[0]) return a[1];
      return a[1] + (b[1] - a[1]) * Math.max(0, Math.min(1, (q - a[0]) / (b[0] - a[0])));
    }

    function toon(q) {
      laatsteQ = q;
      var w = wissels.length ? wissels[0] : [0, { teken: "G", lijn: 2, octaaf: 0 }, 0];
      for (var i = 1; i < wissels.length && wissels[i][0] <= q + 1e-6; i++) w = wissels[i];
      kopTeken(w[1], w[2]);
      schuif.setAttribute("transform", "translate(" + (cursorX - xVan(q)).toFixed(1) + " 0)");
      cursor.setAttribute("x1", cursorX + 5);
      cursor.setAttribute("x2", cursorX + 5);
    }

    function herteken() {
      lijnen.textContent = "";
      for (var i = 0; i <= 8; i += 2) el("line", { x1: 0, x2: "100%", y1: y(i), y2: y(i) }, lijnen);
      kopSleutel = "";
      teken_alles();
      toon(laatsteQ);
    }

    herteken();
    return { toon: toon, herteken: herteken };
  }

  window.__oefenBalk = { maak: maak };
})();
