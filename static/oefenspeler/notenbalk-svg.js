/* Notenbalk van de oefenspeler uit de SVG van de eigen muziekrenderer (VSA-tooling),
 * dezelfde tekening als op de site ({}-menu: Noten, Noten + VSA).
 *
 *   __oefenBalkSvg.maak(element, opties) -> Promise<balk>
 *   balk = { toon(maat, q), herteken(alsBreedteAnders), markeer([maat, q]|null), volg() }
 *
 * Zelfde balk-interface als notenbalk.js. De belofte wordt verworpen als er geen
 * plaatje is (eigen bestand, 404, andere indeling): de speler tekent dan zelf.
 *
 * Opties:
 *   basis    adres tot en met ".eigen-" (bijv. ../scherm/catalogus/x/stuk.mscz.eigen-)
 *   ingebed  {adres: svg-tekst} i.p.v. ophalen (alleen de proefpagina)
 *   oefen    true: probeer eerst het plaatje met een noot per lettergreep (.oefen.svg);
 *            de site zelf vouwt een recite samen tot een brevis (S8), de speler niet
 *   vsa      Noten + VSA (anders alleen noten)
 *   translit "latn", "cyrl", "beide" of "" (zonder: het gewone plaatje)
 *   letters  stemletters van het stuk, in de volgorde van de partijen
 *   eigen    letter van de eigen stem
 *   mijn     true: alleen de eigen stem tonen
 *   tik(mi, q)  tik op een noot; wisMerk() tik op het vlaggetje
 *
 * Koppeling noot <-> speler: <g class="note" data-voice data-measure data-q data-dq>:
 * stemletter, maat (1-gebaseerd) en begin en duur in kwartnoten binnen de maat.
 */
