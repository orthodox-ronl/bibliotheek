/**
 * Schermstand: svg (standaard), noten (eigen muziekrenderer, alleen de noten) of
 * vsa-noten (eigen muziekrenderer, noten met VSA). Elke pagina opent met svg; een
 * keuze in {} geldt voor de hele pagina en wordt niet onthouden. De gekozen knop
 * heeft aria-pressed.
 */
(function () {
  var DEFAULT_STAND = "svg";
  var STANDEN = ["svg", "noten", "vsa-noten"];
  var huidig = DEFAULT_STAND;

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

  /** Toon stand zonder de keuze van de lezer te wijzigen (tests / externe callers). */
  function applyTemporary(stand) {
    if (STANDEN.indexOf(stand) < 0) return;
    applyAll(stand);
  }

  /** Herstel de gekozen (of default) schermstand van deze pagina. */
  function applyHuidig() {
    applyAll(huidig);
  }

  function onClick(event) {
    var btn = event.target.closest("[data-schermstand-switch]");
    if (!btn) return;
    event.preventDefault();
    var stand = (btn.getAttribute("data-schermstand") || "").toLowerCase();
    if (STANDEN.indexOf(stand) < 0) return;
    huidig = stand;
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
    applyHuidig();
  }

  window.__bibliotheekApplySchermstand = applyHuidig;
  window.__bibliotheekApplySchermstandTemporary = applyTemporary;

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
