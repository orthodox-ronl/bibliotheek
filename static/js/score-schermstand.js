/**
 * Schermstand: noten (eigen muziekrenderer, alleen de noten), vsa-noten (eigen
 * muziekrenderer, noten met VSA) of svg (MuseScore- of VSA-SVG). Een stuk opent
 * met data-stand-standaard (uit ``weergave:``), anders met noten bij
 * data-eigen-standaard, anders met svg. Een keuze in {} geldt voor de hele
 * pagina en wordt niet onthouden. De gekozen knop heeft aria-pressed.
 */
(function () {
  var STANDEN = ["svg", "noten", "vsa-noten"];
  /* "" = niets gekozen: elk stuk in de stand waarin het opent. */
  var huidig = "";

  function standVoor(root, keuze) {
    if (keuze) return keuze;
    if (!root) return "svg";
    return (
      root.getAttribute("data-stand-standaard") ||
      (root.hasAttribute("data-eigen-standaard") ? "noten" : "svg")
    );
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
    var bundle = btn.closest(".score-bundle");
    var eigen = bundle && bundle.querySelector("[data-scherm-root][data-eigen-standaard]");
    /* «Standaard SVG» (stuk zonder eigen tekening) is terug naar hoe alles opent. */
    huidig = stand === "svg" && !eigen ? "" : stand;
    /* Noten en Noten + VSA zijn partituurtekeningen: zet alle stukken op deze
       pagina (een koormap heeft er meer; de schermstand geldt voor de hele pagina)
       op de weergave partituur, anders blijft de VSA-weergave de keuze overrulen. */
    if (stand !== "svg" && typeof window.__bibliotheekKiesWeergave === "function") {
      document.querySelectorAll("[data-scherm-root]").forEach(function (root) {
        window.__bibliotheekKiesWeergave(root, "partituur");
      });
    }
    applyAll(huidig);
    var tip = btn.closest("details.score-bron-tip");
    if (tip) tip.open = false;
  }

  function init() {
    document.addEventListener("click", onClick);
    applyHuidig();
  }

  window.__bibliotheekSchermstand = function () {
    return huidig;
  };
  window.__bibliotheekApplySchermstand = applyHuidig;
  window.__bibliotheekApplySchermstandTemporary = applyTemporary;

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
