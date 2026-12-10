"""Contador de visitas da A1ELOS — quantas, de que pais e de que cidade.

PEDIDO DO ANTONIO (10/12/2026): "um contador de visitas pode me ser util em
todos esses sites que estou montando... Um que diga de que lugar do mundo
recebi a visita, se possivel for."

DESENHO — o que dava e o que nao dava:

  * Nao existe API gratuita de geolocalizacao por IP que aguente o volume de
    um contador (as gratuitas param em 1.000 consultas/mes e pedem cartao).
    MAS o site esta atras do Cloudflare, e o Cloudflare entrega o pais e a
    cidade em cabecalho (CF-IPCountry, CF-IPCity) sem custo nenhum. Medido em
    10/12: server: cloudflare com cf-ray na resposta. Essa e a fonte.
  * O IP do visitante NUNCA e gravado: so um hash com sal do dia, para nao
    contar a mesma pessoa duas vezes na mesma visita. Nome dele fica fora do
    banco — e o que a LGPD chama de dado pessoal.
  * Se o pedido nao passar pelo Cloudflare (acesso direto ao onrender), cai no
    fuso horario do navegador para saber o pais. Mais grosso, mas nunca zero.

Gravacao: uma linha por visita em `visitas`, com dia, hora, pais, cidade,
pagina, origem (de onde veio o clique) e um id anonimo do visitante.
"""
import hashlib
import os
import secrets
from datetime import datetime, timedelta

from sqlalchemy import (Column, DateTime, Index, Integer, String, Text,
                        func)

# ---------------------------------------------------------------- modelo


def criar_modelo(Base):
    """Declara a tabela `visitas` na Base que o main.py ja tem.

    Fica numa funcao para o main.py so chamar depois de definir a Base dele.
    """

    class Visita(Base):
        __tablename__ = "visitas"
        id = Column(Integer, primary_key=True, autoincrement=True)
        quando = Column(DateTime, default=datetime.utcnow, index=True)
        dia = Column(String(10), index=True)          # 2026-12-10
        site = Column(String(40), index=True)         # global-numerology, VIS...
        pagina = Column(String(200))
        pais = Column(String(2), index=True)          # ISO2: BR, US, JP
        cidade = Column(String(80))
        regiao = Column(String(80))
        fuso = Column(String(60))
        idioma = Column(String(12))
        origem = Column(String(200))                   # de onde veio o clique
        dispositivo = Column(String(10))               # movel / mesa
        visitante = Column(String(32), index=True)     # hash anonimo do dia
        __table_args__ = (
            Index("ix_visitas_site_dia", "site", "dia"),
            Index("ix_visitas_pais_dia", "pais", "dia"),
        )

    return Visita


# ------------------------------------------------------- leitura do pedido

# Paises que o Cloudflare as vezes identifica como XX (nao identificado) ou T1
# (Tor). Nao sao pais: entram como "desconhecido" e nao somam no ranking.
_PAIS_INVALIDO = {"", "XX", "T1", "A1", "A2", "O1"}


def fuso_para_pais(fuso):
    """Pais pelo fuso do navegador — o fallback quando nao ha Cloudflare.

    'America/Sao_Paulo' -> 'BR'. Mais grosso que o Cloudflare (um fuso cobre
    varios paises), por isso so entra quando o cabecalho nao veio.
    """
    if not fuso:
        return ""
    try:
        from fusos import FUSO_PAIS
    except Exception:
        return ""
    if fuso in FUSO_PAIS:
        return FUSO_PAIS[fuso]
    # fuso com cidade que nao esta na tabela: tenta a regiao (America/...)
    partes = fuso.split("/")
    if len(partes) >= 2:
        for chave, pais in FUSO_PAIS.items():
            if chave.startswith(partes[0] + "/" + partes[1] + "/"):
                return pais
    return ""


def _pais(request, fuso_nav):
    """Pais do visitante: primeiro o Cloudflare, depois o fuso do navegador."""
    for chave in ("CF-IPCountry", "cf-ipcountry", "X-Country-Code"):
        v = (request.headers.get(chave) or "").strip().upper()
        if v and v not in _PAIS_INVALIDO:
            return v
    if fuso_nav:
        try:
            return fuso_para_pais(fuso_nav) or ""
        except Exception:
            return ""
    return ""


