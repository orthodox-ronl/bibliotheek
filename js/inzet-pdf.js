/**
 * Inzetregel in de gedownloade blad-PDF laten meeschuiven met de toonhoogte.
 * De PDF merkt elke inzetregel met een verborgen annotatie (index_md_pdf.py);
 * hier wordt die regel in de browser overschreven. Zonder verschuiving, of
 * als er iets misgaat, blijft de PDF zoals gebouwd.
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

  /* regels: {id: nieuwe tekst}. Geeft de aangepaste PDF, of null. */
  function herschrijf(bytes, regels, fontBytes) {
    var P = window.PDFLib;
    var doc;
    var gevonden;
    return P.PDFDocument.load(bytes, { updateMetadata: false })
      .then(function (d) {
        doc = d;
        gevonden = plekken(doc, P).filter(function (plek) {
          return regels[plek.id];
        });
        if (!gevonden.length) return null;
        doc.registerFontkit(window.fontkit);
        return doc.embedFont(fontBytes, { subset: false }).then(function (font) {
          gevonden.forEach(function (plek) {
            /* Zelfde streepje als de PDF-bouw (en-dash). */
            var tekst = regels[plek.id].replace(/-/g, "–");
            var breed = font.widthOfTextAtSize(tekst, 9);
            plek.pagina.drawRectangle({
              x: plek.x - 1,
              y: plek.y - 2.6,
              width: Math.max(plek.b, breed) + 2,
              height: 11.4,
              color: P.rgb(1, 1, 1),
            });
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
    var inzet = window.__bibliotheekInzet;
    if (!inzet) return Promise.resolve(blob);
    return inzet
      .verschovenRegels()
      .then(function (regels) {
        if (!Object.keys(regels).length) return blob;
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
          "De inzetregel kon niet worden aangepast. Je krijgt de PDF met de tonen zoals genoteerd."
        );
        return blob;
      });
  }

  window.__bibliotheekInzetPdf = { pasAan: pasAan };
})();
