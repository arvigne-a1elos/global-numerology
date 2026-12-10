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

        site = (corpo.get("site") or request.query_params.get("site")
                or "global-numerology")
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

    @app.get("/api/visitas/resumo")
    def visitas_resumo(token: str = "", dias: int = 30, site: str = ""):
        from fastapi.responses import JSONResponse
        if not _token_ok(token):
            return JSONResponse({"ok": False, "erro": "token invalido"},
                                status_code=403)
        dias = max(1, min(365, dias))
        corte = (datetime.utcnow() - timedelta(days=dias)).strftime("%Y-%m-%d")
        db = SessionLocal()
        try:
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
            return JSONResponse({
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
            })
        finally:
            db.close()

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
    @app.get("/api/visitas/painel")
    def visitas_painel(token: str = "", dias: int = 30, site: str = ""):
        from fastapi.responses import HTMLResponse, JSONResponse
        if not _token_ok(token):
            return JSONResponse({"ok": False, "erro": "token invalido"},
                                status_code=403)
        import json
        dados = json.loads(visitas_resumo(token=token, dias=dias,
                                          site=site).body.decode("utf-8"))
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
    import os as _os
    _tk = _os.getenv("ADMIN_TOKEN") or ""
    _atual = d.get("filtro_site") or ""
    _nomes = [("", "Todos os sites")] + [(x["chave"], x["chave"])
                                        for x in d.get("sites", []) if x["chave"]]
    _botoes = "".join(
        '<a href="/api/visitas/painel?token=%s&site=%s" style="display:inline-block;'
        'margin:0 6px 6px 0;padding:7px 12px;border-radius:20px;text-decoration:none;'
        'font-size:.78rem;border:1px solid %s;color:%s;background:%s">%s</a>'
        % (_tk, _s, "#C9A227" if _s == _atual else "#E8DFC8", "#4A3F1C",
           "#F5EBCB" if _s == _atual else "#fff", _n)
        for _s, _n in _nomes)
    html += '<div style="margin-bottom:14px">%s</div>' % _botoes
    html += "".join(blocos)
    html += ("""<p style="color:#A79B78;font-size:.7rem;text-align:center;"""
             """margin:18px 0">A1ELOS · contador próprio, sem serviço de """
             """terceiro</p></div></body></html>""")
    html = html.replace("__TITULO__", _titulo)
    return html