def _cabecalho(request, nome, limite=80):
    """Cabecalho ja decodificado (o Cloudflare manda cidade em percent-encode)."""
    v = request.headers.get(nome) or request.headers.get(nome.lower()) or ""
    if not v:
        return ""
    try:
        from urllib.parse import unquote
        v = unquote(v)
    except Exception:
        pass
    v = v.replace("+", " ")     # Porto+Alegre e Porto Alegre
    return " ".join(v.split())[:limite]


def _dispositivo(request):
    ua = (request.headers.get("User-Agent") or "").lower()
    if not ua:
        return ""
    movel = ("mobi" in ua or "android" in ua or "iphone" in ua
             or "ipad" in ua or "tablet" in ua)
    return "movel" if movel else "mesa"


def _origem(request):
    """De onde veio o clique: o site que mandou (Referer), encurtado.

    Guardar o dominio que trouxe a visita e o que responde "de onde vem meu
    trafego" — Instagram, Google, um site parceiro. Nunca o caminho inteiro,
    que pode carregar dado pessoal na URL.
    """
    ref = (request.headers.get("Referer") or request.headers.get("referer") or "")
    if not ref:
        return "direto"
    try:
        from urllib.parse import urlparse
        h = urlparse(ref).netloc.lower()
    except Exception:
        return "direto"
    if not h:
        return "direto"
    if h.startswith("www."):
        h = h[4:]
    # busca e redes sociais viram um nome curto, para o relatorio ficar legivel
    for marca, nome in (
        ("google.", "google"), ("bing.", "bing"), ("duckduckgo", "duckduckgo"),
        ("yahoo.", "yahoo"), ("yandex", "yandex"), ("baidu.", "baidu"),
        ("facebook", "facebook"), ("instagram", "instagram"),
        ("linkedin", "linkedin"), ("tiktok", "tiktok"), ("youtube", "youtube"),
        ("twitter", "x"), ("//x.com", "x"), ("whatsapp", "whatsapp"),
        ("telegram", "telegram"), ("pinterest", "pinterest"),
        ("reddit", "reddit"), ("threads", "threads"),
    ):
        if marca in h:
            return nome
    return h[:200]


def _visitante(request, dia):
    """Hash anonimo do visitante no dia — para nao contar a mesma pessoa duas
    vezes na mesma visita. O IP nao e gravado: vira hash e e descartado."""
    ip = (request.headers.get("CF-Connecting-IP")
          or request.headers.get("X-Forwarded-For")
          or (request.client.host if request.client else "")
          or "")
    ip = ip.split(",")[0].strip()
    ua = request.headers.get("User-Agent") or ""
    sal = os.getenv("VISITAS_SAL") or "a1elos"
    bruto = "%s|%s|%s|%s" % (ip, ua, dia, sal)
    return hashlib.sha256(bruto.encode("utf-8", "ignore")).hexdigest()[:32]


def montar(request, site="global-numerology", pagina="", fuso_nav=""):
    """Monta a linha da visita a partir do pedido. Nao toca no banco."""
    agora = datetime.utcnow()
    dia = agora.strftime("%Y-%m-%d")
    bruto = 0
    try:
        bruto = int(request.query_params.get("bruto") or 0)
    except Exception:
        bruto = 0
    return {
        "quando": agora,
        "dia": dia,
        "site": (site or "global-numerology")[:40],
        "pagina": (pagina or "")[:200],
        "pais": _pais(request, fuso_nav)[:2],
        "cidade": _cabecalho(request, "CF-IPCity", 80),
        "regiao": _cabecalho(request, "CF-IPRegion", 80),
        "fuso": _cabecalho(request, "CF-Timezone", 60) or (fuso_nav or "")[:60],
        "idioma": _cabecalho(request, "CF-IPLanguage", 12),
        "origem": _origem(request),
        "dispositivo": _dispositivo(request),
        "visitante": _visitante(request, dia),
    }
