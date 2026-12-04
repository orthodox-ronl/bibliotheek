/**
 * Knop Inzetregel en de inzetregel in de gedownloade blad-PDF: weglaten (knop uit) of
 * laten meeschuiven met de toonhoogte. De PDF merkt elke inzetregel met een
 * verborgen annotatie (index_md_pdf.py); hier wordt die regel in de browser
 * afgedekt of overschreven. Anders, of als er iets misgaat, blijft de PDF
 * zoals gebouwd.
 * Contract: docs/specs/schermpartituur.md §2.5.
 */
(function () {
  var MERK = "bibinzet ";
  var BIEBS = [
    "https://cdn.jsdelivr.net/npm/pdf-lib@1.17.1/dist/pdf-lib.min.js",
    "https://cdn.jsdelivr.net/npm/@pdf-lib/fontkit@1.1.1/dist/fontkit.umd.min.js",
  ];
  var FONT = new URL("../fonts/inzet-dejavu.ttf", document.currentScript.src).href;
  var geladen = null;
  /* {paginapad: true|false}, alleen waar de keuze afwijkt van het blad. */
  var OPSLAG = "bibliotheek-inzetregel";

  function vink() {
    return document.querySelector("[data-inzetregel-keuze]");
  }

  function keuzes() {
    try {
      return JSON.parse(window.localStorage.getItem(OPSLAG)) || {};
    } catch (e) {
      return {};
    }
  }

  /* De knop Inzetregel toont de regel ook op het scherm (inzet.js). */
  function toonOpScherm() {
    var inzet = window.__bibliotheekInzet;
    if (inzet) inzet.werkRegelsBij();
  }

  function bindKeuze() {
    var vak = vink();
    if (!vak) return;
    var pad = window.location.pathname;
    var standaard = vak.getAttribute("data-standaard") !== "uit";
    var eigen = keuzes()[pad];
    vak.checked = typeof eigen === "boolean" ? eigen : standaard;
    toonOpScherm();
    vak.addEventListener("change", function () {
      var alle = keuzes();
      if (vak.checked === standaard) delete alle[pad];
      else alle[pad] = vak.checked;
      try {
        window.localStorage.setItem(OPSLAG, JSON.stringify(alle));
      } catch (e) {
        /* Zonder opslag geldt de keuze tot de pagina opnieuw geladen wordt. */
      }
      toonOpScherm();
    });
  }

  function script(src) {
    return new Promise(function (klaar, fout) {
      var s = document.createElement("script");
      s.src = src;
      s.onload = klaar;
      s.onerror = function () {
        s.remove();
        fout(new Error("niet geladen: " + src));
      };
      document.head.appendChild(s);
    });
  }

  function haal(url) {
    return fetch(url).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status + " " + url);
      return r.arrayBuffer();
    });
  }

  /* pdf-lib en het lettertype pas ophalen als er echt iets te wijzigen is. */
  function benodigd() {
    if (!geladen) {
      geladen = Promise.all(BIEBS.map(script).concat(haal(FONT))).then(function (uit) {
        return uit[uit.length - 1];
      });
      geladen.catch(function () {
        geladen = null;
      });
    }
    return geladen;
  }

  /* [{pagina, id, x, y, b}] uit de verborgen annotaties. */
  function plekken(doc, P) {
    var lijst = [];
    doc.getPages().forEach(function (pagina) {
      var annots = pagina.node.Annots();
      if (!annots) return;
      for (var i = 0; i < annots.size(); i++) {
        var annot = annots.lookup(i, P.PDFDict);
        var inhoud = annot.lookup(P.PDFName.of("Contents"));
        if (!inhoud || !inhoud.decodeText) continue;
        var tekst = inhoud.decodeText();
        if (tekst.indexOf(MERK) !== 0) continue;
        var plek = JSON.parse(tekst.slice(MERK.length));
        plek.pagina = pagina;
        lijst.push(plek);
      }
    });
    return lijst;
  }

  /* regels: {id: nieuwe tekst}, of null om elke inzetregel weg te laten.
     Geeft de aangepaste PDF, of null. */
  function herschrijf(bytes, regels, fontBytes) {
    var P = window.PDFLib;
    var doc;
    var gevonden;
    return P.PDFDocument.load(bytes, { updateMetadata: false })
      .then(function (d) {
        doc = d;
        gevonden = plekken(doc, P).filter(function (plek) {
          return !regels || regels[plek.id];
        });
        if (!gevonden.length) return null;
        function dek(plek, breed) {
          plek.pagina.drawRectangle({
            x: plek.x - 1,
            y: plek.y - 2.6,
            width: breed + 2,
            height: 11.4,
            color: P.rgb(1, 1, 1),
          });
        }
        if (!regels) {
          gevonden.forEach(function (plek) {
            dek(plek, plek.b);
          });
          return doc.save();
        }
        doc.registerFontkit(window.fontkit);
        return doc.embedFont(fontBytes, { subset: false }).then(function (font) {
          gevonden.forEach(function (plek) {
            var tekst = regels[plek.id];
            dek(plek, Math.max(plek.b, font.widthOfTextAtSize(tekst, 9)));
            plek.pagina.drawText(tekst, { x: plek.x, y: plek.y, size: 9, font: font });
          });
          return doc.save();
        });
      })
      .then(function (uit) {
        return uit ? new Blob([uit], { type: "application/pdf" }) : null;
      });
  }

  /* Altijd een PDF terug: de aangepaste, anders het origineel. */
  function pasAan(blob) {
    var vak = vink();
    var zonder = !!vak && !vak.checked;
    var inzet = window.__bibliotheekInzet;
    if (!zonder && !inzet) return Promise.resolve(blob);
    return Promise.resolve(zonder ? null : inzet.verschovenRegels())
      .then(function (regels) {
        if (regels && !Object.keys(regels).length) return blob;
        return Promise.all([blob.arrayBuffer(), benodigd()])
          .then(function (uit) {
            return herschrijf(uit[0], regels, uit[1]);
          })
          .then(function (nieuw) {
            return nieuw || blob;
          });
      })
      .catch(function (fout) {
        if (window.console) console.warn("Inzet in PDF:", fout);
        window.alert(
          zonder
            ? "De inzetregel kon niet worden weggelaten. Je krijgt de PDF met inzetregel."
            : "De inzetregel kon niet worden aangepast. Je krijgt de PDF met de tonen zoals genoteerd."
        );
        return blob;
      });
  }

  bindKeuze();
  window.__bibliotheekInzetPdf = { pasAan: pasAan };
})();
