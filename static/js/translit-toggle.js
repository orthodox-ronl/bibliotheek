(function () {
  /* Livereload kan dit script opnieuw injecteren; voorkom dubbele handlers. */
  if (window.__bibliotheekTranslitBound) return;
  window.__bibliotheekTranslitBound = true;

  var STORAGE_KEY = "bibliotheek-translit";
  var STORAGE_MODUS = "bibliotheek-translit-modus";

  function flagsFromModus(modus) {
    var m = (modus || "").toLowerCase();
    if (m === "beide") return { latn: true, cyrl: true };
    if (m === "cyrl") return { latn: false, cyrl: true };
    if (m === "latn") return { latn: true, cyrl: false };
    return { latn: false, cyrl: false };
  }

  function modusFromFlags(latn, cyrl) {
    if (latn && cyrl) return "beide";
    if (cyrl) return "cyrl";
    if (latn) return "latn";
    return "uit";
  }

  function readStoredFlags() {
    try {
      var storedModus = (window.localStorage.getItem(STORAGE_MODUS) || "").toLowerCase();
      /* Eerder bewaarde keuze met de oude namen (nls = latn, ksl = cyrl). */
      storedModus = { nls: "latn", ksl: "cyrl" }[storedModus] || storedModus;
      var storedAan = window.localStorage.getItem(STORAGE_KEY);
      if (storedModus === "beide" || storedModus === "latn" || storedModus === "cyrl") {
        var flags = flagsFromModus(storedModus);
        /* Oude combo: modus latn + power uit → beide knoppen uit. */
        if (storedAan === "uit") return { latn: false, cyrl: false };
        if (storedAan === "aan" || storedAan === null) return flags;
        return flags;
      }
      if (storedModus === "uit") return { latn: false, cyrl: false };
      /* Legacy: alleen power-key, default modus was latn. */
      if (storedAan === "aan") return { latn: true, cyrl: false };
    } catch (e) {
      /* private mode */
    }
    return { latn: false, cyrl: false };
  }

  function writeStoredFlags(latn, cyrl) {
    var modus = modusFromFlags(latn, cyrl);
    try {
      window.localStorage.setItem(STORAGE_MODUS, modus);
      window.localStorage.setItem(STORAGE_KEY, latn || cyrl ? "aan" : "uit");
    } catch (e) {
      /* private mode / quota */
    }
  }

  /**
   * Welke richtingen heeft deze pagina (pagina-acties.html)? null = pagina
   * zonder knoppen, dan geldt de bewaarde keuze onveranderd.
   */
  function beschikbaar() {
    var box = document.querySelector("[data-translit-beschikbaar]");
    if (!box) return null;
    var lijst = (box.getAttribute("data-translit-beschikbaar") || "").split(/\s+/);
    return { latn: lijst.indexOf("latn") >= 0, cyrl: lijst.indexOf("cyrl") >= 0 };
  }

  /* Wat op deze pagina niet kan, staat hier uit (de bewaarde keuze blijft). */
  function masker(flags) {
    var kan = beschikbaar();
    if (!kan) return flags;
    return { latn: !!(flags.latn && kan.latn), cyrl: !!(flags.cyrl && kan.cyrl) };
  }

  function setHidden(el, hidden) {
    if (!el) return;
    if (hidden) el.setAttribute("hidden", "");
    else el.removeAttribute("hidden");
  }

  function applyTranslitViews(aan, modus) {
    document.querySelectorAll("[data-translit-view]").forEach(function (el) {
      var view = el.getAttribute("data-translit-view");
      if (view === "uit") {
        setHidden(el, aan);
        return;
      }
      if (view === "aan") {
        var forModus = (el.getAttribute("data-translit-for-modus") || "").toLowerCase();
        if (!forModus) forModus = "latn";
        setHidden(el, !(aan && forModus === modus));
        return;
      }
      setHidden(el, true);
    });
  }

  function safeDownloadName(name, fallback) {
    var n = (name || fallback || "blad.pdf").replace(/[\\/:*?"<>|]+/g, "-").trim();
    if (!/\.pdf$/i.test(n)) n += ".pdf";
    return n;
  }

  /**
   * Download-URL's voor de schermstand van de pagina (VSA, Noten, Noten + VSA);
   * null = de standaard-PDF (elk stuk zoals het opent). Zie pagina-acties.html.
   */
  function weergaveUrls(a) {
    var stand =
      typeof window.__bibliotheekSchermstand === "function"
        ? window.__bibliotheekSchermstand()
        : "";
    if (!stand) return null;
    try {
      return JSON.parse(a.getAttribute("data-stand-pdfs") || "{}")[stand] || null;
    } catch (e) {
      return null; /* kapot attribuut: val terug op de standaard */
    }
  }

  function pdfCandidates(a, aan, modus) {
    var andere = weergaveUrls(a);
    function url(stand) {
      /* Bij een andere keuze nooit terugvallen op de standaard-PDF. */
      if (andere) return andere[stand] || "";
      return a.getAttribute("data-pdf-" + stand) || "";
    }
    var uit = {
      href: url("uit"),
      name: a.getAttribute("data-pdf-name-uit") || "blad.pdf",
    };
    var latn = {
      href: url("latn"),
      name: a.getAttribute("data-pdf-name-latn") || uit.name,
    };
    var cyrl = {
      href: url("cyrl"),
      name: a.getAttribute("data-pdf-name-cyrl") || uit.name,
    };
    var beide = {
      href: url("beide"),
      name: a.getAttribute("data-pdf-name-beide") || "blad (translit beide).pdf",
    };
    var list = [];
    if (aan && modus === "cyrl") {
      if (cyrl.href) list.push(cyrl);
      if (uit.href) list.push(uit);
    } else if (aan && modus === "beide") {
      if (beide.href) list.push(beide);
      /* Geen gecombineerde PDF (404 op oude server): los latn + cyrl. */
      if (latn.href) list.push(latn);
      if (cyrl.href) list.push(cyrl);
      if (uit.href) list.push(uit);
    } else if (aan) {
      if (latn.href) list.push(latn);
      if (uit.href) list.push(uit);
    } else if (uit.href) {
      list.push(uit);
    }
    return list;
  }

  function triggerBlobDownload(blob, filename) {
    var url = URL.createObjectURL(blob);
    var tmp = document.createElement("a");
    tmp.href = url;
    tmp.download = safeDownloadName(filename, "blad.pdf");
    tmp.rel = "noopener";
    document.body.appendChild(tmp);
    tmp.click();
    tmp.remove();
    setTimeout(function () {
      URL.revokeObjectURL(url);
    }, 2000);
  }

  /* Eerst de inzetregel laten volgen (js/inzet-pdf.js), dan opslaan. */
  function bewaarPdf(blob, naam) {
    var inzet = window.__bibliotheekInzetPdf;
    return Promise.resolve(inzet ? inzet.pasAan(blob) : blob).then(function (uit) {
      triggerBlobDownload(uit, naam);
    });
  }

  function fetchPdf(href) {
    return fetch(href, { method: "GET", credentials: "same-origin" }).then(
      function (res) {
        if (!res.ok) throw new Error("pdf-http-" + res.status);
        return res.blob();
      }
    );
  }

  function delay(ms) {
    return new Promise(function (resolve) {
      setTimeout(resolve, ms);
    });
  }

  /**
   * Probeer kandidaten tot er een PDF binnenkomt.
   * Bij modus beide: eerst gecombineerde PDF; bij 404 alle losse
   * translit-PDF’s (latn én cyrl) achter elkaar.
   */
  function downloadPdfCandidates(cands, modus) {
    if (!cands.length) return Promise.resolve(false);

    var combined = [];
    var loose = [];
    cands.forEach(function (c) {
      if (!c || !c.href) return;
      if (/translit-beide\.pdf/i.test(c.href)) combined.push(c);
      else loose.push(c);
    });

    function tryOneOf(list, i) {
      if (i >= list.length) return Promise.resolve(false);
      return fetchPdf(list[i].href)
        .then(function (blob) {
          return bewaarPdf(blob, list[i].name).then(function () {
            return true;
          });
        })
        .catch(function () {
          return tryOneOf(list, i + 1);
        });
    }

    function downloadAllLoose(list, i, any) {
      if (i >= list.length) return Promise.resolve(!!any);
      /* Alleen translit-varianten als «los»; geen kale PDF erbij als
         er al een translit gelukt is — die staat als laatste fallback. */
      return fetchPdf(list[i].href)
        .then(function (blob) {
          return bewaarPdf(blob, list[i].name)
            .then(function () {
              return delay(350);
            })
            .then(function () {
              return downloadAllLoose(list, i + 1, true);
            });
        })
        .catch(function () {
          return downloadAllLoose(list, i + 1, any);
        });
    }

    if (modus === "beide") {
      return tryOneOf(combined, 0).then(function (ok) {
        if (ok) return true;
        var translits = loose.filter(function (c) {
          return /translit-(latn|cyrl)\.pdf/i.test(c.href);
        });
        var plain = loose.filter(function (c) {
          return !/translit-(latn|cyrl)\.pdf/i.test(c.href);
        });
        return downloadAllLoose(translits, 0, false).then(function (got) {
          if (got) return true;
          return tryOneOf(plain, 0);
        });
      });
    }

    return tryOneOf(cands, 0);
  }
  function applyPaginaPdfDownload(aan, modus) {
    document.querySelectorAll("[data-pagina-pdf-download]").forEach(function (a) {
      var cands = pdfCandidates(a, aan, modus);
      a.__pdfCandidates = cands;
      a.__pdfModus = aan ? modus : "uit";
      var href = cands.length ? cands[0].href : "";
      var name = cands.length ? cands[0].name : "";
      if (href) {
        a.setAttribute("href", href);
        a.removeAttribute("hidden");
      } else {
        a.setAttribute("hidden", "");
      }
      if (name) a.setAttribute("download", safeDownloadName(name, "blad.pdf"));
      var title = "Pagina als PDF downloaden";
      if (aan && modus === "cyrl") {
        title = "PDF met transliteratie in Cyrillisch schrift downloaden";
      } else if (aan && modus === "beide") {
        title = "PDF met beide transliteraties downloaden";
      } else if (aan) {
        title = "PDF met transliteratie in Latijns schrift downloaden";
      }
      a.setAttribute("title", title);
      a.setAttribute("aria-label", title);
    });
  }

  function bindPdfDownloadClicks() {
    document.querySelectorAll("[data-pagina-pdf-download]").forEach(function (a) {
      if (a.__pdfDownloadBound) return;
      a.__pdfDownloadBound = true;
      a.addEventListener("click", function (ev) {
        var cands = a.__pdfCandidates;
        if (!cands || !cands.length) return;
        ev.preventDefault();
        ev.stopPropagation();
        downloadPdfCandidates(cands, a.__pdfModus || "uit").then(function (ok) {
          if (!ok && cands[0] && cands[0].href) {
            /* Laatste redmiddel: gewone navigatie. */
            window.location.href = cands[0].href;
          }
        });
      });
    });
  }

  /** Oefenen (Coria): gewone MXL of …translit.mxl, zelfde stand als de knoppen. */
  function applyCoriaOefenen(aan) {
    document.querySelectorAll("[data-coria-uit]").forEach(function (a) {
      var href = a.getAttribute("data-coria-uit") || "";
      if (aan) {
        href = a.getAttribute("data-coria-translit") || href;
      }
      if (href) a.setAttribute("href", href);
    });
  }

  function applyState(latn, cyrl) {
    var flags = masker({ latn: !!latn, cyrl: !!cyrl });
    latn = flags.latn;
    cyrl = flags.cyrl;
    var aan = latn || cyrl;
    var modus = modusFromFlags(latn, cyrl);
    var root = document.documentElement;
    root.dataset.translit = aan ? "aan" : "uit";
    root.dataset.translitModus = modus;
    root.classList.toggle("translit-aan", aan);
    root.classList.toggle("translit-uit", !aan);
    root.classList.toggle("translit-modus-latn", modus === "latn");
    root.classList.toggle("translit-modus-cyrl", modus === "cyrl");
    root.classList.toggle("translit-modus-beide", modus === "beide");

    document.querySelectorAll("[data-translit-controls]").forEach(function (box) {
      box.dataset.translitOn = aan ? "true" : "false";
      box.dataset.translitModus = modus;
    });

    document.querySelectorAll("[data-translit-modus]").forEach(function (input) {
      var val = (input.getAttribute("data-translit-modus") || input.value || "").toLowerCase();
      input.checked = val === "latn" ? latn : val === "cyrl" ? cyrl : false;
    });

    applyTranslitViews(aan, modus === "uit" ? "latn" : modus);
    applyPaginaPdfDownload(aan, modus === "uit" ? "latn" : modus);
    applyCoriaOefenen(aan);

    window.dispatchEvent(
      new CustomEvent("bibliotheek:translit", {
        detail: { aan: aan, modus: modus, latn: latn, cyrl: cyrl },
      })
    );
  }

  function flagsFromDom() {
    var latn = false;
    var cyrl = false;
    document.querySelectorAll("[data-translit-modus]").forEach(function (input) {
      var val = (input.getAttribute("data-translit-modus") || input.value || "").toLowerCase();
      if (val === "latn") latn = !!input.checked;
      if (val === "cyrl") cyrl = !!input.checked;
    });
    return { latn: latn, cyrl: cyrl };
  }

  function bindControls() {
    document.querySelectorAll("[data-translit-modus]").forEach(function (input) {
      if (input.__translitModusBound) return;
      input.__translitModusBound = true;
      input.addEventListener("change", function () {
        var flags = flagsFromDom();
        /* Een doorgestreepte richting niet als "uit" bewaren. */
        var kan = beschikbaar();
        var bewaard = readStoredFlags();
        if (kan && !kan.latn) flags.latn = bewaard.latn;
        if (kan && !kan.cyrl) flags.cyrl = bewaard.cyrl;
        applyState(flags.latn, flags.cyrl);
        writeStoredFlags(flags.latn, flags.cyrl);
      });
    });
  }

  /* Doorgestreepte knop: op een aanraakscherm is er geen hover, dus de
     uitleg gaat open met een tik en dicht met een tik ernaast of Escape. */
  function sluitUitleg(behalve) {
    document.querySelectorAll(".site-chrome-tip.tip-open").forEach(function (tip) {
      if (tip !== behalve) tip.classList.remove("tip-open");
    });
  }
  document.addEventListener("click", function (ev) {
    var knop = ev.target.closest("[data-translit-nvt]");
    var tip = knop ? knop.closest(".site-chrome-tip") : null;
    sluitUitleg(tip);
    if (!tip) return;
    tip.classList.remove("tip-weg");
    tip.classList.add("tip-open");
    /* site-nav.js zet de uitleg op zijn plek bij focusin. */
    tip.dispatchEvent(new Event("focusin"));
  });
  document.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape") sluitUitleg(null);
  });

  /* Schermstand ({}-menu): download volgt de keuze. */
  function volgKeuze() {
    var flags = flagsFromDom();
    var stored = document.querySelector("[data-translit-modus]") ? flags : masker(readStoredFlags());
    var modus = modusFromFlags(stored.latn, stored.cyrl);
    applyPaginaPdfDownload(!!(stored.latn || stored.cyrl), modus === "uit" ? "latn" : modus);
  }
  document.addEventListener("bibliotheek:schermstand", volgKeuze);

  var initial = readStoredFlags();
  applyState(initial.latn, initial.cyrl);
  bindControls();
  bindPdfDownloadClicks();

  document.addEventListener("DOMContentLoaded", function () {
    var again = readStoredFlags();
    applyState(again.latn, again.cyrl);
    bindControls();
    bindPdfDownloadClicks();
  });
})();
