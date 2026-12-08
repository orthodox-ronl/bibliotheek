/**
 * Schermstand: noten (eigen muziekrenderer, alleen de noten), vsa-noten (eigen
 * muziekrenderer, noten met VSA) of svg (MuseScore- of VSA-SVG). Zonder keuze:
 * noten op bladen met data-eigen-standaard, anders svg. Een keuze geldt
 * sitebreed (localStorage), op catalogus én koormap; de gekozen knop in {}
 * heeft aria-pressed. «Standaard SVG» (blad zonder eigen standaard) wist de keuze.
 */
(function () {
  var STORAGE_KEY = "bibliotheek-schermstand";
  var STANDEN = ["svg", "noten", "vsa-noten"];

  /** Opgeslagen keuze, of "" als de bezoeker niets koos. */
  function readStand() {
    try {
      var v = (localStorage.getItem(STORAGE_KEY) || "").trim().toLowerCase();
      if (STANDEN.indexOf(v) >= 0) return v;
    } catch (e) {
      /* private mode / blocked */
    }
    return "";
  }

  function standVoor(root, keuze) {
    if (keuze) return keuze;
    return root && root.hasAttribute("data-eigen-standaard") ? "noten" : "svg";
  }

  function writeStand(stand) {
    try {
      if (stand) localStorage.setItem(STORAGE_KEY, stand);
      else localStorage.removeItem(STORAGE_KEY);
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
    var want = standVoor(root, stand);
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
      : panels[0].getAttribute("data-scherm") || "svg";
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
      var bundle = btn.closest(".score-bundle");
      var root = bundle && bundle.querySelector("[data-scherm-root]");
      var is = (btn.getAttribute("data-schermstand") || "") === standVoor(root, stand);
      btn.setAttribute("aria-pressed", is ? "true" : "false");
    });
  }

  function applyAll(stand) {
    document.querySelectorAll("[data-scherm-root]").forEach(function (root) {
      applyRoot(root, stand);
    });
    applyButtons(stand);
    document.dispatchEvent(new CustomEvent("bibliotheek:schermstand"));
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
    var bundle = btn.closest(".score-bundle");
    var eigen = bundle && bundle.querySelector("[data-scherm-root][data-eigen-standaard]");
    var keuze = stand === "svg" && !eigen ? "" : stand;
    writeStand(keuze);
    /* Noten en Noten + VSA zijn partituurtekeningen: zet alle stukken op deze
       pagina (een koormap heeft er meer; de schermstand geldt voor de hele pagina)
       op de weergave partituur, anders blijft de VSA-weergave de keuze overrulen. */
    if (stand !== "svg" && typeof window.__bibliotheekKiesWeergave === "function") {
      document.querySelectorAll("[data-scherm-root]").forEach(function (root) {
        window.__bibliotheekKiesWeergave(root, "partituur");
      });
    }
    applyAll(keuze);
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
