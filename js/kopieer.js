/* Knoppen met data-kopieer: zet die tekst op het klembord. */
(function () {
  "use strict";

  function viaTekstvak(tekst) {
    var vak = document.createElement("textarea");
    vak.value = tekst;
    vak.setAttribute("readonly", "");
    vak.style.position = "fixed";
    vak.style.opacity = "0";
    document.body.appendChild(vak);
    vak.select();
    var gelukt = document.execCommand("copy");
    document.body.removeChild(vak);
    return gelukt ? Promise.resolve() : Promise.reject(new Error("copy"));
  }

  function kopieer(tekst) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(tekst).catch(function () {
        return viaTekstvak(tekst);
      });
    }
    return viaTekstvak(tekst);
  }

  var timer;
  document.addEventListener("click", function (event) {
    var knop = event.target.closest("[data-kopieer]");
    if (!knop) return;
    var melding = knop.parentNode.querySelector(".kopieer-melding");
    function toon(tekst) {
      if (!melding) return;
      melding.textContent = tekst;
      clearTimeout(timer);
      timer = setTimeout(function () {
        melding.textContent = "";
      }, 2000);
    }
    kopieer(knop.getAttribute("data-kopieer")).then(
      function () { toon("Gekopieerd"); },
      function () { toon("Kopi\u00ebren mislukt"); }
    );
  });
})();
