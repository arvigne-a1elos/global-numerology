"""Rotas do contador de visitas: registrar, resumo em JSON e painel em HTML.

Entra no site principal (global-numerology) e atende os 6 sites da A1ELOS.

Regras de contagem (para o numero nao mentir):
  * robo nao conta (User-Agent com bot/spider/crawl/preview);
  * a mesma pessoa no mesmo site dentro de 30 minutos conta UMA visita — e o
    que separa "visita" de "pagina vista";
  * no maximo 40 visitas por pessoa por dia, para um script nao inflar;
  * o IP nunca e gravado, so o hash do dia.
"""
from datetime import datetime, timedelta

from fastapi import Request
from sqlalchemy import func

_ROBO = ("bot", "spider", "crawl", "slurp", "preview", "monitor",
         "curl/", "wget", "python-requests", "headless", "facebookexternalhit",
         "whatsapp/", "telegrambot", "lighthouse", "uptime")

_JANELA_MIN = 30      # minutos: mesma pessoa = mesma visita
_TETO_DIA = 40        # visitas por pessoa/dia

# OS SEIS SITES REAIS (11/12/2026). Antes, `site` era texto livre: um POST com
# site="QUALQUER-UM" gravava a linha e aparecia no painel como se fosse um site
# da casa. A lista fecha isso — nome fora dela cai em "global-numerology",
# nunca inventa um site novo. Se um dia entrar um setimo site, ele entra AQUI
# e no `data-site` do HTML dele; as duas coisas juntas.
SITES = ("global-numerology", "VIS", "PDI", "BlockBuster", "Ex-Libris-Est",
         "Arbitra-IA")

# Cache em nivel de modulo (e nao dentro de `registrar`) para o teste poder
# limpar: sem isso, um teste que cruza o piso le a resposta velha por 5 min.
_CACHE_PUBLICO = {"quando": None, "dados": None}
_SITE_PADRAO = "global-numerology"


def _site_valido(nome):
    """Devolve o nome do site se for um dos seis; senao, o padrao.

    Comparacao sem diferenciar maiuscula: o `data-site` e escrito a mao em
    cada repositorio, e "blockbuster" nao pode virar um site fantasma.
    """
    pedido = (nome or "").strip()[:40]
    for s in SITES:
        if s.lower() == pedido.lower():
            return s
    return _SITE_PADRAO


def _eh_robo(request):
    ua = (request.headers.get("User-Agent") or "").lower()
    if not ua:
        return True     # sem User-Agent e script, nao gente
    return any(m in ua for m in _ROBO)


