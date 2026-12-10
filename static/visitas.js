/* Contador de visitas A1ELOS — roda no navegador do visitante.
 *
 * Uma linha em qualquer site:
 *   <script src="https://global-numerology.onrender.com/api/visitas.js"
 *           data-site="VIS" defer></script>
 *
 * O que ele manda: o site, a página, o fuso do navegador (para saber o país
 * quando o Cloudflare não responder) e o idioma escolhido.
 *
 * O que ele NÃO faz: não usa cookie, não usa localStorage, não pede
 * localização ao visitante e não espera nada do servidor. Se o servidor não
 * responder, a página não sente — fica calado.
 */
(function () {
  "use strict";
  try {
    var eu = document.currentScript;
    var site = (eu && eu.getAttribute("data-site")) || "global-numerology";
    var alvo = (eu && eu.getAttribute("data-destino")) ||
      "https://global-numerology.onrender.com";
    var fuso = "";
    try {
      fuso = Intl.DateTimeFormat().resolvedOptions().timeZone || "";
    } catch (e) { fuso = ""; }
    var idioma = "";
    try {
      idioma = (document.documentElement.getAttribute("lang") ||
        navigator.language || "").slice(0, 12);
    } catch (e) { idioma = ""; }

    var corpo = JSON.stringify({
      site: site,
      pagina: location.pathname,
      fuso: fuso,
      idioma: idioma
    });

    var url = alvo.replace(/\/$/, "") + "/api/visita";
    if (navigator.sendBeacon) {
      // beacon funciona mesmo se o visitante sair da página na hora
      var ok = navigator.sendBeacon(url,
        new Blob([corpo], { type: "application/json" }));
      if (ok) return;
    }
    if (window.fetch) {
      try {
        fetch(url, {
          method: "POST", body: corpo, keepalive: true, mode: "cors",
          headers: { "Content-Type": "application/json" }
        }).catch(function () { });
      } catch (e) { }
    }
  } catch (e) { /* contador nunca quebra a página */ }
})();
