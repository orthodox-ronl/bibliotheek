/* Niveau-schakelaar in de handleiding (shortcode «niveau»).
 * «Stap voor stap» (standaard) of «Alle opties». De keuze wordt onthouden in deze
 * browser en staat in het adres (?niveau=opties), zodat je een link kunt doorsturen.
 * Zonder JavaScript staan beide blokken zichtbaar. */
(function () {
  // Alleen in de handleiding (niet op de homepage, in de catalogus of in een koormap).
  if (document.body.getAttribute("data-sectie") !== "handleiding") return;
  var blokken = document.querySelectorAll(".niveau-blok");

  var SLEUTEL = "handleiding-niveau";
  var NIVEAUS = ["stap", "opties"];
  var TITELS = { stap: "Stap voor stap", opties: "Alle opties" };
  var BESCHRIJVING = {
    stap: "Korte, concrete stappen voor wie dit werk niet vaak doet",
    opties: "Alle mogelijkheden, schakelaars en uitzonderingen, voor ervaren beheerders"
  };

  function uitAdres() {
    try {
      var n = new URLSearchParams(location.search).get("niveau");
      return NIVEAUS.indexOf(n) >= 0 ? n : null;
    } catch (e) {
      return null;
    }
  }
  function uitOpslag() {
    try {
      var n = localStorage.getItem(SLEUTEL);
      return NIVEAUS.indexOf(n) >= 0 ? n : null;
    } catch (e) {
      return null;
    }
  }
  function bewaar(n) {
    try {
      localStorage.setItem(SLEUTEL, n);
    } catch (e) {}
    try {
      var url = new URL(location.href);
      url.searchParams.set("niveau", n);
      history.replaceState(null, "", url.toString());
    } catch (e) {}
  }

  var huidig = uitAdres() || uitOpslag() || "stap";

  // Plek: bij voorkeur in de navigatiebalk, naast de knop "Handleiding"
  // (leeg hokje uit site-nav-section.html); anders een balkje boven de pagina.
  var navPlek = document.querySelector("[data-niveau-nav]");

  var balk = document.createElement("div");
  balk.className = navPlek ? "niveau-nav-knoppen" : "niveau-balk";
  balk.setAttribute("role", "group");
  balk.setAttribute("aria-label", "Kies je niveau");
  var tekst = document.createElement("span");
  tekst.className = "niveau-balk-tekst";
  tekst.textContent = "Toon:";
  balk.appendChild(tekst);

  var knoppen = NIVEAUS.map(function (n) {
    var knop = document.createElement("button");
    knop.type = "button";
    knop.textContent = TITELS[n];
    knop.setAttribute("data-niveau", n);
    knop.title = BESCHRIJVING[n];
    knop.addEventListener("click", function () {
      kies(n);
      bewaar(n);
    });
    balk.appendChild(knop);
    return knop;
  });

  function kies(n) {
    huidig = n;
    document.documentElement.setAttribute("data-niveau", n);
    knoppen.forEach(function (knop) {
      knop.setAttribute("aria-pressed", String(knop.getAttribute("data-niveau") === n));
    });
    blokken.forEach(function (blok) {
      blok.hidden = blok.getAttribute("data-niveau") !== n;
    });
  }

  document.body.classList.add("niveau-actief");
  if (navPlek) {
    navPlek.appendChild(balk);
    navPlek.hidden = false;
  } else {
    var pagina = document.querySelector("main.page") || document.body;
    pagina.insertBefore(balk, pagina.firstChild);
  }
  kies(huidig);
})();