def registrar(app, SessionLocal, Visita):
    """Liga as rotas do contador no app FastAPI."""
    import contador

    # ---------------------------------------------------------- registrar
    @app.post("/api/visita")
    async def visita(request: Request):
        from fastapi.responses import JSONResponse

        if _eh_robo(request):
            return JSONResponse({"ok": True, "conta": False})

        corpo = {}
        try:
            corpo = await request.json()
            if not isinstance(corpo, dict):
                corpo = {}
        except Exception:
            corpo = {}

        site = _site_valido(corpo.get("site") or request.query_params.get("site"))
        pagina = (corpo.get("pagina") or request.query_params.get("pagina") or "")
        fuso_nav = (corpo.get("fuso") or request.query_params.get("fuso") or "")

        d = contador.montar(request, site=site, pagina=pagina, fuso_nav=fuso_nav)
        db = SessionLocal()
        try:
            desde = d["quando"] - timedelta(minutes=_JANELA_MIN)
            # mesma visita? (mesmo visitante, mesmo site, nos ultimos 30 min)
            ja = (db.query(Visita.id)
                  .filter(Visita.visitante == d["visitante"],
                          Visita.site == d["site"],
                          Visita.quando >= desde)
                  .first())
            if ja:
                return JSONResponse({"ok": True, "conta": False})

            hoje = (db.query(func.count(Visita.id))
                    .filter(Visita.visitante == d["visitante"],
                            Visita.dia == d["dia"])
                    .scalar() or 0)
            if hoje >= _TETO_DIA:
                return JSONResponse({"ok": True, "conta": False})

            db.add(Visita(**d))
            db.commit()
            return JSONResponse({"ok": True, "conta": True})
        except Exception as e:
            db.rollback()
            return JSONResponse({"ok": False, "erro": str(e)[:120]})
        finally:
            db.close()

    # ------------------------------------------------------------- resumo
    def _token_ok(token):
        import os
        esperado = os.getenv("ADMIN_TOKEN") or ""
        return bool(esperado) and token == esperado

    def _calcula(db, dias=30, site=""):
        """Os numeros do painel, sem HTML e sem token.

        Separado da rota para o resumo em JSON, o painel e (em parte) o
        bloco publico falarem a mesma lingua — tres copias da mesma conta
        divergem no primeiro dia em que uma delas muda.
        """
        dias = max(1, min(365, dias))
        corte = (datetime.utcnow() - timedelta(days=dias)).strftime("%Y-%m-%d")
        q = db.query(Visita)
        # FILTRO POR SITE (10/12): Antonio quer ver cada site separado.
        # Sem o parametro, o painel mostra os 6 juntos.
        if site:
            q = q.filter(Visita.site == site)
        total = q.count()
        recentes = q.filter(Visita.dia >= corte)
        hoje = datetime.utcnow().strftime("%Y-%m-%d")
        v7 = (datetime.utcnow() - timedelta(days=7)).strftime("%Y-%m-%d")

        def agrupa(coluna, limite=20):
            linhas = (recentes.with_entities(coluna, func.count(Visita.id))
                      .group_by(coluna)
                      .order_by(func.count(Visita.id).desc())
                      .limit(limite).all())
            return [{"chave": (a or "(desconhecido)"), "n": b}
                    for a, b in linhas]

        por_dia = (recentes.with_entities(Visita.dia, func.count(Visita.id))
                   .group_by(Visita.dia).order_by(Visita.dia.desc()).all())
        return {
            "ok": True,
            "total": total,
            "hoje": q.filter(Visita.dia == hoje).count(),
            "ultimos7": q.filter(Visita.dia >= v7).count(),
            "no_periodo": recentes.count(),
            "agora": (q.filter(Visita.quando >= (datetime.utcnow()
                      - timedelta(minutes=5)))
                      .with_entities(Visita.visitante).distinct().count()),
            "dias": dias,
            "por_dia": [{"dia": a, "n": b} for a, b in por_dia],
            "paises": agrupa(Visita.pais),
            "origens": agrupa(Visita.origem, 15),
            "paginas": agrupa(Visita.pagina, 15),
            "sites": agrupa(Visita.site, 10),
            "dispositivos": agrupa(Visita.dispositivo, 5),
        }

    @app.get("/api/visitas/resumo")
    def visitas_resumo(token: str = "", dias: int = 30, site: str = ""):
        from fastapi.responses import JSONResponse
        if not _token_ok(token):
            return JSONResponse({"ok": False, "erro": "token invalido"},
                                status_code=403)
        db = SessionLocal()
        try:
            return JSONResponse(_calcula(db, dias=dias, site=site))
        finally:
            db.close()

    # ------------------------------------------------- bloco publico (11/12)
    # PEDIDO DO ANTONIO (11/12): "um contador no fim da pagina, com um globo
    # terrestre, mostrando de onde recebemos visitas... de diversos lugares do
    # mundo podem me dizer em quais paises devo pensar em investir".
    #
    # E o UNICO dado publico do contador, e ele e agregado por contrato:
    # pais (ISO2) + quantas visitas nos ultimos 30 dias. Nunca IP, nunca
    # pagina, nunca fuso, nunca identificador de visitante, nunca hora
    # individual — a rota nao tem de onde tirar nada disso.
    #
    # PISO (para o numero nao causar a impressao OPOSTA):
    #   * pais so aparece com 3 visitas ou mais;
    #   * o bloco so aparece com 5 paises ou 20 visitas no total;
    #   * abaixo disso devolve mostrar=false e o rodape fica como estava,
    #     em vez de um mapa vazio com "visitado de 1 pais".
    _PISO_PAIS = 3
    _PISO_PAISES = 5
    _PISO_VISITAS = 20

    @app.get("/api/visitas/publico")
    def visitas_publico():
        from fastapi.responses import JSONResponse
        from datetime import timedelta as _td
        agora = datetime.utcnow()
        # Cache curto: o rodape carrega em toda pagina, e a conta e a mesma
        # para todo mundo. Sem isso, cada visita vira uma consulta ao banco.
        # Quando o bloco esta ESCONDIDO o cache e de 1 minuto, nao de 5: o
        # piso pode ser cruzado a qualquer momento, e o bloco nao pode
        # demorar a aparecer depois de o site ja ter tamanho para mostra-lo.
        ttl = 5 if (_CACHE_PUBLICO.get("dados") or {}).get("mostrar") else 1
        if (_CACHE_PUBLICO["dados"] is not None and _CACHE_PUBLICO["quando"]
                and agora - _CACHE_PUBLICO["quando"] < _td(minutes=ttl)):
            return JSONResponse(_CACHE_PUBLICO["dados"])

        corte = (agora - timedelta(days=30)).strftime("%Y-%m-%d")
        db = SessionLocal()
        try:
            linhas = (db.query(Visita.pais, func.count(Visita.id))
                      .filter(Visita.dia >= corte)
                      .group_by(Visita.pais)
                      .order_by(func.count(Visita.id).desc()).all())
        except Exception:
            return JSONResponse({"ok": False, "mostrar": False, "paises": []})
        finally:
            db.close()

        try:
            from centros_pais import PAIS_CENTRO
        except Exception:
            PAIS_CENTRO = {}

        total = sum(n for _, n in linhas)
        # UF, VU e afins nao sao pais: o contador ja grava "" nesses casos,
        # e o que sobra com 2 letras minusculas vem de fallback de fuso.
        paises = []
        for iso2, n in linhas:
            iso2 = (iso2 or "").upper()
            if len(iso2) != 2 or not iso2.isalpha():
                continue
            if n < _PISO_PAIS:
                continue
            centro = PAIS_CENTRO.get(iso2)
            if not centro:
                continue        # sem coordenada nao ha ponto no mapa
            paises.append({"iso2": iso2, "n": int(n),
                           "lat": centro[0], "lon": centro[1]})
        if len(paises) > 24:
            paises = paises[:24]

        mostrar = (len(paises) >= _PISO_PAISES or total >= _PISO_VISITAS)
        dados = {"ok": True, "mostrar": bool(mostrar and paises),
                 "dias": 30, "total": int(total),
                 "paises": paises if mostrar else []}
        _CACHE_PUBLICO["quando"] = agora
        _CACHE_PUBLICO["dados"] = dados
        return JSONResponse(dados, headers={"Cache-Control":
                                            "public, max-age=300"})

    @app.get("/api/visitas/mapa.svg")
    def visitas_mapa_svg():
        """Silhueta dos continentes, para o mapa do rodape.

        SVG fixo (nada de dado de visita dentro): o arquivo pode ser cacheado
        pelo navegador e servido igual para todo mundo. Os pontos dos paises
        sao desenhados por cima, no navegador, pelo visitas-rodape.js.
        """
        from fastapi.responses import FileResponse
        import os
        _aqui = os.path.dirname(os.path.abspath(__file__))
        return FileResponse(os.path.join(_aqui, "static", "mundo.svg"),
                            media_type="image/svg+xml",
                            headers={"Cache-Control":
                                     "public, max-age=604800"})


    # -------------------------------------------------------- diagnostico
    @app.get("/api/visitas/diagnostico")
    def visitas_diag(request: Request, token: str = ""):
        """Mostra o que o Cloudflare/Render entrega neste site.

        Confere que CF-IPCountry continua chegando: e o dado que sustenta o
        contador de paises. Medido em 10/12: pais chega, cidade nao — por isso
        o contador e so de pais.
        """
        from fastapi.responses import JSONResponse
        if not _token_ok(token):
            return JSONResponse({"ok": False, "erro": "token invalido"},
                                status_code=403)
        chaves = ("CF-IPCountry", "CF-IPCity", "CF-IPRegion", "CF-Timezone",
                  "CF-IPLatitude", "CF-IPLongitude", "CF-Connecting-IP",
                  "X-Forwarded-For", "True-Client-IP", "X-Real-IP",
                  "Referer", "User-Agent")
        achados = {}
        for k in chaves:
            v = request.headers.get(k) or request.headers.get(k.lower()) or ""
            if k in ("CF-Connecting-IP", "X-Forwarded-For", "X-Real-IP",
                     "True-Client-IP") and v:
                v = "presente (%d chars)" % len(v)     # nao expor IP
            achados[k] = v or "(ausente)"
        # tudo que veio com prefixo cf-
        extra = {k: v for k, v in request.headers.items()
                 if k.lower().startswith("cf-") and k not in chaves}
        return JSONResponse({"ok": True, "cabecalhos": achados,
                             "outros_cf": extra})

    # ------------------------------------------------------------- painel
    # O TOKEN NAO APARECE MAIS NO HTML (11/12). Antes ele ia no href de cada
    # botao de filtro (`?token=...`, linha 281) — quem recebia o print do
    # painel, ou olhava o codigo da pagina, levava a chave do painel junto.
    # Agora: uma tela pede o token uma vez, ele vira cookie de sessao
    # (HttpOnly, SameSite=Strict) e o HTML nao carrega a chave em lugar
    # nenhum. `?token=` continua aceito para nao quebrar o painel salvo nos
    # favoritos, mas ele e TROCADO pelo cookie no primeiro clique e sai da
    # barra de enderecos.
    _COOKIE = "a1elos_painel"

    def _marca(token):
        import hashlib
        return hashlib.sha256(("painel|" + (token or "")).encode()).hexdigest()[:32]

    def _sessao_ok(request):
        import hmac, os
        esperado = os.getenv("ADMIN_TOKEN") or ""
        if not esperado:
            return False
        recebido = (request.cookies.get(_COOKIE) or "").strip()
        if not recebido:
            return False
        return hmac.compare_digest(recebido, _marca(esperado))

    @app.post("/api/visitas/entrar")
    async def visitas_entrar(request: Request):
        """Troca o token pelo cookie de sessao (formulario da tela de entrada)."""
        from fastapi.responses import HTMLResponse, RedirectResponse
        import os
        esperado = os.getenv("ADMIN_TOKEN") or ""
        try:
            form = await request.form()
            token = (form.get("token") or "").strip()
        except Exception:
            token = (request.query_params.get("token") or "").strip()
        if not esperado:
            return HTMLResponse(_entrada_painel("O painel nao esta liberado: "
                                                "falta ADMIN_TOKEN no "
                                                "servidor."))
        if not token or token != esperado:
            return HTMLResponse(_entrada_painel("Token incorreto. Confira e "
                                                "tente de novo."))
        r = RedirectResponse(url="/api/visitas/painel", status_code=303)
        r.set_cookie(_COOKIE, _marca(esperado), httponly=True, samesite="strict",
                     secure=True, max_age=60 * 60 * 12, path="/api/visitas")
        return r

    @app.get("/api/visitas/sair")
    def visitas_sair():
        from fastapi.responses import RedirectResponse
        r = RedirectResponse(url="/api/visitas/painel", status_code=303)
        r.delete_cookie(_COOKIE, path="/api/visitas")
        return r

    @app.get("/api/visitas/painel")
    def visitas_painel(request: Request, token: str = "", dias: int = 30,
                       site: str = ""):
        from fastapi.responses import HTMLResponse, RedirectResponse
        import os
        esperado = os.getenv("ADMIN_TOKEN") or ""

        # link antigo com ?token= : valida, guarda no cookie e tira da URL
        if token and esperado and token == esperado:
            r = RedirectResponse(
                url="/api/visitas/painel?dias=%d%s" % (
                    dias, ("&site=" + site) if site else ""), status_code=303)
            r.set_cookie(_COOKIE, _marca(esperado), httponly=True,
                         samesite="strict", secure=True,
                         max_age=60 * 60 * 12, path="/api/visitas")
            return r
        if not _sessao_ok(request):
            return HTMLResponse(_entrada_painel(), status_code=401)
        db = SessionLocal()
        try:
            dados = _calcula(db, dias=dias, site=site)
        finally:
            db.close()
        dados["filtro_site"] = site
        return HTMLResponse(_painel(dados))


