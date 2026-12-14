/* ===== BANNERS - ARQUIVO ISOLADO =====
   Não depende do script do site.
   Se falhar, o site continua funcionando normalmente. */
(function(){
  var LISTA = [];
    function paisVisitante(){
    try {
      var li = (navigator.language || "pt-BR").toUpperCase();
      var partes = li.split("-");
      return partes.length > 1 ? partes[1].substring(0, 2) : "BR";
    } catch (e) { return "BR"; }
  } 
  var CSS = ".a1-zona{display:flex;gap:12px;justify-content:center;flex-wrap:wrap;max-width:1200px;margin:18px auto;padding:0 16px}"
          + ".a1-banner{flex:1 1 340px;max-width:560px;min-height:90px;border-radius:10px;overflow:hidden;background:#111;display:flex;align-items:center;justify-content:center}"
          + ".a1-banner img{width:100%;height:auto;display:block;border-radius:10px}";
  function injetarCSS(){
    var st = document.createElement("style");
    st.textContent = CSS;
    document.head.appendChild(st);
  }
  function _vigente(b){
    var hoje = new Date().toISOString().slice(0,10);
    if (b.data_inicio && hoje < b.data_inicio) return false;
    if (b.data_fim   && hoje > b.data_fim)   return false;
    return true;
  }
  function gruposPorPosicao(){
    var g = {};
    LISTA.forEach(function(b){
      if(!b.ativo) return;
      if(!_vigente(b)) return;
      (g[b.posicao] = g[b.posicao] || []).push(b);
    });
    return g;
  }
  function render(){
    var g = gruposPorPosicao();
    ["topo","central","base"].forEach(function(pos){
      var zona = document.getElementById("zona" + pos.charAt(0).toUpperCase() + pos.slice(1));
      var itens = g[pos] || [];
      if(!zona || itens.length === 0) return;
      zona.innerHTML = "";
      itens.forEach(function(b, i){
        var div = document.createElement("div");
        div.className = "a1-banner";
        div.dataset.pos = pos;
        div.dataset.idx = String(i);
        var mobile = (typeof window.orientation !== "undefined") || (navigator.userAgent.indexOf("Mobi") > -1);
        var src = (mobile && b.imagem_url_mobile) ? b.imagem_url_mobile : b.imagem_url;
        div.innerHTML = '<a href="' + (b.url_anunciante || "#") + '" target="_blank" rel="noopener">'
                      + '<img src="' + src + '" alt="' + (b.marca || "Banner") + '"></a>';
        zona.appendChild(div);
      });
    });
  }
  function _mobile(){
    return (typeof window.orientation !== "undefined") || (navigator.userAgent.indexOf("Mobi") > -1);
  }
  function _src(b){
    return (_mobile() && b.imagem_url_mobile) ? b.imagem_url_mobile : b.imagem_url;
  }
  function rotacionar(){
    var g = gruposPorPosicao();
    document.querySelectorAll(".a1-banner").forEach(function(el){
      var pos = el.dataset.pos;
      var idx = parseInt(el.dataset.idx, 10);
      var itens = g[pos] || [];
      if(itens.length < 2) return;
      var a = el.querySelector("a");
      var img = el.querySelector("img");
      if(!a || !img) return;
      var prox = (idx + 1) % itens.length;
      var b = itens[prox];
      el.dataset.idx = String(prox);
      img.setAttribute("src", _src(b));
      img.setAttribute("alt", b.marca || "Banner");
      a.setAttribute("href", b.url_anunciante || "#");
    });
  }
  function iniciar(){
    injetarCSS();
    var pais = paisVisitante();
    var zonas = ["topo", "central", "base"];
    Promise.all(zonas.map(function(pos){
      return fetch("/api/banner?posicao=" + encodeURIComponent(pos) + "&pais=" + encodeURIComponent(pais))
        .then(function(r){ return r.json(); })
        .then(function(res){ return (res && res.ok && res.banners) ? res.banners : null; })
        .catch(function(){ return null; });
    })).then(function(resultados){
      var servidorOk = resultados.every(function(r){ return r && r.length > 0; });
      if (servidorOk) {
        var lista = [];
        resultados.forEach(function(banners){ lista = lista.concat(banners); });
        LISTA = lista;
        render();
        setInterval(rotacionar, 8000);
        return;
      }
      fetch("/static/banners.json")
        .then(function(r){ return r.json(); })
        .then(function(data){
          LISTA = data || [];
          render();
          setInterval(rotacionar, 8000);
        })
        .catch(function(){ /* banners fora do ar nunca derrubam o site */ });
    });
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", iniciar);
  } else {
    iniciar();
  }
})();
