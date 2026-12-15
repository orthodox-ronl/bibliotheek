/*
 * Oefenspeler, notenbalk: stilstaande regels (systemen) zoals op papier. De
 * gezongen noot en lettergreep lichten op; is een regel uit, dan schuift het
 * beeld een regel op. Niets schuift tijdens een regel.
 *
 * Dit is bewust het vervangbare onderdeel. De speler gebruikt alleen:
 *   var balk = maak(element, {maten, balken, tekstRegels, tik});
 *   balk.toon(maat, q);  balk.herteken();
 * balken: per notenbalk een lijst stemmen {maten, mijn}.
 */
(function () {
  "use strict";
  var NS = "http://www.w3.org/2000/svg";
  var SS = 9; /* afstand tussen twee notenbalklijnen, in px */
  var TEKSTHOOG = 22;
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
    el("path", { d: g[0], "class": "ob-glyf", transform: "translate(" + x + " " + y + ") scale(" + s + " " + -s + ")" }, ouder);
    return (g[3] - g[1]) * s;
  }

  function breedte(naam) {
    return ((T[naam][3] - T[naam][1]) * SS) / 250;
  }

  function lijn(ouder, x1, y1, x2, y2, dik) {
    el("line", { x1: x1, y1: y1, x2: x2, y2: y2, "stroke-width": dik || 1 }, ouder);
  }

  var LETTERS = "CDEFGAB";
  var G_SLEUTEL = { teken: "G", lijn: 2, octaaf: 0 };

  /* Trede op de balk: 0 = onderste lijn, +1 per letternaam omhoog. */
  function trede(noot, sleutel) {
    var d = noot.octave * 7 + LETTERS.indexOf(noot.step);
    var onderste = sleutel.teken === "F" ? 2 * 7 + 4 : 4 * 7 + 2; /* G2 of E4 */
    return d - (onderste + sleutel.octaaf * 7);
  }

  function y(balk, t) {
    return balk.onder - (t * SS) / 2;
  }

  var VOORTEKENS = { flat: "accidentalFlat", sharp: "accidentalSharp", natural: "accidentalNatural" };

  function toonsoortTekens(ouder, fifths, balk, x) {
    var lijst = fifths > 0 ? [8, 5, 9, 6, 3, 7, 4] : [4, 7, 3, 6, 2, 5, 1];
    var naam = fifths > 0 ? "accidentalSharp" : "accidentalFlat";
    var zak = balk.sleutel.teken === "F" ? -2 : 0;
    for (var i = 0; i < Math.min(Math.abs(fifths), 7); i++)
      x += teken(ouder, naam, x, y(balk, lijst[i] + zak)) + 2;
    return x;
  }

  function sleutelTeken(ouder, balk, x) {
    var naam = balk.sleutel.teken === "F" ? "fClef" : "gClef";
    var opLijn = y(balk, balk.sleutel.teken === "F" ? 6 : 2);
    var w = teken(ouder, naam, x, opLijn);
    if (balk.sleutel.octaaf)
      el("text", { x: x + w / 2, y: opLijn + SS * 4.2, "class": "ob-octaaf", "text-anchor": "middle" }, ouder).textContent = "8";
    return x + w + 6;
  }

  var meetdoek = null;
  function tekstbreedte(s) {
    if (!meetdoek) meetdoek = document.createElement("canvas").getContext("2d");
    meetdoek.font = "17px 'DejaVu Sans', Verdana, sans-serif";
    return meetdoek.measureText(s).width;
  }

  function rust(ouder, n, balk, x) {
    function h(t) { return y(balk, t); }
    if (n.type === "whole" || n.type === "breve") el("rect", { x: x, y: h(6), width: 12, height: SS / 2 }, ouder);
    else if (n.type === "half") el("rect", { x: x, y: h(4) - SS / 2, width: 12, height: SS / 2 }, ouder);
    else if (n.type === "eighth" || n.type === "16th") {
      el("circle", { cx: x + 3, cy: h(5), r: 2.6 }, ouder);
      el("path", { d: "M" + (x + 3) + " " + (h(5) + 2) + " q4 1 7 -3 l-5 16", "class": "ob-open", "stroke-width": 1.6 }, ouder);
    } else
      el("path", { d: "M" + (x + 2) + " " + h(7) + " l7 9 l-5 7 l6 8 q-10 -3 -5 7 q-12 -10 0 -10 l-6 -8 l6 -7 z" }, ouder);
  }

  /* op = stok omhoog (null: naar de hoogte) */
  function noot(ouder, n, balk, x, op) {
    var t = trede(n, balk.sleutel);
    var kop =
      n.type === "whole" ? "noteheadWhole" :
      n.type === "breve" ? "noteheadDoubleWhole" :
      n.type === "half" ? "noteheadHalf" : "noteheadBlack";
    var w = breedte(kop);
    var v = VOORTEKENS[n.voorteken];
    if (v) teken(ouder, v, x - breedte(v) - 3, y(balk, t));
    for (var l = -2; l >= t; l -= 2) lijn(ouder, x - 3, y(balk, l), x + w + 3, y(balk, l));
    for (var h = 10; h <= t; h += 2) lijn(ouder, x - 3, y(balk, h), x + w + 3, y(balk, h));
    teken(ouder, kop, x, y(balk, t));
    for (var s = 0; s < n.stippen; s++)
      teken(ouder, "augmentationDot", x + w + 3 + s * 6, y(balk, t % 2 === 0 ? t + 1 : t));
    /* Met twee stemmen op een balk staan de tekens alleen aan de buitenkant
       (boven de bovenste, onder de onderste stem), vrij van de tekst. */
    var binnenstem = op !== null && op === !!balk.laag;
    if (op === null) op = t < 4;
    if (n.fermate && !binnenstem && !balk.laag) teken(ouder, "fermataAbove", x - 4, y(balk, Math.max(t + (op ? 9 : 3), 10)));
    if (n.fermate && !binnenstem && balk.laag) {
      var fy = y(balk, 0) + SS * 3.6;
      el("path", { d: T.fermataAbove[0], "class": "ob-glyf",
        transform: "translate(" + (x - 4) + " " + fy + ") scale(" + SS / 250 + ")" }, ouder);
    }
    var onderaan = y(balk, 0) + SS * (op ? 1.6 : 4.4);
    if (kop !== "noteheadWhole" && kop !== "noteheadDoubleWhole") {
      var sx = op ? x + w - 0.6 : x + 0.6;
      var eind = y(balk, t) + (op ? -1 : 1) * SS * 3.3;
      lijn(ouder, sx, y(balk, t), sx, eind, 1.2);
      if (n.type === "eighth") teken(ouder, op ? "flag8thUp" : "flag8thDown", sx - 0.5, eind);
      if (n.type === "16th") teken(ouder, op ? "flag16thUp" : "flag16thDown", sx - 0.5, eind);
    }
    if (n.art.length && !binnenstem) {
      /* aan de stokkant, voorbij de stok */
      var ay = balk.laag ? onderaan : y(balk, t) + (op ? -1 : 1) * SS * (kop.indexOf("Whole") > 0 ? 1.4 : 4.1);
      var ax = x + w / 2;
      if (n.art.indexOf("staccato") >= 0) el("circle", { cx: ax, cy: ay, r: 2.2 }, ouder);
      if (n.art.indexOf("tenuto") >= 0) lijn(ouder, ax - 6, ay, ax + 6, ay, 2);
      if (n.art.indexOf("accent") >= 0) {
        lijn(ouder, ax - 7, ay - 4, ax + 7, ay, 1.6);
        lijn(ouder, ax - 7, ay + 4, ax + 7, ay, 1.6);
      }
      if (n.art.indexOf("strong-accent") >= 0) {
        lijn(ouder, ax - 5, ay + 4, ax, ay - 6, 1.8);
        lijn(ouder, ax, ay - 6, ax + 5, ay + 4, 1.8);
      }
    }
    return { x: x + w / 2, y: y(balk, t), op: op };
  }

  /* r: 1 = onder de noten, -1 = erboven */
  function boog(ouder, van, tot, r) {
    var x1 = van.x + 2, y1 = van.y + r * 7, x2 = tot.x - 2, y2 = tot.y + r * 7;
    var buik = r * Math.min(12, 6 + (x2 - x1) / 20);
    el("path", {
      d: "M" + x1 + " " + y1 + " Q" + (x1 + x2) / 2 + " " + ((y1 + y2) / 2 + buik) + " " + x2 + " " + y2,
      "class": "ob-open", "stroke-width": 1.4,
    }, ouder);
  }

  /* VSA-tekens van een positie, getekend zoals VSA-tooling dat doet
   * (svg_glyphs.py): hoogte erboven, lengte eronder. "~" en "-" als lengte en
   * "~" als hoogte tekenen niets. */
  function vsaTeken(ouder, hoog, lang, x, y) {
    var by = y - 17;
    var voor = "";
    if (hoog.length > 1 && "#\u266F+b\u266D".indexOf(hoog[0]) >= 0) {
      voor = hoog[0] === "b" || hoog[0] === "\u266D" ? "\u266D" : "+";
      hoog = hoog.slice(1);
    }
    var getal = /^[\/\\](\d+)$/.exec(hoog);
    var aantal = getal ? 1 : /^(\/+|\\+)$/.test(hoog) ? hoog.length : 0;
    if (hoog === "-") lijn(ouder, x - 5, by, x + 5, by, 1.2);
    for (var k = 0; k < aantal; k++) {
      var helling = hoog[0] === "/" ? 2.4 : -2.4;
      lijn(ouder, x - 5, by - k * 4.5 + helling, x + 5, by - k * 4.5 - helling, 1.2);
    }
    if (getal) el("text", { x: x + 7, y: by + 4, "class": "ob-octaaf" }, ouder).textContent = getal[1];
    if (voor) el("text", { x: x - 7, y: by + 4, "class": "ob-octaaf", "text-anchor": "end" }, ouder).textContent = voor;

    var ly = y + 5;
    function streep(tot, rij) {
      el("line", { x1: x - 6, x2: tot, y1: ly + rij * 4, y2: ly + rij * 4, "class": "ob-lang" }, ouder);
    }
    if (lang === "-." || lang === "~.") streep(x, 0);
    else if (lang === "_.") {
      streep(x + 6, 0);
      streep(x, 1); /* de punt: een halve streep eronder */
    } else if (/^_+$/.test(lang)) {
      for (var l = 0; l < lang.length; l++) streep(x + 6, l);
    } else if (/^\.+$/.test(lang)) {
      for (var p = 0; p < lang.length; p++)
        el("circle", { cx: x, cy: ly + p * 4, r: 1.8, "class": "ob-lang" }, ouder);
    }
  }

  function maatstreep(ouder, stijl, x, boven, onder) {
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
  }

  function maak(houder, opties) {
    T = window.__oefenTekens;
    var maten = opties.maten;
    var balkStemmen = opties.balken;
    var noten = {}; /* "maat:balk:stem" -> [{q, duur, groep}] */
    var kolommen = {}; /* maat -> [{q, regel, x, w}] */
    var regels = []; /* {svg, merk} */
    var nuNoten = [];
    var nuRegel = -1;
    var laatste = [0, 0];
    var breedteNu = 0;
    var merkPlek = null; /* [maat, q] van de markering */
    var vlag = null;

    /* Vlaggetje met stippellijn bij de gemarkeerde plaats; erop tikken wist. */
    function tekenMerk() {
      if (vlag) vlag.remove();
      vlag = null;
      if (!merkPlek) return;
      var kols = kolommen[merkPlek[0]] || [];
      var k = kols.filter(function (c) { return c.q <= merkPlek[1] + 1e-4; }).pop() || kols[0];
      if (!k) return;
      var svg = regels[k.regel].svg;
      var x = k.x + 2;
      vlag = el("g", { "class": "ob-vlag" }, svg);
      el("title", {}, vlag).textContent = "Markering wissen";
      lijn(vlag, x, 2, x, Number(svg.getAttribute("height")) - 4, 2);
      el("path", { d: "M" + x + " 2 l15 6 l-15 6 z" }, vlag);
      el("rect", { x: x - 8, y: 0, width: 30, height: 20, "class": "ob-raak" }, vlag);
      vlag.addEventListener("click", function (e) {
        e.stopPropagation();
        if (opties.wisMerk) opties.wisMerk();
      });
    }

    function markeer(plek) {
      merkPlek = plek;
      tekenMerk();
    }

    /* Per maat: de momenten waarop een getoonde stem inzet, met de ruimte. */
    function meet(mi) {
      var op = {};
      var merken = [];
      balkStemmen.forEach(function (stemmen, b) {
        stemmen.forEach(function (stem, s) {
          var maat = stem.maten[mi];
          if (!maat) return;
          maat.noten.forEach(function (n) {
            if (n.akkoord) return;
            var sleutel = n.q.toFixed(4);
            var k = op[sleutel] || (op[sleutel] = { q: n.q, noten: [], duur: n.duur, teksten: [], vt: 0 });
            k.noten.push({ b: b, s: s, n: n });
            k.duur = Math.min(k.duur, n.duur);
            if (n.voorteken) k.vt = 10;
          });
        });
      });
      var lijst = Object.keys(op).map(function (s) { return op[s]; })
        .sort(function (a, b) { return a.q - b.q; });
      opties.tekstRegels(mi).forEach(function (rij, r) {
        rij.forEach(function (t) {
          var k = op[t.q.toFixed(4)];
          if (!k) return;
          k.teksten[r] = t.tekst;
          if (r === 0) k.merk = t;
          if (r === 0 && t.merken) merken = merken.concat(t.merken);
        });
      });
      lijst.forEach(function (k) {
        var tw = 0;
        k.teksten.forEach(function (t) { if (t) tw = Math.max(tw, tekstbreedte(t)); });
        k.w = Math.max(14 + 14 * Math.sqrt(Math.max(k.duur, 0.25)), tw + 9) + k.vt;
        /* einde van een strofe midden in een maat: daar komt ook een streep */
        k.strofe = !!(k.merk && k.merk.strofe) && k !== lijst[lijst.length - 1];
        if (k.strofe) k.w += 12;
      });
      /* elk teken bij de kolom waarin zijn noot begint of klinkt */
      lijst.forEach(function (k, i) {
        var tot = i + 1 < lijst.length ? lijst[i + 1].q : Infinity;
        k.tekens = merken.filter(function (m) {
          return (m.q >= k.q - 1e-4 || i === 0) && m.q < tot - 1e-4;
        }).map(function (m) {
          var deel = isFinite(tot) ? (tot - k.q) : k.duur;
          return { hoog: m.hoog, lang: m.lang, deel: Math.max(0, Math.min(0.9, (m.q - k.q) / (deel || 1))) };
        });
      });
      return lijst;
    }

    /* Verdeel de maten over regels die in de breedte passen. */
    function verdeel(ruimte) {
      var alleRegels = [[]];
      var vol = 0;
      function nieuw() {
        alleRegels.push([]);
        vol = 0;
      }
      maten.forEach(function (maat, mi) {
        var kols = meet(mi);
        var voor = maat.herhaalBegin ? 18 : 6;
        var totaal = voor + 14 + kols.reduce(function (s, k) { return s + k.w; }, 0);
        if (vol + totaal > ruimte && vol > ruimte * 0.55) nieuw();
        var stuk = { mi: mi, kols: [], begin: true, eind: false };
        alleRegels[alleRegels.length - 1].push(stuk);
        vol += voor;
        kols.forEach(function (k, i) {
          if (vol + k.w + 14 > ruimte && stuk.kols.length) {
            nieuw();
            stuk = { mi: mi, kols: [], begin: false, eind: false };
            alleRegels[0 + alleRegels.length - 1].push(stuk);
          }
          stuk.kols.push(k);
          vol += k.w;
          if (i === kols.length - 1) stuk.eind = true;
        });
        if (!kols.length) stuk.eind = true;
        vol += 14;
      });
      return alleRegels;
    }

    function tekenAlles() {
      houder.textContent = "";
      noten = {};
      kolommen = {};
      regels = [];
      nuNoten = [];
      nuRegel = -1;
      var W = Math.max(280, houder.clientWidth - 4);
      breedteNu = W;
      var fifths = 0;
      var sleutels = balkStemmen.map(function (stemmen) {
        /* de sleutel van de laagste stem op de balk */
        var m = stemmen[stemmen.length - 1].maten[0];
        return (m && m.sleutel) || G_SLEUTEL;
      });
      if (maten[0] && maten[0].toonsoort !== null) fifths = maten[0].toonsoort;
      var kopbreedte = 34 + Math.abs(fifths) * 9;
      var verdeling = verdeel(W - kopbreedte - 8);
      var bogen = {}; /* "balk:stem" -> begin van een nog open boog */
      var slotNr = "";
      var wig = ""; /* open hairpin: "crescendo" of "diminuendo" */

      verdeling.forEach(function (regel, ri) {
        /* hoogte: ruimte voor hulplijnen en stokken */
        var bereik = balkStemmen.map(function () { return [0, 8]; });
        var woordregels = 0;
        regel.forEach(function (stuk) {
          if (stuk.begin) maten[stuk.mi].woorden.forEach(function (w) {
            woordregels = Math.max(woordregels, w.tekst.split("\n").length);
          });
          stuk.kols.forEach(function (k) {
            k.noten.forEach(function (d) {
              if (d.n.rust) return;
              var t = trede(d.n, sleutels[d.b]);
              bereik[d.b][0] = Math.min(bereik[d.b][0], t);
              bereik[d.b][1] = Math.max(bereik[d.b][1], t);
              /* ruimte onder de onderste balk voor orgelpunt en nadruktekens */
              if (d.b > 0 && (d.n.fermate || d.n.art.length))
                bereik[d.b][0] = Math.min(bereik[d.b][0], Math.min(t, 0) - 6);
            });
          });
        });
        var rijen = opties.tekstRegels(0).length || 1;
        var tekens = regel.some(function (s) { return maten[s.mi].segno || maten[s.mi].coda; });
        var sterktes = !!wig || regel.some(function (s) { return maten[s.mi].dyn.length || maten[s.mi].wiggen.length; });
        var keer = regel.some(function (s) { return maten[s.mi].herhaalEind > 2; });
        var top = 8 + (keer ? 28 : 0) + (sterktes ? 24 : 0) + (tekens ? 12 : 0) + woordregels * 15 + (slotNr || regel.some(function (s) { return maten[s.mi].slotStart; }) ? 16 : 0);
        var yy = top;
        var balken = bereik.map(function (br, b) {
          yy += Math.max(3, (br[1] - 8) / 2 + 3) * SS;
          var balk = { boven: yy, onder: yy + 4 * SS, sleutel: sleutels[b], laag: b > 0 };
          yy = balk.onder + Math.max(2, -br[0] / 2 + (b === 0 ? 1.5 : 3)) * SS;
          if (b === 0) {
            balk.tekst = yy + 12 + (opties.vsa ? 14 : 0);
            yy += rijen * TEKSTHOOG + (opties.vsa ? 24 : 0);
          }
          return balk;
        });
        var H = yy + 6;
        var svg = el("svg", { "class": "ob", width: W, height: H }, houder);
        var merk = el("rect", { "class": "ob-merk", rx: 4, y: balken[0].tekst - 16, height: rijen * TEKSTHOOG, width: 0 }, svg);
        var info = { svg: svg, merk: merk, kols: [] };
        regels.push(info);

        var kopEind = 6;
        balken.forEach(function (balk) {
          for (var i = 0; i <= 8; i += 2) lijn(svg, 2, y(balk, i), W - 4, y(balk, i));
          var x = sleutelTeken(svg, balk, 6);
          kopEind = Math.max(kopEind, toonsoortTekens(svg, fifths, balk, x));
        });
        var boven = balken[0].boven;
        var onder = balken[balken.length - 1].onder;
        lijn(svg, 2, boven, 2, onder);

        var natuurlijk = 0;
        var vast = 0;
        regel.forEach(function (stuk) {
          vast += (stuk.begin ? (maten[stuk.mi].herhaalBegin ? 18 : 6) : 0) + (stuk.eind ? 14 : 0);
          stuk.kols.forEach(function (k) { natuurlijk += k.w; });
        });
        var over = W - 6 - kopEind - 8 - vast;
        var rek = natuurlijk && (ri < verdeling.length - 1 || natuurlijk > over * 0.7)
          ? Math.min(1.8, over / natuurlijk) : 1;
        var x = kopEind + 8;

        /* sterktetekens en hairpins staan boven de bovenste balk */
        var wigVan = kopEind + 8;
        var wigY = boven - 25;
        function tekenWig(tot) {
          if (tot - wigVan < 8) return;
          var open = wig === "crescendo" ? [0, 6] : [6, 0];
          lijn(svg, wigVan, wigY - open[0], tot, wigY - open[1], 1.2);
          lijn(svg, wigVan, wigY + open[0], tot, wigY + open[1], 1.2);
        }

        regel.forEach(function (stuk) {
          var maat = maten[stuk.mi];
          var maatBegin = x;
          var wachtend = null; /* dyn en wiggen van deze maat, nog te tekenen */
          if (stuk.begin) {
            el("text", { x: x + (maat.slotStart ? 20 : 2), y: boven - 8, "class": "ob-nr" }, svg).textContent = maat.nr || stuk.mi + 1;
            if (maat.herhaalBegin) {
              maatstreep(svg, "heavy-light", x - 4, boven, onder);
              balken.forEach(function (b) {
                teken(svg, "repeatDot", x + 6, y(b, 3));
                teken(svg, "repeatDot", x + 6, y(b, 5));
              });
              x += 12;
            }
            x += 6;
            if (maat.segno) teken(svg, "segno", x, boven - 14);
            if (maat.coda) teken(svg, "coda", x, boven - 14);
            maat.woorden.forEach(function (w) {
              var rechts = maat.ds || maat.dc || maat.fine || maat.naarCoda;
              var tekst = el("text", { y: 12, "class": "ob-woorden", "text-anchor": rechts ? "end" : "start" }, svg);
              var tx = rechts ? Math.min(W - 6, x + stuk.kols.reduce(function (s, k) { return s + k.w * rek; }, 0)) : x;
              w.tekst.split("\n").forEach(function (r, i) {
                el("tspan", { x: tx, dy: i ? 15 : 0 }, tekst).textContent = r;
              });
            });
          }
          function sterkteTot(q, kx) {
            wachtend = wachtend || maat.wiggen.map(function (g) { return { q: g.q, type: g.type }; })
              .concat(maat.dyn.map(function (d) { return { q: d.q, naam: d.naam }; }))
              .filter(function (g) { return !stuk.kols.length || g.q >= stuk.kols[0].q - 1e-4 || stuk.begin; })
              .sort(function (a, b) { return a.q - b.q || (a.type === "stop" ? -1 : 1); });
            while (wachtend.length && wachtend[0].q <= q + 1e-4) {
              var g = wachtend.shift();
              if (g.naam) {
                el("text", { x: kx, y: wigY + 5, "class": "ob-dyn" }, svg).textContent = g.naam;
                wigVan = kx + 8 + g.naam.length * 9;
              } else if (g.type === "stop") {
                if (wig) tekenWig(kx - 3);
                wig = "";
              } else {
                wig = g.type;
                wigVan = Math.max(kx, wigVan);
              }
            }
          }
          stuk.kols.forEach(function (k) {
            var w = k.w * rek;
            sterkteTot(k.q, x + k.vt + 2);
            var nx = x + k.vt + (w - k.vt) / 2 - 5;
            var kol = { q: k.q, regel: ri, x: x, w: w, mi: stuk.mi };
            (kolommen[stuk.mi] = kolommen[stuk.mi] || []).push(kol);
            info.kols.push(kol);
            k.teksten.forEach(function (t, r) {
              if (!t) return;
              var ty = balken[0].tekst + r * TEKSTHOOG + (r && opties.vsa ? 10 : 0);
              el("text", { x: nx + 5, y: ty, "class": r ? "ob-tekst ob-translit" : "ob-tekst", "text-anchor": "middle" }, svg).textContent = t;
            });
            if (opties.vsa) k.tekens.forEach(function (m) {
              vsaTeken(svg, m.hoog, m.lang, nx + 5 + m.deel * w, balken[0].tekst);
            });
            /* adem en cesuur: na de noot, boven de balk */
            var adem = k.noten.some(function (d) { return d.n.art.indexOf("breath-mark") >= 0; });
            var cesuur = k.noten.some(function (d) { return d.n.art.indexOf("caesura") >= 0; });
            if (adem) el("text", { x: x + w - 6, y: boven - 4, "class": "ob-adem" }, svg).textContent = ",";
            if (cesuur) {
              lijn(svg, x + w - 10, boven + 4, x + w - 5, boven - 8, 1.6);
              lijn(svg, x + w - 6, boven + 4, x + w - 1, boven - 8, 1.6);
            }
            k.noten.forEach(function (d) {
              var stemmen = balkStemmen[d.b];
              var balk = balken[d.b];
              var groep = el("g", { "class": stemmen[d.s].mijn ? "ob-mijn" : "ob-ander" }, svg);
              var sleutel = stuk.mi + ":" + d.b + ":" + d.s;
              (noten[sleutel] = noten[sleutel] || []).push({ q: d.n.q, duur: d.n.duur, groep: groep });
              if (d.n.rust) return rust(groep, d.n, balk, nx);
              var op = stemmen.length > 1 ? d.s === 0 : null;
              /* een secunde tussen twee stemmen: de onderste een kop opzij */
              var opzij = d.s > 0 && k.noten.some(function (e) {
                return e !== d && e.b === d.b && !e.n.rust &&
                  Math.abs(trede(e.n, balk.sleutel) - trede(d.n, balk.sleutel)) === 1;
              });
              var punt = noot(groep, d.n, balk, nx + (opzij ? 10 : 0), op);
              var bs = d.b + ":" + d.s;
              ["bind", "boog"].forEach(function (soort) {
                var open = bogen[soort + bs];
                if (d.n[soort + "Eind"] && open) {
                  /* begon op de vorige regel: vanaf het begin van deze */
                  /* twee stemmen op een balk: boven gaat omhoog, onder omlaag */
                  var kant = stemmen.length > 1 ? (d.s === 0 ? -1 : 1) : punt.op ? 1 : -1;
                  /* in de kleur van de stem */
                  var bg = el("g", { "class": stemmen[d.s].mijn ? "ob-mijn" : "ob-ander" }, svg);
                  boog(bg, open.regel === ri ? open : { x: kopEind, y: punt.y }, punt, kant);
                  delete bogen[soort + bs];
                }
                if (d.n[soort + "Begin"]) bogen[soort + bs] = { x: punt.x, y: punt.y, op: punt.op, regel: ri };
              });
            });
            x += w;
            if (k.strofe) maatstreep(svg, "regular", x - 4, boven, onder);
          });
          /* 1e/2e slot */
          if (stuk.begin && maat.slotStart) slotNr = maat.slotStart;
          if (slotNr) {
            var hoog = boven - 26;
            var eind = x + (stuk.eind ? 10 : 0);
            var van = stuk.begin && maat.slotStart ? maatBegin : maatBegin - 6;
            lijn(svg, van, hoog, eind, hoog);
            if (stuk.begin && maat.slotStart) {
              lijn(svg, maatBegin, hoog, maatBegin, hoog + 12);
              el("text", { x: maatBegin + 4, y: hoog + 13, "class": "ob-octaaf" }, svg).textContent = slotNr + ".";
            }
            if (stuk.eind && maat.slotEind) {
              lijn(svg, eind, hoog, eind, hoog + 12);
              slotNr = "";
            }
          }
          if (stuk.eind) {
            sterkteTot(maat.duur, x);
            if (maat.herhaalEind > 2)
              el("text", { x: x + 2, y: boven - 24, "class": "ob-keer", "text-anchor": "end" }, svg).textContent = maat.herhaalEind + "\u00d7";
            x += 14;
            /* een herhaalteken heeft altijd een dunne en een dikke streep */
            var stijl = maat.herhaalEind ? "light-heavy" : maat.rechts || "regular";
            maatstreep(svg, stijl, Math.min(x - 4, W - 4), boven, onder);
            if (maat.herhaalEind) balken.forEach(function (b) {
              teken(svg, "repeatDot", Math.min(x - 4, W - 4) - 14, y(b, 3));
              teken(svg, "repeatDot", Math.min(x - 4, W - 4) - 14, y(b, 5));
            });
          }
        });
        if (wig) tekenWig(x - 4); /* loopt door op de volgende regel */

        svg.addEventListener("click", function (e) {
          var px = e.clientX - svg.getBoundingClientRect().left;
          var k = info.kols.filter(function (c) { return c.x <= px; }).pop() || info.kols[0];
          if (k && opties.tik) opties.tik(k.mi, k.q);
        });
      });
    }

    /* Licht op wat op plaats q (binnen maat mi) klinkt. */
    function toon(mi, q) {
      laatste = [mi, q];
      nuNoten.forEach(function (g) { g.classList.remove("ob-nu"); });
      nuNoten = [];
      Object.keys(noten).forEach(function (sleutel) {
        if (sleutel.split(":")[0] !== String(mi)) return;
        noten[sleutel].forEach(function (n) {
          if (n.q <= q + 1e-4 && q < n.q + n.duur - 1e-4) {
            n.groep.classList.add("ob-nu");
            nuNoten.push(n.groep);
          }
        });
      });
      var kols = kolommen[mi] || [];
      var k = kols.filter(function (c) { return c.q <= q + 1e-4; }).pop() || kols[0];
      if (!k) return;
      regels.forEach(function (r, i) { if (i !== k.regel) r.merk.setAttribute("width", 0); });
      regels[k.regel].merk.setAttribute("x", k.x);
      regels[k.regel].merk.setAttribute("width", k.w);
      if (k.regel !== nuRegel) {
        nuRegel = k.regel;
        /* een svg heeft geen offsetTop */
        var boven = regels[k.regel].svg.getBoundingClientRect().top - houder.getBoundingClientRect().top;
        houder.scrollTo({ top: houder.scrollTop + boven - 1, behavior: "smooth" });
      }
    }

    function herteken(alsBreedteAnders) {
      if (alsBreedteAnders && Math.abs(Math.max(280, houder.clientWidth - 4) - breedteNu) < 2) return;
      tekenAlles();
      tekenMerk();
      toon(laatste[0], laatste[1]);
    }

    tekenAlles();
    return { toon: toon, herteken: herteken, markeer: markeer, volg: function () { nuRegel = -1; } };
  }

  window.__oefenBalk = { maak: maak };
})();