# ------------------------------------------------------------------ painel

def _bandeira(iso2):
    if not iso2 or len(iso2) != 2 or not iso2.isalpha():
        return "🌍"
    try:
        return "".join(chr(127397 + ord(c.upper())) for c in iso2)
    except Exception:
        return "🌍"


def _barra(n, teto):
    if not teto or not n:
        return ""
    pct = max(2, min(100, round(100.0 * n / teto)))
    return ('<div style="background:#E8DFC8;border-radius:3px;height:7px;'
            'margin-top:3px"><div style="background:#C9A227;width:%d%%;'
            'height:7px;border-radius:3px"></div></div>' % pct)


def _painel(d):
    """Painel em portugues, legivel no celular, sem nada em ingles."""
    import fusos

    def tabela(titulo, itens, rotulo=None, pais=False, vazio="ainda nada"):
        teto = max([i["n"] for i in itens], default=0)
        linhas = []
        for i in itens:
            chave = i["chave"]
            if pais:
                # nome do pais em portugues; sem emoji de bandeira, que no
                # Windows sai como "BR" em caixinha
                chave = (fusos.PAIS_NOME.get(chave, chave) or chave) if chave \
                    else "n\u00e3o identificado"
            elif rotulo:
                chave = rotulo(chave)
            linhas.append(
                '<div style="padding:7px 0;border-bottom:1px solid #EFE7D2">'
                '<div style="display:flex;justify-content:space-between">'
                '<span>%s</span><b style="color:#8A6D1F">%d</b></div>%s</div>'
                % (chave or "desconhecido", i["n"], _barra(i["n"], teto)))
        corpo = "".join(linhas) or '<p style="color:#999">%s</p>' % vazio
        return ('<div style="background:#fff;border:1px solid #E8DFC8;'
                'border-radius:10px;padding:14px;margin:0 0 14px">'
                '<h2 style="margin:0 0 8px;font-size:.95rem;color:#4A3F1C">%s'
                '</h2>%s</div>' % (titulo, corpo))

    def _pag(p):
        if not p or p in ("/", "/index.html"):
            return "p\u00e1gina inicial"
        return p

    cartoes = []
    for rot, val in (("agora (5 min)", d.get("agora", 0)),
                     ("hoje", d.get("hoje", 0)),
                     ("\u00faltimos 7 dias", d.get("ultimos7", 0)),
                     ("desde o come\u00e7o", d.get("total", 0))):
        cartoes.append(
            '<div style="flex:1;min-width:110px;background:#fff;'
            'border:1px solid #E8DFC8;border-radius:10px;padding:12px">'
            '<div style="font-size:.72rem;color:#8A7B4F">%s</div>'
            '<div style="font-size:1.6rem;font-weight:700;color:#4A3F1C">%s</div>'
            '</div>' % (rot, val))

    _titulo = ("Visitas — %s" % d["filtro_site"]) if d.get("filtro_site") \
        else "Visitas dos sites A1ELOS"
    dias_itens = [{"chave": x["dia"], "n": x["n"]}
                  for x in d.get("por_dia", [])][:14]

    blocos = [
        tabela("Pa\u00edses (de onde vieram as visitas)", d.get("paises", []),
               pais=True),
        tabela("De onde veio o clique", d.get("origens", [])),
        tabela("Sites", d.get("sites", [])),
        tabela("P\u00e1ginas mais vistas", d.get("paginas", []), rotulo=_pag),
        tabela("Dia a dia (\u00faltimos 14)", dias_itens),
        tabela("Aparelho", d.get("dispositivos", []),
               rotulo=lambda x: {"movel": "celular",
                                 "mesa": "computador"}.get(x, x)),
    ]

    html = """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Visitas — A1ELOS</title>
<style>body{font-family:-apple-system,Segoe UI,Roboto,sans-serif;
background:#FBF8F0;color:#2E2A1E;margin:0;padding:16px}
.wrap{max-width:820px;margin:0 auto}</style></head><body><div class="wrap">
<h1 style="font-size:1.15rem;margin:0 0 4px">__TITULO__</h1>
<p style="color:#8A7B4F;font-size:.78rem;margin:0 0 14px">
Uma visita por pessoa a cada 30 minutos. Robô não conta. O IP do visitante
não é guardado.</p>
<div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:14px">"""
    html += "".join(cartoes) + "</div>"
    # atalhos: um botao por site, o mesmo painel filtrado
    # (o token saiu daqui — ele vem do cookie de sessao, nunca do HTML)
    _atual = d.get("filtro_site") or ""
    _nomes = [("", "Todos os sites")] + [(x["chave"], x["chave"])
                                        for x in d.get("sites", []) if x["chave"]]
    _botoes = "".join(
        '<a href="/api/visitas/painel?site=%s" style="display:inline-block;'
        'margin:0 6px 6px 0;padding:7px 12px;border-radius:20px;text-decoration:none;'
        'font-size:.78rem;border:1px solid %s;color:%s;background:%s">%s</a>'
        % (_s, "#C9A227" if _s == _atual else "#E8DFC8", "#4A3F1C",
           "#F5EBCB" if _s == _atual else "#fff", _n)
        for _s, _n in _nomes)
    html += '<div style="margin-bottom:14px">%s</div>' % _botoes
    html += "".join(blocos)
    html += ("""<p style="color:#A79B78;font-size:.7rem;text-align:center;"""
             """margin:18px 0">A1ELOS · contador próprio, sem serviço de """
             """terceiro · <a href="/api/visitas/sair" """
             """style="color:#A79B78">sair do painel</a></p>"""
             """</div></body></html>""")
    html = html.replace("__TITULO__", _titulo)
    return html


