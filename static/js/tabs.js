/* Tabbladen (shortcode «tabs»). Het adres onthoudt de tab (…/#koorleiders),
 * zodat je een tab kunt doorsturen; een anker binnen een tab opent die tab. */
(function () {
  function bouw(vak) {
    var panelen = Array.prototype.slice.call(vak.querySelectorAll(":scope > .paginatab"));
    if (panelen.length < 2) return;

    var lijst = document.createElement("div");
    lijst.className = "paginatabs-lijst";
    lijst.setAttribute("role", "tablist");
    lijst.setAttribute("aria-label", vak.getAttribute("aria-label") || "Onderwerpen");
    vak.removeAttribute("aria-label");

    var knoppen = panelen.map(function (paneel) {
      var knop = document.createElement("button");
      knop.type = "button";
      knop.id = "tab-" + paneel.id;
      knop.textContent = paneel.getAttribute("data-tab-titel");
      knop.setAttribute("role", "tab");
      knop.setAttribute("aria-controls", paneel.id);
      paneel.setAttribute("role", "tabpanel");
      paneel.setAttribute("aria-labelledby", knop.id);
      lijst.appendChild(knop);
      return knop;
    });

    function kies(nr) {
      panelen.forEach(function (paneel, i) {
        var aan = i === nr;
        paneel.hidden = !aan;
        knoppen[i].setAttribute("aria-selected", String(aan));
        knoppen[i].tabIndex = aan ? 0 : -1;
      });
    }

    function kiesDoorGebruiker(nr) {
      kies(nr);
      history.replaceState(null, "", "#" + panelen[nr].id);
    }

    lijst.addEventListener("click", function (event) {
      var nr = knoppen.indexOf(event.target);
      if (nr >= 0) kiesDoorGebruiker(nr);
    });

    lijst.addEventListener("keydown", function (event) {
      var nr = knoppen.indexOf(event.target);
      if (nr < 0) return;
      var naar = {
        ArrowRight: (nr + 1) % knoppen.length,
        ArrowLeft: (nr + knoppen.length - 1) % knoppen.length,
        Home: 0,
        End: knoppen.length - 1,
      }[event.key];
      if (naar === undefined) return;
      event.preventDefault();
      kiesDoorGebruiker(naar);
      knoppen[naar].focus();
    });

    function volgAdres() {
      var id = decodeURIComponent(window.location.hash.slice(1));
      var doel = id && document.getElementById(id);
      var nr = panelen.findIndex(function (paneel) {
        return doel && (paneel === doel || paneel.contains(doel));
      });
      if (nr < 0) return false;
      kies(nr);
      /* De doelplek was verborgen toen de browser ernaartoe sprong. */
      (doel === panelen[nr] ? vak : doel).scrollIntoView();
      return true;
    }

    vak.insertBefore(lijst, panelen[0]);
    vak.classList.add("paginatabs--actief");
    kies(0);
    volgAdres();
    window.addEventListener("hashchange", volgAdres);
  }

  document.querySelectorAll("[data-tabs]").forEach(bouw);
})();
