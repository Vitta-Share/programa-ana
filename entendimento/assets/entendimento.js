/* Abas Mapa e Prompt do Entendimento da Global Health. Lê window.ENTENDIMENTO (gravado pelo
   entendimento/gerar.py) e desenha tudo no navegador, sem chamada de rede. O endereço guarda a
   aba e o alvo: #mapa/<capacidade> e #prompt/<âncora da seção>. */
(function () {
  "use strict";
  var D = window.ENTENDIMENTO;
  if (!D) {
    document.getElementById("cadeias").innerHTML = '<p class="vazio">Sem dados: rode python3 entendimento/gerar.py.</p>';
    return;
  }

  var ESTADOS = {
    ok: "respondeu", vazio: "veio vazio", erro: "erro", fora_do_ar: "fora do ar",
    bloqueado: "bloqueado", sem_registro: "sem registro"
  };
  var FALHAS = [["vazio", "Vazio"], ["erro", "Erro"], ["fora_do_ar", "Fora do ar"], ["bloqueado", "Bloqueado"]];

  function esc(t) {
    return String(t == null ? "" : t).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function nome(id) { return String(id).replace(/_/g, " "); }
  function dataBr(iso, comHora) {
    if (!iso) return "sem data";
    var m = /^(\d{4})-(\d{2})-(\d{2})(?:T(\d{2}):(\d{2}))?/.exec(iso);
    if (!m) return esc(iso);
    var d = m[3] + "/" + m[2] + "/" + m[1];
    return comHora && m[4] ? d + " às " + m[4] + ":" + m[5] : d;
  }

  /* Topo */
  document.getElementById("contrato").textContent =
    "Contrato v" + (D.versao_contrato || "?") + ", ambiente de homologação";
  var ex = D.execucao || {};
  document.getElementById("execucao-data").textContent =
    dataBr(ex.data, true) + (ex.quem ? " (" + (ex.quem === "botao" ? "botão do PedroOS" : "sessão") + ")" : "");

  /* Cadeias com setas */
  var SETA = '<svg class="seta" viewBox="0 0 34 14" aria-hidden="true">' +
    '<line x1="2" y1="7" x2="26" y2="7" stroke="currentColor" stroke-width="2"/>' +
    '<polygon points="25,2 33,7 25,12" fill="currentColor"/></svg>';

  function no(capId) {
    var c = D.capacidades[capId];
    if (!c) return '<span class="no cinza">' + esc(nome(capId)) + "<small>fora do catálogo</small></span>";
    var u = c.ultimo_estado || {};
    return '<button type="button" class="no ' + esc(c.cor) + '" data-cap="' + esc(capId) + '" aria-describedby="ficha">' +
      esc(nome(capId)) + "<small>" + esc(ESTADOS[u.estado] || u.estado || "sem registro") + "</small></button>";
  }

  document.getElementById("cadeias").innerHTML = D.cadeias.map(function (cad) {
    return '<article class="cadeia" data-cadeia="' + esc(cad.id) + '">' +
      '<div class="cadeia-letra">' + esc(cad.id) + "</div><div>" +
      "<h3>" + esc(cad.nome) + "</h3>" +
      '<p class="historia">' + esc(cad.historia) + "</p>" +
      '<div class="trilho">' + cad.capacidades.map(no).join(SETA) + "</div></div></article>";
  }).join("");

  /* Ficha no hover */
  function pedido(p) {
    if (!p) return '<span class="vazio">Nenhum pedido em aberto.</span>';
    if (p.falta_abrir) return "<strong>Falta abrir o pedido.</strong> A capacidade está vermelha e não tem card.";
    if (p.sem_dado) return '<span class="vazio">O GitHub não respondeu a tempo na última leitura.</span>';
    var h = "Card " + esc(p.issue) + ": " + esc(p.titulo);
    if (p.enviado_em) h += "<br>Enviado em " + dataBr(p.enviado_em) + (p.dias != null ? ", há " + esc(p.dias) + (p.dias === 1 ? " dia" : " dias") : "");
    if (p.cobranca) h += "<pre>" + esc(p.cobranca) + "</pre>";
    return h;
  }

  function ficha(capId) {
    var c = D.capacidades[capId];
    var u = c.ultimo_estado || {};
    var o = c.origem_soul || {};
    var deps = (c.depende_de || []).length
      ? "<ul>" + c.depende_de.map(function (d) {
          return "<li>" + esc(nome(d.capacidade)) + " (" + esc(d.dado) + ")</li>";
        }).join("") + "</ul>"
      : "Nada: é porta de entrada.";
    var falha = "<ul>" + FALHAS.map(function (f) {
      return "<li><strong>" + f[1] + ":</strong> " + esc((c.falha || {})[f[0]]) + "</li>";
    }).join("") + "</ul>";
    return "<h4>" + esc(nome(capId)) + "</h4>" +
      '<p class="chamada">' + esc(c.chamada) + " · " + esc(c.tipo) + " · " + esc(c.caminho_nome) + "</p>" +
      "<dl>" +
      '<dt>Última Execução</dt><dd><span class="ponto ' + esc(c.cor) + '"></span> ' +
        esc(ESTADOS[u.estado] || u.estado) + (u.resumo ? ": " + esc(u.resumo) : "") +
        (u.faltou ? " (" + esc(u.faltou) + ")" : "") + ", " + dataBr(u.data) + "</dd>" +
      "<dt>O que promete</dt><dd>" + esc(c.promessa) + "</dd>" +
      "<dt>Por que é essencial</dt><dd>" + esc(c.essencial) + "</dd>" +
      "<dt>Depende de</dt><dd>" + deps + "</dd>" +
      "<dt>Origem no SoulMV</dt><dd>" + esc(o.tabela) + "<br>Tela: " + esc(o.tela) +
        '<br><span class="etiqueta ' + esc(o.selo) + '">' + (o.selo === "provado" ? "provado" : "hipótese") + "</span> " +
        esc(o.fonte) + "</dd>" +
      "<dt>Quando falha</dt><dd>" + falha + "</dd>" +
      "<dt>Pedido e cobrança</dt><dd>" + pedido(c.pedido) + "</dd>" +
      "<dt>No prompt</dt><dd>" + noPrompt(c.secoes_prompt) + "</dd>" +
      "</dl>";
  }

  function noPrompt(secoes) {
    if (!secoes || !secoes.length) return '<span class="vazio">Nenhuma seção do prompt cita a ferramenta.</span>';
    return "<ul>" + secoes.map(function (s) {
      return '<li><a href="#prompt/' + esc(s.ancora) + '">' + esc(s.titulo) + "</a></li>";
    }).join("") + "</ul>";
  }

  var caixa = document.getElementById("ficha");
  var saindo = null;
  function mostrar(botao) {
    clearTimeout(saindo);
    caixa.innerHTML = ficha(botao.getAttribute("data-cap"));
    caixa.hidden = false;
    var r = botao.getBoundingClientRect();
    var w = caixa.offsetWidth, h = caixa.offsetHeight;
    var x = Math.min(Math.max(12, r.left), window.innerWidth - w - 12);
    var y = r.bottom + 10;
    if (y + h > window.innerHeight - 12) y = Math.max(12, r.top - h - 10);
    caixa.style.left = x + "px";
    caixa.style.top = y + "px";
  }
  function esconder() { clearTimeout(saindo); caixa.hidden = true; }
  /* A ficha some com um respiro, para o mouse chegar nela e clicar na seção do prompt. */
  function esconderDepois() { clearTimeout(saindo); saindo = setTimeout(esconder, 250); }
  caixa.addEventListener("mouseenter", function () { clearTimeout(saindo); });
  caixa.addEventListener("mouseleave", esconderDepois);
  document.querySelectorAll(".no[data-cap]").forEach(function (b) {
    b.addEventListener("mouseenter", function () { mostrar(b); });
    b.addEventListener("focus", function () { mostrar(b); });
    b.addEventListener("mouseleave", esconderDepois);
    b.addEventListener("blur", esconderDepois);
    /* O clique no nó leva à primeira seção do prompt que chama a ferramenta dele. */
    b.addEventListener("click", function () {
      var secoes = D.capacidades[b.getAttribute("data-cap")].secoes_prompt || [];
      if (secoes.length) navegar("#prompt/" + secoes[0].ancora);
    });
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") esconder(); });

  /* Busca nos estudos */
  var estudos = D.estudos || [];
  var campo = document.getElementById("busca");
  var lista = document.getElementById("busca-resultados");
  var contagem = document.getElementById("busca-contagem");
  function semAcento(t) { return t.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase(); }
  function trecho(texto, termo) {
    var limpo = texto.replace(/\s+/g, " ");
    var i = semAcento(limpo).indexOf(semAcento(termo));
    var ini = Math.max(0, i - 90), fim = Math.min(limpo.length, i + termo.length + 160);
    return (ini > 0 ? "... " : "") + esc(limpo.slice(ini, i)) + "<mark>" + esc(limpo.slice(i, i + termo.length)) +
      "</mark>" + esc(limpo.slice(i + termo.length, fim)) + (fim < limpo.length ? " ..." : "");
  }
  function buscar() {
    var termo = campo.value.trim();
    if (termo.length < 2) {
      var fontes = {};
      estudos.forEach(function (e) { fontes[e.fonte] = 1; });
      contagem.textContent = estudos.length + " trechos de " + Object.keys(fontes).length + " estudos. Digite ao menos 2 letras.";
      lista.innerHTML = "";
      return;
    }
    var alvo = semAcento(termo);
    var achados = estudos.filter(function (e) { return semAcento(e.titulo + " " + e.texto).indexOf(alvo) >= 0; });
    contagem.textContent = achados.length === 1 ? "1 trecho encontrado." : achados.length + " trechos encontrados.";
    lista.innerHTML = achados.slice(0, 40).map(function (e) {
      var noTexto = semAcento(e.texto).indexOf(alvo) >= 0;
      return '<li><span class="fonte">' + esc(e.fonte.split("/").pop()) + "</span>" +
        '<p class="titulo">' + esc(e.titulo) + "</p>" +
        '<p class="trecho">' + (noTexto ? trecho(e.texto, termo) : esc(e.texto.replace(/\s+/g, " ").slice(0, 240))) + "</p></li>";
    }).join("");
  }
  campo.addEventListener("input", buscar);
  buscar();

  /* O que falta cadastrar */
  var falta = D.falta_cadastrar || [];
  document.getElementById("falta").innerHTML = falta.length
    ? falta.map(function (f) {
        return '<li><span class="onde">' + esc(f.onde) + '</span><br><span class="cap">' + esc(nome(f.capacidade)) +
          "</span>: " + esc(f.o_que) + "</li>";
      }).join("")
    : '<li class="vazio">Nada a cadastrar na última Execução.</li>';

  /* Aba Prompt: o compilado em seções, com sumário lateral */
  var P = D.prompt || { secoes: [] };
  document.getElementById("prompt-versao").textContent =
    "Versão " + (P.versao || "?") + (P.data ? ", exportada em " + dataBr(P.data) : "");
  document.getElementById("sumario").innerHTML = P.secoes.map(function (s) {
    return '<li class="nivel-' + esc(s.nivel) + (s.desligada ? " desligada" : "") + '">' +
      '<a href="#prompt/' + esc(s.ancora) + '" data-ancora="' + esc(s.ancora) + '">' + esc(s.titulo) + "</a></li>";
  }).join("");
  document.getElementById("secoes").innerHTML = P.secoes.map(function (s) {
    var n = Math.min(Math.max(s.nivel, 2), 4);
    return '<section class="secao nivel-' + n + (s.desligada ? " desligada" : "") + '" id="prompt-' + esc(s.ancora) +
      '" data-ancora="' + esc(s.ancora) + '">' +
      "<h" + n + ">" + esc(s.titulo) +
      (s.desligada ? ' <span class="selo-p6">desligada até a P6</span>' : "") + "</h" + n + ">" +
      '<div class="corpo">' + s.html + "</div></section>";
  }).join("");

  /* A seção lida fica marcada no sumário: a última cujo topo já passou da faixa de leitura. */
  var secoesEl = Array.prototype.slice.call(document.querySelectorAll(".secao"));
  var linksSumario = {};
  document.querySelectorAll("#sumario a").forEach(function (a) { linksSumario[a.getAttribute("data-ancora")] = a; });
  var atual = null;
  function marcarLida() {
    if (painelPrompt.hidden || !secoesEl.length) return;
    var lida = secoesEl[0];
    for (var i = 0; i < secoesEl.length; i++) {
      if (secoesEl[i].getBoundingClientRect().top <= 140) lida = secoesEl[i]; else break;
    }
    var ancora = lida.getAttribute("data-ancora");
    if (ancora === atual) return;
    if (atual && linksSumario[atual]) {
      linksSumario[atual].classList.remove("atual");
      linksSumario[atual].removeAttribute("aria-current");
    }
    atual = ancora;
    var link = linksSumario[ancora];
    link.classList.add("atual");
    link.setAttribute("aria-current", "location");
    link.scrollIntoView({ block: "nearest" });
  }
  var agendado = false;
  window.addEventListener("scroll", function () {
    if (agendado) return;
    agendado = true;
    requestAnimationFrame(function () { agendado = false; marcarLida(); });
  }, { passive: true });

  /* Abas e navegação pelo endereço */
  var painelMapa = document.getElementById("aba-mapa");
  var painelPrompt = document.getElementById("aba-prompt");
  function abrirAba(qual) {
    painelMapa.hidden = qual !== "mapa";
    painelPrompt.hidden = qual !== "prompt";
    document.querySelectorAll(".aba[data-aba]").forEach(function (b) {
      var ativa = b.getAttribute("data-aba") === qual;
      b.classList.toggle("ativa", ativa);
      b.setAttribute("aria-selected", ativa ? "true" : "false");
    });
    esconder();
  }
  function ir(hash, suave) {
    var m = /^#(mapa|prompt)(?:\/(.+))?$/.exec(hash || "");
    var qual = m ? m[1] : "mapa", alvo = m && m[2] ? decodeURIComponent(m[2]) : null;
    var estava = painelPrompt.hidden ? "mapa" : "prompt";
    abrirAba(qual);
    var jeito = suave && estava === qual ? "smooth" : "auto";
    if (qual === "prompt") {
      var secao = alvo && document.getElementById("prompt-" + alvo);
      if (secao) secao.scrollIntoView({ behavior: jeito, block: "start" });
      else if (estava !== qual) window.scrollTo(0, 0);
      marcarLida();
    } else if (alvo) {
      var no = document.querySelector('.no[data-cap="' + alvo.replace(/[^\w-]/g, "") + '"]');
      if (no) {
        no.scrollIntoView({ behavior: jeito, block: "center" });
        no.classList.remove("alvo");
        void no.offsetWidth;
        no.classList.add("alvo");
      }
    } else if (estava !== qual) {
      window.scrollTo(0, 0);
    }
  }
  function navegar(hash) {
    if (location.hash !== hash) history.pushState(null, "", hash);
    ir(hash, true);
  }
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('a[href^="#mapa"], a[href^="#prompt"]');
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    navegar(a.getAttribute("href"));
  });
  document.querySelectorAll(".aba[data-aba]").forEach(function (b) {
    b.addEventListener("click", function () { navegar("#" + b.getAttribute("data-aba")); });
  });
  window.addEventListener("hashchange", function () { ir(location.hash, true); });
  ir(location.hash, false);
})();
