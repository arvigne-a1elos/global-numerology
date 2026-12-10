"""Contador de visitas da A1ELOS — quantas visitas, de que PAIS.

PEDIDO DO ANTONIO (10/12/2026): "um contador de visitas pode me ser util em
todos esses sites que estou montando... Um que diga de que lugar do mundo
recebi a visita, se possivel for."
REFINADO NO MESMO DIA: "Nao preciso de cidades, so de paises."

DE ONDE VEM O PAIS, sem custo e sem cartao:

  * O site esta atras do Cloudflare (medido em 10/12: `server: cloudflare`
    com `cf-ray` na resposta). O Cloudflare entrega `CF-IPCountry` em TODA
    requisicao, gratuitamente — e o dado e bom (vem da base dele, nao de
    chute).
  * Medido no mesmo dia: `CF-IPCity` e `CF-IPRegion` NAO chegam (o proxy da
    hospedagem nao repassa). Foi por isso que a cidade saiu do contador: o
    Antonio pediu so pais, e cidade ali seria consulta externa por visita
    para preencher uma coluna que ele nao vai olhar.
  * Sem o cabecalho do Cloudflare (acesso direto ao onrender), cai no fuso do
    navegador: 'America/Sao_Paulo' -> BR. Mais grosso, mas nunca zero.
  * Nenhuma API externa, nenhuma consulta por IP, nenhuma chave. Nada para
    expirar, nada para pagar, nada fazendo o Render hibernar esperando
    resposta de terceiro.

O que NUNCA e gravado: o IP do visitante. Ele vira um hash com sal do dia,
serve so para nao contar a mesma pessoa duas vezes na mesma visita, e e
descartado. Nome, e-mail e IP ficam fora do banco.

Gravacao: uma linha por visita em `visitas` — dia, hora, pais, pagina, de
onde veio o clique, aparelho e o hash anonimo do visitante.
"""
import hashlib
import os
from datetime import datetime

from sqlalchemy import Column, DateTime, Index, Integer, String

# Paises que o Cloudflare as vezes devolve e que nao sao pais: XX = nao
# identificado, T1 = Tor, A1/A2/O1 = redes anonimas. Entram como
# "desconhecido" e nao somam no ranking.
_PAIS_INVALIDO = {"", "XX", "T1", "A1", "A2", "O1"}


def criar_modelo(Base):
    """Declara a tabela `visitas` na Base que o main.py ja tem."""

    class Visita(Base):
        __tablename__ = "visitas"
        id = Column(Integer, primary_key=True, autoincrement=True)
        quando = Column(DateTime, default=datetime.utcnow, index=True)
        dia = Column(String(10), index=True)          # 2026-12-10
        site = Column(String(40), index=True)         # global-numerology, VIS...
        pagina = Column(String(200))
        pais = Column(String(2), index=True)          # ISO2: BR, US, JP
        fuso = Column(String(60))
        origem = Column(String(200))                   # de onde veio o clique
        dispositivo = Column(String(10))               # movel / mesa
        visitante = Column(String(32), index=True)     # hash anonimo do dia
        __table_args__ = (
            Index("ix_visitas_site_dia", "site", "dia"),
            Index("ix_visitas_pais_dia", "pais", "dia"),
        )

    return Visita


# ------------------------------------------------------- leitura do pedido

def fuso_para_pais(fuso):
    """Pais pelo fuso do navegador — o fallback quando nao ha Cloudflare.

    'America/Sao_Paulo' -> 'BR'. Um fuso cobre mais de um pais, por isso so
    entra quando o cabecalho nao veio.
    """
    if not fuso:
        return ""
    try:
        from fusos import FUSO_PAIS
    except Exception:
        return ""
    if fuso in FUSO_PAIS:
        return FUSO_PAIS[fuso]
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


def _dispositivo(request):
    ua = (request.headers.get("User-Agent") or "").lower()
    if not ua:
        return ""
    movel = ("mobi" in ua or "android" in ua or "iphone" in ua
             or "ipad" in ua or "tablet" in ua)
    return "movel" if movel else "mesa"


def _origem(request):
    """"De onde veio o clique": o dominio que mandou a visita.

    E o que responde "de onde vem meu trafego" — Google, Instagram, um site
    parceiro. Guardo so o dominio, nunca o caminho da URL, que pode carregar
    dado pessoal.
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
    for marca, nome in (
        ("google.", "google"), ("bing.", "bing"), ("duckduckgo", "duckduckgo"),
        ("yahoo.", "yahoo"), ("yandex", "yandex"), ("baidu.", "baidu"),
        ("facebook", "facebook"), ("instagram", "instagram"),
        ("linkedin", "linkedin"), ("tiktok", "tiktok"), ("youtube", "youtube"),
        ("twitter", "x"), ("x.com", "x"), ("whatsapp", "whatsapp"),
        ("telegram", "telegram"), ("pinterest", "pinterest"),
        ("reddit", "reddit"), ("threads", "threads"),
    ):
        if marca in h:
            return nome
    return h[:200]


def _visitante(request, dia):
    """Hash anonimo do visitante no dia.

    Para nao contar a mesma pessoa duas vezes na mesma visita. O IP nao e
    gravado: entra no hash e e descartado.
    """
    ip = (request.headers.get("CF-Connecting-IP")
          or request.headers.get("True-Client-IP")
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
    return {
        "quando": agora,
        "dia": dia,
        "site": (site or "global-numerology")[:40],
        "pagina": (pagina or "")[:200],
        "pais": _pais(request, fuso_nav)[:2],
        "fuso": (fuso_nav or "")[:60],
        "origem": _origem(request),
        "dispositivo": _dispositivo(request),
        "visitante": _visitante(request, dia),
    }