def _entrada_painel(msg=""):
    """Tela que pede o token UMA vez.

    Existe porque o token estava indo no HTML do painel, dentro dos links dos
    botoes de filtro. Aqui ele e digitado, vira cookie HttpOnly e some da tela.
    """
    erro = ('<p style="background:#FBEDED;border:1px solid #E8C4C4;'
            'color:#8B2B2B;border-radius:8px;padding:9px 12px;font-size:.82rem;'
            'margin:0 0 12px">%s</p>' % msg) if msg else ""
    return """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>Visitas — A1ELOS</title>
<style>body{font-family:-apple-system,Segoe UI,Roboto,sans-serif;
background:#FBF8F0;color:#2E2A1E;margin:0;padding:16px;display:flex;
min-height:100vh;align-items:center;justify-content:center}
.caixa{background:#fff;border:1px solid #E8DFC8;border-radius:12px;
padding:22px;max-width:360px;width:100%%}
h1{font-size:1.05rem;margin:0 0 6px;color:#4A3F1C}
p.sub{color:#8A7B4F;font-size:.8rem;margin:0 0 16px}
label{font-size:.78rem;color:#6B5F3C;display:block;margin:0 0 5px}
input{width:100%%;padding:11px 12px;border:1px solid #E8DFC8;border-radius:8px;
font-size:.95rem;margin:0 0 14px;box-sizing:border-box}
button{width:100%%;padding:12px;border:0;border-radius:8px;background:#C9A227;
color:#231E0C;font-weight:700;font-size:.92rem;cursor:pointer}
</style></head><body><div class="caixa">
<h1>Painel de visitas</h1>
<p class="sub">Área reservada. Informe o token do painel.</p>
%s
<form method="post" action="/api/visitas/entrar">
<label for="token">Token</label>
<input id="token" name="token" type="password" autocomplete="current-password"
 autofocus required>
<button type="submit">Entrar</button>
</form></div></body></html>""" % erro