(function () {
  "use strict";

  var NS = "http://www.w3.org/2000/svg";
  var MIN_BREEDTE = 720; /* smaller wordt het onleesbaar: dan schuift de balk zijwaarts */
  var EPS = 1e-4;

  function kandidaten(o) {
    var stappen = { beide: ["beide", "latn", "cyrl", ""], latn: ["latn", ""], cyrl: ["cyrl", ""] }[o.translit || ""] || [""];
    var beeld = o.vsa ? "vsa-notes" : "notes";
    var lijst = [];
    stappen.forEach(function (t) {
      var stam = o.basis + beeld + (t ? ".translit-" + t : "");
      if (o.oefen) lijst.push(stam + ".oefen.svg");
      lijst.push(stam + ".svg");
    });
    return lijst;
  }

  function haal(lijst, ingebed) {
    if (!lijst.length) return Promise.reject(new Error("geen plaatje"));
    if (ingebed) {
      /* proefpagina zonder server: de plaatjes zitten in de pagina zelf */
      var tekst = ingebed[lijst[0]];
      return tekst ? Promise.resolve(tekst) : haal(lijst.slice(1), ingebed);
    }
    return fetch(lijst[0]).then(
      function (a) {
        if (!a.ok) return haal(lijst.slice(1), null);
        return a.text();
      },
      function () { return haal(lijst.slice(1), null); }
    );
  }

  function nummer(el, naam) { return parseFloat(el.getAttribute(naam)); }

  /* Zingt de eigen stem dezelfde toon als een andere op dezelfde balk (B en B2), dan is
     er maar een kop, bij de andere stem. Die koppen horen dus ook bij de eigen stem. */
  function gedeeldeKoppen(noten, eigen) {
    var uit = [];
    noten.forEach(function (n) {
      if (n.stem !== eigen || !n.g.hasAttribute("data-shared-head")) return;
      noten.forEach(function (a) {
        if (
          a !== n && a.systeem === n.systeem && a.maat === n.maat && !a.g.hasAttribute("data-shared-head") &&
          Math.abs(a.q - n.q) < EPS && Math.abs(a.cx - n.cx) < 0.6 && Math.abs(a.cy - n.cy) < 0.6
        )
          uit.push(a.g);
      });
    });
    return uit;
  }

  function maak(houder, o) {
    return haal(kandidaten(o), o.ingebed).then(function (tekst) {
      var doc = new DOMParser().parseFromString(tekst, "image/svg+xml");
      var bron = doc.documentElement;
      if (!bron || bron.nodeName !== "svg" || doc.getElementsByTagName("parsererror").length) throw new Error("geen svg");
      var noten = Array.prototype.slice.call(bron.querySelectorAll("g.note[data-voice][data-measure][data-q]"));
      if (!noten.length) throw new Error("plaatje zonder tijdgegevens");
      var svg = document.importNode(bron, true);
      svg.classList.add("obs");
      svg.removeAttribute("width");
      svg.removeAttribute("height");
      houder.textContent = "";
      houder.appendChild(svg);

      /* per stem en maat: de noten, voor het opzoeken van wat nu klinkt */
      var perMaat = {}; /* "S:3" -> [{g, q, dq, cx}] */
      var alle = [];
      Array.prototype.forEach.call(svg.querySelectorAll("g.note[data-voice][data-measure][data-q]"), function (g) {
        var n = {
          g: g,
          stem: g.getAttribute("data-voice"),
          maat: parseInt(g.getAttribute("data-measure"), 10),
          q: nummer(g, "data-q"),
          dq: nummer(g, "data-dq") || 0,
          cx: nummer(g, "data-cx"),
          cy: nummer(g, "data-cy"),
          systeem: g.closest("g.system"),
          mee: null,
        };
        g.classList.add(n.stem === o.eigen ? "ob-mijn" : "ob-ander");
        var sleutel = n.stem + ":" + n.maat;
        (perMaat[sleutel] = perMaat[sleutel] || []).push(n);
        alle.push(n);
      });

      var koppen = gedeeldeKoppen(alle, o.eigen);
      koppen.forEach(function (g) {
        g.classList.remove("ob-ander");
        g.classList.add("ob-mijn");
      });

      /* Alleen mijn stem: de andere stemmen verdwijnen uit het plaatje. */
      if (o.mijn)
        Array.prototype.forEach.call(svg.querySelectorAll("[data-voice]"), function (el) {
          if (el.getAttribute("data-voice") !== o.eigen && koppen.indexOf(el) < 0) el.style.display = "none";
        });

      /* Alles wat bij een noot hoort en meekleurt: tekst onder de noot en de stok. */
      function metDeNoot(n) {
        if (n.mee) return n.mee;
        var ouder = n.systeem || svg;
        var mee = [];
        Array.prototype.forEach.call(ouder.querySelectorAll("text.lyric"), function (t) {
          if (Math.abs(nummer(t, "x") - n.cx) < 0.6) mee.push(t);
        });
        Array.prototype.forEach.call(ouder.querySelectorAll('line.stem[data-voice="' + n.stem + '"]'), function (l) {
          var x = nummer(l, "x1");
          var y1 = nummer(l, "y1");
          var y2 = nummer(l, "y2");
          if (Math.abs(x - n.cx) < 8 && n.cy >= Math.min(y1, y2) - 6 && n.cy <= Math.max(y1, y2) + 6) mee.push(l);
        });
        n.mee = mee;
        return mee;
      }

      var aan = []; /* nu verlichte elementen */
      var laatste = [0, 0];
      var nuSysteem = null;
      var merkPlek = null;
      var vlag = null;

      function wis() {
        aan.forEach(function (el) { el.classList.remove("ob-nu"); });
        aan = [];
      }

      function zoek(mi, q, alleStemmen) {
        var gevonden = [];
        Object.keys(perMaat).forEach(function (sleutel) {
          var d = sleutel.split(":");
          if (parseInt(d[1], 10) !== mi + 1) return;
          if (!alleStemmen && d[0] !== o.eigen) return;
          perMaat[sleutel].forEach(function (n) {
            if (n.q <= q + EPS && q < n.q + n.dq - EPS) gevonden.push(n);
          });
        });
        return gevonden;
      }

      function toon(mi, q) {
        laatste = [mi, q];
        wis();
        var nu = zoek(mi, q, true);
        nu.forEach(function (n) {
          [n.g].concat(metDeNoot(n)).forEach(function (el) {
            el.classList.add("ob-nu");
            aan.push(el);
          });
        });
        var eerste = nu.filter(function (n) { return n.stem === o.eigen; })[0] || nu[0];
        if (!eerste || !eerste.systeem) return;
        if (eerste.systeem !== nuSysteem) {
          nuSysteem = eerste.systeem;
          var boven = nuSysteem.getBoundingClientRect().top - houder.getBoundingClientRect().top;
          houder.scrollTo({ top: houder.scrollTop + boven - 4, behavior: "smooth" });
        }
      }

      function verplaatsing(systeem) {
        var m = /translate\(\s*([-\d.]+)[ ,]+([-\d.]+)/.exec(systeem.getAttribute("transform") || "");
        return m ? [parseFloat(m[1]), parseFloat(m[2])] : [0, 0];
      }

      function tekenMerk() {
        if (vlag) vlag.remove();
        vlag = null;
        if (!merkPlek) return;
        var kandidaat = null;
        [o.eigen, null].some(function (stem) {
          var op = alle.filter(function (n) {
            return n.maat === merkPlek[0] + 1 && (!stem || n.stem === stem) && n.q <= merkPlek[1] + EPS;
          });
          op.sort(function (a, b) { return b.q - a.q; });
          kandidaat = op[0] || null;
          return !!kandidaat;
        });
        if (!kandidaat) {
          kandidaat = alle.filter(function (n) { return n.maat === merkPlek[0] + 1; })[0];
        }
        if (!kandidaat || !kandidaat.systeem) return;
        var s = kandidaat.systeem;
        var t = verplaatsing(s);
        var boven = parseFloat(s.getAttribute("data-top")) - t[1];
        var onder = parseFloat(s.getAttribute("data-bottom")) - t[1];
        var x = kandidaat.cx - 6;
        vlag = document.createElementNS(NS, "g");
        vlag.setAttribute("class", "ob-vlag");
        var titel = document.createElementNS(NS, "title");
        titel.textContent = "Markering wissen";
        vlag.appendChild(titel);
        var lijn = document.createElementNS(NS, "line");
        lijn.setAttribute("x1", x);
        lijn.setAttribute("x2", x);
        lijn.setAttribute("y1", boven);
        lijn.setAttribute("y2", onder);
        vlag.appendChild(lijn);
        var wimpel = document.createElementNS(NS, "path");
        wimpel.setAttribute("d", "M" + x + " " + boven + " l22 9 l-22 9 z");
        vlag.appendChild(wimpel);
        var raak = document.createElementNS(NS, "rect");
        raak.setAttribute("x", x - 10);
        raak.setAttribute("y", boven);
        raak.setAttribute("width", 40);
        raak.setAttribute("height", 28);
        raak.setAttribute("class", "ob-raak");
        vlag.appendChild(raak);
        vlag.addEventListener("click", function (e) {
          e.stopPropagation();
          if (o.wisMerk) o.wisMerk();
        });
        s.appendChild(vlag);
      }

      function markeer(plek) {
        merkPlek = plek;
        tekenMerk();
      }

      /* Tik op een noot (of de tekst eronder): daar verder spelen. */
      svg.addEventListener("click", function (e) {
        if (!o.tik) return;
        var el = e.target.closest ? e.target.closest("g.note, text.lyric") : null;
        if (!el) return;
        var n = null;
        if (el.matches("g.note")) {
          n = alle.filter(function (x) { return x.g === el; })[0];
        } else {
          var s = el.closest("g.system");
          var x = nummer(el, "x");
          n = alle.filter(function (c) {
            return c.systeem === s && Math.abs(c.cx - x) < 0.6 && (c.stem === o.eigen || !o.mijn);
          }).sort(function (a, b) { return (b.stem === o.eigen) - (a.stem === o.eigen); })[0];
        }
        if (n) o.tik(n.maat - 1, n.q);
      });

      function pasBreedte() {
        var b = Math.max(MIN_BREEDTE, houder.clientWidth - 4);
        svg.style.width = b + "px";
        svg.style.height = "auto";
        return b;
      }
      var breedteNu = pasBreedte();

      function herteken(alsBreedteAnders) {
        var b = Math.max(MIN_BREEDTE, houder.clientWidth - 4);
        if (alsBreedteAnders && Math.abs(b - breedteNu) < 2) return;
        breedteNu = pasBreedte();
        nuSysteem = null;
        toon(laatste[0], laatste[1]);
      }

      return { toon: toon, herteken: herteken, markeer: markeer, volg: function () { nuSysteem = null; } };
    });
  }

  window.__oefenBalkSvg = { maak: maak, kandidaten: kandidaten, gedeeldeKoppen: gedeeldeKoppen };
})();
