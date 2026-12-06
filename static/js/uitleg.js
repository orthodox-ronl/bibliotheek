/* Uitleg-popups bij woorden en formaten (shortcodes begrip en formaat) en
   knop "Alles uitklappen" bij commando-lijsten. De popup staat los van de
   pagina (position: fixed), zodat tabellen en kaders hem niet afknippen.
   Zonder JavaScript blijft de uitleg als gewone tooltip (title) bestaan. */
(function () {
  "use strict";
  var pop = null;
  var huidig = null;

  function maak() {
    pop = document.createElement("div");
    pop.className = "uitleg-popup";
    pop.setAttribute("role", "tooltip");
    pop.hidden = true;
    document.body.appendChild(pop);
  }
  function verberg() {
    if (pop) pop.hidden = true;
    huidig = null;
  }
  function toon(el) {
    if (!pop) maak();
    huidig = el;
    pop.textContent = el.getAttribute("data-uitleg") || "";
    pop.hidden = false;
    var r = el.getBoundingClientRect();
    var w = pop.offsetWidth;
    var h = pop.offsetHeight;
    var links = Math.max(8, Math.min(r.left, window.innerWidth - w - 8));
    var onder = r.bottom + 6;
    var top = onder + h > window.innerHeight - 8 && r.top - h - 6 > 8 ? r.top - h - 6 : onder;
    pop.style.left = links + "px";
    pop.style.top = top + "px";
  }

  document.querySelectorAll(".uitleg[title]").forEach(function (el) {
    if (!el.getAttribute("data-uitleg")) el.setAttribute("data-uitleg", el.getAttribute("title"));
    el.removeAttribute("title");
  });

  document.addEventListener("mouseover", function (ev) {
    var el = ev.target.closest && ev.target.closest(".uitleg");
    if (el && el !== huidig) toon(el);
  });
  document.addEventListener("mouseout", function (ev) {
    var el = ev.target.closest && ev.target.closest(".uitleg");
    if (el && !el.contains(ev.relatedTarget)) verberg();
  });
  document.addEventListener("focusin", function (ev) {
    var el = ev.target.closest && ev.target.closest(".uitleg");
    if (el) toon(el);
  });
  document.addEventListener("focusout", verberg);
  document.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape") verberg();
  });
  window.addEventListener("scroll", verberg, true);
  /* Aanraakscherm: eerste tik toont de uitleg, tweede tik volgt de link. */
  document.addEventListener("click", function (ev) {
    var el = ev.target.closest && ev.target.closest(".uitleg");
    if (!el) {
      verberg();
      return;
    }
    if (window.matchMedia("(hover: none)").matches && huidig !== el) {
      ev.preventDefault();
      toon(el);
    }
  });

  document.querySelectorAll(".commandos").forEach(function (groep) {
    var lijst = groep.querySelectorAll("details.commando");
    if (lijst.length < 2) return;
    var knop = document.createElement("button");
    knop.type = "button";
    knop.className = "commandos-knop";
    knop.textContent = "Alles uitklappen";
    knop.addEventListener("click", function () {
      var open = knop.getAttribute("data-open") !== "ja";
      lijst.forEach(function (d) { d.open = open; });
      knop.setAttribute("data-open", open ? "ja" : "nee");
      knop.textContent = open ? "Alles inklappen" : "Alles uitklappen";
    });
    groep.insertBefore(knop, groep.firstChild);
  });
})();
