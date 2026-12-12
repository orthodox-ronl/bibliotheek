(function () {
  function setHidden(el, hidden) {
    if (!el) return;
    if (hidden) {
      el.setAttribute("hidden", "");
    } else {
      el.removeAttribute("hidden");
    }
  }

  function showPartituur(bundle) {
    bundle.classList.remove("is-bron-view");
    delete bundle.dataset.activeBronKey;
    delete bundle.dataset.activeBronHref;
    setHidden(bundle.querySelector(".score-partituur"), false);
    bundle.querySelectorAll(".score-bron-panel").forEach(function (panel) {
      setHidden(panel, true);
    });
    bundle.querySelectorAll(".score-bron-show").forEach(function (a) {
      a.setAttribute("aria-pressed", "false");
    });
  }

  function showBron(bundle, key, href) {
    var panel = bundle.querySelector(
      '.score-bron-panel[data-bron-panel="' + CSS.escape(key) + '"]'
    );
    if (!panel) return;

    bundle.classList.add("is-bron-view");
    bundle.dataset.activeBronKey = key;
    bundle.dataset.activeBronHref =
      href || panel.getAttribute("data-bron-href") || "";

    setHidden(bundle.querySelector(".score-partituur"), true);
    bundle.querySelectorAll(".score-bron-panel").forEach(function (other) {
      setHidden(other, other !== panel);
    });
    /* Gekozen bron = actieve keuze in het {}-menu; de weergavekeuzes niet. */
    bundle.querySelectorAll(".score-bron-show").forEach(function (a) {
      a.setAttribute(
        "aria-pressed",
        a.getAttribute("data-bron-key") === key ? "true" : "false"
      );
    });
    bundle.querySelectorAll("[data-schermstand-switch]").forEach(function (b) {
      b.setAttribute("aria-pressed", "false");
    });
  }

  document.addEventListener("click", function (event) {
    /* Een weergavekeuze (Standaard SVG / Noten / Noten + VSA) in het {}-menu
       verlaat de bronweergave; score-schermstand.js zet de gekozen stand. */
    var stand = event.target.closest("[data-schermstand-switch]");
    if (stand) {
      var standBundle = stand.closest(".score-bundle");
      if (standBundle) showPartituur(standBundle);
      return;
    }

    var link = event.target.closest(".score-bron-show");
    if (!link) return;
    var bundle = link.closest(".score-bundle");
    if (!bundle) return;
    event.preventDefault();

    var key = link.getAttribute("data-bron-key");
    var href = link.getAttribute("data-bron-href") || link.getAttribute("href");
    showBron(bundle, key, href);
    var tip = link.closest("details.score-bron-tip");
    if (tip) tip.open = false;
  });
})();
