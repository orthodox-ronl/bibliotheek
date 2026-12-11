/**
 * Schermstand (docs/specs/schermpartituur.md §2.2): vsa (VSA-notatie), noten
 * (eigen muziekrenderer, alleen de noten) of vsa-noten (noten met VSA).
 *
 * Elk stuk (data-scherm-root) zegt in data-standen welke standen het heeft en
 * in data-stand-open waarmee het opent (``weergave=``, anders VSA als er een
 * .vsa is, anders Noten). Een keuze in het {}-menu geldt voor de hele pagina;
 * een stuk zonder die stand blijft in zijn eigen stand. De keuze wordt niet
 * onthouden. De knop van de stand waarin het stuk nu staat heeft aria-pressed.
 */
(function () {
  var STANDEN = ["vsa", "noten", "vsa-noten"];
  /* "" = niets gekozen: elk stuk in de stand waarin het opent. */
  var huidig = "";

  function standenVan(root) {
    return (root.getAttribute("data-standen") || "").split(" ").filter(Boolean);
  }

  /** Stand waarin dit stuk staat bij keuze *keuze* ("" = zoals het opent). */
  function standVoor(root, keuze) {
    if (!root) return keuze || "vsa";
    var open = root.getAttribute("data-stand-open") || "vsa";
    return keuze && standenVan(root).indexOf(keuze) >= 0 ? keuze : open;
  }

  function setHidden(el, hidden) {
    if (!el) return;
    if (hidden) el.setAttribute("hidden", "");
    else el.removeAttribute("hidden");
  }

  function applyRoot(root, keuze) {
    var panels = root.querySelectorAll("[data-scherm]");
    if (!panels.length) return;
    var want = standVoor(root, keuze);
    var heeft = false;
    panels.forEach(function (panel) {
      if (panel.getAttribute("data-scherm") === want) heeft = true;
    });
    var effective = heeft ? want : panels[0].getAttribute("data-scherm");
    panels.forEach(function (panel) {
      var show = panel.getAttribute("data-scherm") === effective;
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

  function applyButtons(keuze) {
    document.querySelectorAll("[data-schermstand-switch]").forEach(function (btn) {
      var bundle = btn.closest(".score-bundle");
      var root = bundle && bundle.querySelector("[data-scherm-root]");
      var is = (btn.getAttribute("data-schermstand") || "") === standVoor(root, keuze);
      btn.setAttribute("aria-pressed", is ? "true" : "false");
    });
  }

  function applyAll(keuze) {
    document.querySelectorAll("[data-scherm-root]").forEach(function (root) {
      applyRoot(root, keuze);
    });
    applyButtons(keuze);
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
    huidig = stand;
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
