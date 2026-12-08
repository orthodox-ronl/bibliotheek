/**
 * Schermstand: svg (standaard), noten (eigen muziekrenderer, alleen de noten) of
 * vsa-noten (eigen muziekrenderer, noten met VSA). Default: svg. Sitebreed via
 * localStorage — geldt op catalogus én koormap. De drie keuzeknoppen staan
 * alleen in {} op catalogus-bladen; de gekozen knop heeft aria-pressed.
 */
(function () {
  var STORAGE_KEY = "bibliotheek-schermstand";
  var DEFAULT_STAND = "svg";
  var STANDEN = ["svg", "noten", "vsa-noten"];

  function readStand() {
    try {
      var v = (localStorage.getItem(STORAGE_KEY) || "").trim().toLowerCase();
      if (STANDEN.indexOf(v) >= 0) return v;
    } catch (e) {
      /* private mode / blocked */
    }
    return DEFAULT_STAND;
  }

  function writeStand(stand) {
    try {
      localStorage.setItem(STORAGE_KEY, stand);
    } catch (e) {
      /* ignore */
    }
  }

  function setHidden(el, hidden) {
    if (!el) return;
    if (hidden) el.setAttribute("hidden", "");
    else el.removeAttribute("hidden");
  }

  function applyRoot(root, stand) {
    if (!root) return;
    var panels = root.querySelectorAll("[data-scherm]");
    if (!panels.length) return;
    var scorebron = (root.getAttribute("data-scorebron-active") || "").toLowerCase();
    /* De eigen muziekrenderer tekent alleen partituren: bij weergave vsa blijft SVG. */
    var want = stand;
    if (
      root.hasAttribute("data-scorebron-dual") &&
      scorebron === "vsa"
    ) {
      want = "svg";
    }
    var hasStand = false;
    panels.forEach(function (panel) {
      var kind = (panel.getAttribute("data-scherm") || "").toLowerCase();
      if (kind === want) hasStand = true;
    });
    var effective = hasStand
      ? want
      : panels[0].getAttribute("data-scherm") || DEFAULT_STAND;
    panels.forEach(function (panel) {
      var kind = (panel.getAttribute("data-scherm") || "").toLowerCase();
      var show = kind === effective;
      setHidden(panel, !show);
      if (show) {
        try {
          document.dispatchEvent(
            new CustomEvent("vsa:schermstand", { detail: { root: panel, stand: effective } })
          );
        } catch (e) {
          /* oudere browsers */
        }
      }
    });
  }

  function applyButtons(stand) {
    document.querySelectorAll("[data-schermstand-switch]").forEach(function (btn) {
      var is = (btn.getAttribute("data-schermstand") || "") === stand;
      btn.setAttribute("aria-pressed", is ? "true" : "false");
    });
  }

  function applyAll(stand) {
    document.querySelectorAll("[data-scherm-root]").forEach(function (root) {
      applyRoot(root, stand);
    });
    applyButtons(stand);
  }

  /** Toon stand zonder localStorage te wijzigen (tests / externe callers). */
  function applyTemporary(stand) {
    if (STANDEN.indexOf(stand) < 0) return;
    applyAll(stand);
  }

  /** Herstel de opgeslagen (of default) schermstand. */
  function applyStored() {
    applyAll(readStand());
  }

  function onClick(event) {
    var btn = event.target.closest("[data-schermstand-switch]");
    if (!btn) return;
    event.preventDefault();
    var stand = (btn.getAttribute("data-schermstand") || "").toLowerCase();
    if (STANDEN.indexOf(stand) < 0) return;
    writeStand(stand);
    /* Noten en Noten + VSA zijn partituurtekeningen: zet alle stukken op deze
       pagina (een koormap heeft er meer; de schermstand geldt voor de hele pagina)
       op de weergave partituur, anders blijft de VSA-weergave de keuze overrulen. */
    if (stand !== "svg" && typeof window.__bibliotheekKiesWeergave === "function") {
      document.querySelectorAll("[data-scherm-root]").forEach(function (root) {
        window.__bibliotheekKiesWeergave(root, "partituur");
      });
    }
    applyAll(stand);
    var tip = btn.closest("details.score-bron-tip");
    if (tip) tip.open = false;
  }

  function init() {
    document.addEventListener("click", onClick);
    window.addEventListener("storage", function (ev) {
      if (ev.key !== STORAGE_KEY) return;
      applyStored();
    });
    applyStored();
  }

  window.__bibliotheekApplySchermstand = applyStored;
  window.__bibliotheekApplySchermstandTemporary = applyTemporary;

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
