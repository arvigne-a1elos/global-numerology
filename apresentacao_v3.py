# -*- coding: utf-8 -*-
"""apresentacao_v3.py — Apresentacao Empresarial A1ELOS, versao VISUAL.

O que muda em relacao aos PDFs que existiam:
  ANTES: 6 paginas de texto corrido (356 palavras/pagina), slides de tabela e
         paragrafo, nenhum grafico, nenhum icone, hierarquia so por negrito.
  AGORA: pagina desenhada — capa com marca, cartoes de KPI com numero grande,
         graficos de barra e de pizza gerados a partir dos MESMOS dados, linha
         de tempo das fases, tabelas com cabecalho e zebra, rodape com DUNS.

NENHUM DADO NOVO. Todo numero e texto vem de apresentacao_textos.CONTEUDO,
que por sua vez vem de PADRAO_PT e apresentacao_traducoes_v2. Este modulo so
desenha.

14 idiomas, incluindo arabe e hebraico (RTL com arabic-reshaper + bidi).
"""

import os
import re
import logging

logger = logging.getLogger("apresentacao_v3")

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
                                Spacer, Table, TableStyle, PageBreak, Image,
                                KeepTogether, Flowable)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Circle, Polygon
from reportlab.graphics.charts.barcharts import VerticalBarChart, HorizontalBarChart
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.legends import Legend

from apresentacao_textos import texto, CONTEUDO

RAIZ = os.path.dirname(os.path.abspath(__file__))

# ===== PALETA =====
NAVY    = colors.HexColor("#14213D")
NAVY2   = colors.HexColor("#1E2F52")
GOLD    = colors.HexColor("#C9A94E")
GOLD_L  = colors.HexColor("#E5CE8A")
GOLD_BG = colors.HexColor("#FBF6E7")
TINTA   = colors.HexColor("#22252B")
CINZA   = colors.HexColor("#6B7280")
CINZA_L = colors.HexColor("#E9EBEF")
BRANCO  = colors.white
VERDE   = colors.HexColor("#2E7D5B")
VERM    = colors.HexColor("#A8433A")

LARG, ALT = A4
MARGEM = 18 * mm

# ===== FONTES =====
_cache_fontes = {}


def _achar(paths):
    for p in paths:
        if p and os.path.exists(p):
            return p
    return None


def _registrar():
    """Registra as fontes uma vez. Devolve dict por idioma."""
    if _cache_fontes:
        return _cache_fontes
    pasta = os.path.join(RAIZ, "static", "fonts")
    cand = {
        "sans": [_achar([os.path.join(pasta, "NotoSans-Regular.ttf")]),
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
        "sansb": [_achar([os.path.join(pasta, "NotoSans-Bold.ttf")]),
                  "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
        "ar": [_achar([os.path.join(pasta, "NotoNaskhArabic-Regular.ttf")])],
        "he": [_achar([os.path.join(pasta, "NotoSansHebrew-Regular.ttf")])],
        "cjk": ["/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
                "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
                "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf"],
    }
    nomes = {}
    for k, lista in cand.items():
        p = _achar(lista)
        if not p:
            nomes[k] = None
            continue
        n = "A1_" + k
        try:
            if p.lower().endswith(".ttc"):
                pdfmetrics.registerFont(TTFont(n, p, subfontIndex=0))
            else:
                pdfmetrics.registerFont(TTFont(n, p))
            nomes[k] = n
        except Exception as e:
            logger.warning("fonte %s falhou: %s", k, e)
            nomes[k] = None
    nomes["sans"] = nomes.get("sans") or "Helvetica"
    nomes["sansb"] = nomes.get("sansb") or "Helvetica-Bold"

    # ARMADILHA (ja registrada na memoria): registerFont NAO BASTA.
    # `Paragraph` resolve a familia por ps2tt() e, sem registerFontFamily,
    # estoura "Can't map determine family/bold/italic". Foi o que quebrou
    # _solucao, _roteiro e _negocio — todo paragrafo com fonte propria.
    for regular, bold in ((nomes.get("sans"), nomes.get("sansb")),
                          (nomes.get("ar"), nomes.get("ar")),
                          (nomes.get("he"), nomes.get("he")),
                          (nomes.get("cjk"), nomes.get("cjk"))):
        if not regular:
            continue
        b = bold or regular
        for fam in {regular, b}:
            try:
                pdfmetrics.registerFontFamily(fam, normal=regular, bold=b,
                                              italic=regular, boldItalic=b)
            except Exception as e:
                logger.warning("registerFontFamily %s: %s", fam, e)
    _cache_fontes.update(nomes)
    return _cache_fontes


def _fontes(lang):
    f = _registrar()
    if lang == "ar" and f.get("ar"):
        return f["ar"], f["ar"], True
    if lang == "he" and f.get("he"):
        return f["he"], f["he"], True
    if lang in ("ja", "zh") and f.get("cjk"):
        return f["cjk"], f["cjk"], False
    return f["sans"], f["sansb"], False


def _rtl(t):
    """Reordena o texto arabe/hebraico para a ordem visual correta."""
    if not t:
        return t
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        return get_display(arabic_reshaper.reshape(str(t)))
    except Exception:
        return str(t)


def T(lang, *chaves, padrao=""):
    """Le o texto SEM converter para RTL.

    DEFEITO QUE ISTO CORRIGE: T() aplicava _rtl e P() aplicava _rtl de novo.
    Como a inversao bidi nao e idempotente, a segunda chamada desfazia a
    primeira e o arabe saia com as letras na ordem errada. A conversao agora
    acontece em UM lugar so: P() (e explicitamente nos desenhos de grafico).
    """
    return texto(lang, *chaves, padrao=padrao)


def esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


# ===== ESTILOS =====
def _est(lang, tam, cor=TINTA, bold=False, al=None, leading=None):
    reg, bld, rtl = _fontes(lang)
    if al is None:
        al = TA_RIGHT if rtl else TA_LEFT
    return ParagraphStyle(
        "s", fontName=(bld if bold else reg), fontSize=tam,
        leading=leading or tam * 1.35, textColor=cor, alignment=al,
        spaceAfter=0, spaceBefore=0)


_ALINHAMENTOS = (TA_LEFT, TA_RIGHT, TA_CENTER, TA_JUSTIFY)


def P(lang, txt, tam=9, cor=TINTA, bold=False, al=None, leading=None):
    """Paragrafo com protecao contra alinhamento invalido.

    DEFEITO QUE ISTO CORRIGE: chamadas com seis posicionais (lang, txt, tam,
    cor, bold, leading) passavam o `leading` no lugar de `al`. O numero caia
    em style.alignment, nenhum ramo do drawPara casava e o ReportLab estourava
    `UnboundLocalError: dpl` — sem dizer qual paragrafo. Agora, se `al` nao for
    um alinhamento valido, ele vira leading e o alinhamento fica no padrao do
    idioma (direita em RTL).
    """
    if al is not None and al not in _ALINHAMENTOS:
        if leading is None:
            leading = al
        al = None
    return Paragraph(_rtl(txt) if isinstance(txt, str) and _fontes(lang)[2] else str(txt),
                     _est(lang, tam, cor, bold, al, leading))


# ===== ELEMENTOS DESENHADOS =====
class Faixa(Flowable):
    """Faixa horizontal: barra de destaque + titulo de secao."""

    def __init__(self, lang, titulo, sub="", cor=GOLD):
        Flowable.__init__(self)
        self.lang, self.titulo, self.sub, self.cor = lang, titulo, sub, cor
        self.h = 0

    def wrap(self, aw, ah):
        self.aw = aw
        self.h = (16 if self.sub else 9) * mm
        return aw, self.h

    def draw(self):
        c = self.canv
        rtl = _fontes(self.lang)[2]
        x0 = 0
        if rtl:
            x0 = self.aw - 3 * mm
            c.setFillColor(self.cor)
            c.rect(self.aw - 1.2 * mm, 0, 1.2 * mm, self.h - 2, fill=1, stroke=0)
        else:
            c.setFillColor(self.cor)
            c.rect(0, 0, 1.2 * mm, self.h - 2, fill=1, stroke=0)
            x0 = 3.5 * mm
        reg, bld, _ = _fontes(self.lang)
        c.setFillColor(NAVY)
        c.setFont(bld, 15)
        t = _rtl(self.titulo) if rtl else self.titulo
        if rtl:
            c.drawRightString(self.aw - 3.5 * mm, self.h - 6 * mm, t)
        else:
            c.drawString(x0, self.h - 6 * mm, t)
        if self.sub:
            c.setFont(reg, 8.6)
            c.setFillColor(CINZA)
            s = _rtl(self.sub) if rtl else self.sub
            if rtl:
                c.drawRightString(self.aw - 3.5 * mm, self.h - 12 * mm, s)
            else:
                c.drawString(x0, self.h - 12 * mm, s)


def cartao_kpi(lang, numero, rotulo, largura, cor=GOLD, alto=17 * mm):
    """Cartao com numero grande em cima e rotulo embaixo."""
    reg, bld, rtl = _fontes(lang)
    n = Table([[P(lang, esc(numero), 19, NAVY, True, TA_CENTER, 21)]],
              colWidths=[largura], rowHeights=[alto * 0.58])
    n.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 2),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                           ("TOPPADDING", (0, 0), (-1, -1), 2),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    r = Table([[P(lang, esc(rotulo), 7.4, CINZA, False, TA_CENTER, 9)]],
              colWidths=[largura], rowHeights=[alto * 0.42])
    r.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 3),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                           ("TOPPADDING", (0, 0), (-1, -1), 0),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    t = Table([[n], [r]], colWidths=[largura], rowHeights=[alto * 0.58, alto * 0.42])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BRANCO),
        ("BOX", (0, 0), (-1, -1), 0.8, CINZA_L),
        ("LINEABOVE", (0, 0), (-1, 0), 2.2, cor),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    return t


def cartao(lang, titulo, corpo, largura, cor=GOLD, tam_t=9.2, tam_c=7.8):
    """Cartao branco com barra colorida em cima."""
    reg, bld, rtl = _fontes(lang)
    linhas = [[P(lang, esc(titulo), tam_t, NAVY, True, None, tam_t * 1.3)]]
    if corpo:
        linhas.append([P(lang, esc(corpo), tam_c, CINZA, False, None, tam_c * 1.4)])
    larguras = [largura]
    alturas = [tam_t * 1.5] + ([tam_c * 1.5 + (len(str(corpo)) // int(largura / (tam_c * 0.52))) * tam_c * 1.4]
                               if corpo else [])
    t = Table(linhas, colWidths=larguras, rowHeights=alturas)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BRANCO),
        ("BOX", (0, 0), (-1, -1), 0.7, CINZA_L),
        ("LINEABOVE", (0, 0), (-1, 0), 2.4, cor),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def _num_br(s):
    """Extrai o numero de textos como 'R$ 318k', 'US$ 6,8 tri', 'R$ 9,6M', '87%'.

    DEFEITO QUE ISTO CORRIGE: a versao anterior tinha ramos separados para
    'com virgula', 'com ponto' e 'sem separador', e os ramos de virgula
    retornavam ANTES de aplicar o multiplicador. Entao 'R$ 9,6M' virava 9.6 e
    'R$ 1,20M' virava 1.2 — o grafico das projecoes saia praticamente plano.
    """
    if s is None:
        return None
    t = str(s).strip()
    m = re.search(r"(-?[\d][\d.,]*)\s*(tri|bi|mi|[kKmMbB])?", t)
    if not m:
        return None
    bruto = m.group(1)
    suf = (m.group(2) or "").lower()
    # normaliza o separador decimal: o ultimo grupo de 1-2 digitos apos
    # . ou , e decimal; o resto e separador de milhar
    bruto = bruto.replace(" ", "")
    if "," in bruto and "." in bruto:
        if bruto.rfind(",") > bruto.rfind("."):
            bruto = bruto.replace(".", "").replace(",", ".")
        else:
            bruto = bruto.replace(",", "")
    elif "," in bruto:
        dec = bruto.split(",")[-1]
        bruto = (bruto.replace(",", ".") if len(dec) <= 2
                 else bruto.replace(",", ""))
    elif "." in bruto:
        dec = bruto.split(".")[-1]
        if len(dec) == 3 and bruto.count(".") >= 1 and len(bruto.replace(".", "")) > 3:
            bruto = bruto.replace(".", "")
    try:
        v = float(bruto)
    except Exception:
        return None
    mult = {"k": 1e3, "m": 1e6, "b": 1e9, "tri": 1e12, "bi": 1e9, "mi": 1e6}.get(suf)
    if mult:
        v *= mult
    return v


def _fmt(v):
    """Formata o rotulo do valor no grafico.

    Antes abreviava 1.528 como '2k' e 1.184 como '1k': no grafico de idiomas
    (que e contagem de falantes em milhoes) a abreviacao destruia a leitura.
    Agora, abaixo de 100 mil, mostra o numero inteiro com separador de milhar.
    """
    if v is None:
        return ""
    if v >= 1e9:
        return "%.1fB" % (v / 1e9)
    if v >= 1e6:
        return "%.1fM" % (v / 1e6)
    if v >= 1e5:
        return "%.0fk" % (v / 1e3)
    v = int(round(v))
    # separador de milhar no padrao pt: 1.528
    return ("%d" % v) if v < 1000 else ("{:,}".format(v).replace(",", "."))


def graf_barras_h(lang, pares, largura, alto, cor=NAVY2, destaque=None):
    """Barras horizontais desenhadas a mao.

    POR QUE NAO USO HorizontalBarChart: as classes de grafico do ReportLab
    reordenam e colapsam categorias quando sao muitas (14 idiomas), e os
    rotulos saiam trocados em relacao as barras. Desenhando cada retangulo eu
    controlo a ordem, o comprimento e a posicao do valor — o grafico fica
    exatamente igual aos dados.
    """
    reg, bld, rtl = _fontes(lang)
    dados = []
    for rot, val in pares:
        v = _num_br(val)
        if v is None:
            continue
        dados.append((str(rot), v))
    if not dados:
        return Spacer(1, 1)

    n = len(dados)
    altura_linha = alto / float(n)
    rot_w = 74                      # largura reservada ao rotulo
    val_w = 34                      # largura reservada ao valor
    barra_max = largura - rot_w - val_w - 6
    maxv = max(v for _, v in dados) or 1
    esp = min(3.2, altura_linha * 0.34)
    alt_barra = altura_linha - esp

    d = Drawing(largura, alto)
    for i, (rot, v) in enumerate(dados):
        y = alto - (i + 1) * altura_linha + esp / 2
        comp = barra_max * (v / maxv)
        c = GOLD if (destaque is not None and i == destaque) else cor
        # barra
        d.add(Rect(rot_w, y, max(1.2, comp), alt_barra, fillColor=c,
                   strokeColor=None))
        # rotulo do idioma
        t = _rtl(rot) if rtl else rot
        d.add(String(rot_w - 5, y + alt_barra * 0.26, t, fontName=reg,
                     fontSize=7.2, fillColor=TINTA, textAnchor="end"))
        # valor na ponta
        d.add(String(rot_w + comp + 4, y + alt_barra * 0.26, _fmt(v),
                     fontName=bld, fontSize=6.8, fillColor=CINZA))
    # eixo vertical fino
    d.add(Line(rot_w - 1, 0, rot_w - 1, alto, strokeColor=CINZA_L, strokeWidth=0.5))
    return d


def graf_barras_v_agrupadas(lang, categorias, serie1, serie2, largura, alto,
                            nome1="", nome2=""):
    """Duas series por categoria (conservador x otimista)."""
    reg, bld, rtl = _fontes(lang)
    if not categorias:
        return Spacer(1, 1)
    d = Drawing(largura, alto)
    ch = VerticalBarChart()
    ch.x, ch.y = 40, 26
    ch.width = largura - 56
    ch.height = alto - 40
    ch.data = [serie1, serie2]
    ch.categoryAxis.categoryNames = [_rtl(c) for c in categorias] if rtl else categorias
    ch.categoryAxis.labels.fontName = reg
    ch.categoryAxis.labels.fontSize = 7.2
    ch.categoryAxis.strokeColor = CINZA_L
    ch.valueAxis.labels.fontName = reg
    ch.valueAxis.labels.fontSize = 6.6
    ch.valueAxis.labels.fillColor = CINZA
    ch.valueAxis.strokeColor = CINZA_L
    ch.valueAxis.gridStrokeColor = CINZA_L
    ch.valueAxis.gridStrokeWidth = 0.4
    ch.valueAxis.visibleGrid = True
    ch.valueAxis.valueMin = 0
    # valores do eixo em forma curta (2M, 10M) em vez de 5000000
    ch.valueAxis.labelTextFormat = lambda v: _fmt(v)
    ch.bars[0].fillColor = NAVY2
    ch.bars[1].fillColor = GOLD
    ch.bars[0].strokeColor = None
    ch.bars[1].strokeColor = None
    ch.barWidth = 9
    ch.groupSpacing = 6
    d.add(ch)
    # legenda
    lx = ch.x
    ly = 8
    d.add(Rect(lx, ly, 7, 6, fillColor=NAVY2, strokeColor=None))
    d.add(String(lx + 10, ly + 1.2, _rtl(nome1) if rtl else nome1,
                 fontName=reg, fontSize=6.8, fillColor=TINTA))
    d.add(Rect(lx + 10 + 62, ly, 7, 6, fillColor=GOLD, strokeColor=None))
    d.add(String(lx + 20 + 62, ly + 1.2, _rtl(nome2) if rtl else nome2,
                 fontName=reg, fontSize=6.8, fillColor=TINTA))
    return d


def graf_pizza(lang, pares, largura, alto):
    """Pizza com legenda ao lado, a partir de [('B2C — 14 Idiomas', '...60%'), ...]."""
    reg, bld, rtl = _fontes(lang)
    itens = []
    for rot, desc in pares:
        # A PARTICIPACAO e o numero depois de 'Participação:'. Pegar o primeiro
        # percentual do texto lia '10% a 50% conforme volume' e desenhava B2B
        # com 10% em vez de 25%.
        m = re.search(r"Participa[çc][ãa]o:\s*(\d{1,3})\s*%", str(desc), re.I)
        if not m:
            m = re.search(r"(\d{1,3})\s*%", str(desc))
        if not m:
            continue
        itens.append((str(rot).split("—")[0].strip(), int(m.group(1))))
    if not itens:
        return Spacer(1, 1)
    d = Drawing(largura, alto)
    p = Pie()
    p.x, p.y = 6, alto * 0.16
    p.width = p.height = alto * 0.68
    p.data = [v for _, v in itens]
    p.labels = None
    p.slices.strokeColor = BRANCO
    p.slices.strokeWidth = 1.4
    cores = [NAVY2, GOLD, VERDE, CINZA]
    for i in range(len(itens)):
        p.slices[i].fillColor = cores[i % len(cores)]
    d.add(p)
    # legenda
    lx = alto * 0.78
    ly = alto - 14
    for i, (nome, v) in enumerate(itens):
        d.add(Rect(lx, ly, 6.5, 6.5, fillColor=cores[i % len(cores)], strokeColor=None))
        txt = "%s — %d%%" % (nome, v)
        d.add(String(lx + 10, ly + 1, _rtl(txt) if rtl else txt,
                     fontName=reg, fontSize=7.4, fillColor=TINTA))
        ly -= 11
    return d


def linha_tempo(lang, fases, largura, alto):
    """Fases em sequencia, com marcador circular e texto abaixo."""
    reg, bld, rtl = _fontes(lang)
    n = len(fases)
    if not n:
        return Spacer(1, 1)
    d = Drawing(largura, alto)
    passo = largura / n
    y = alto - 12
    d.add(Line(6, y, largura - 6, y, strokeColor=GOLD, strokeWidth=1.6))
    for i, (tit, desc) in enumerate(fases):
        cx = passo * i + passo / 2
        d.add(Circle(cx, y, 5.2, fillColor=GOLD, strokeColor=BRANCO, strokeWidth=1.6))
        d.add(String(cx, y - 2.2, str(i + 1), fontName=bld, fontSize=6.5,
                     fillColor=BRANCO, textAnchor="middle"))
        t = str(tit).split("·")[-1].strip() if "·" in str(tit) else str(tit)
        d.add(String(cx, y - 14, _rtl(t) if rtl else t, fontName=bld, fontSize=6.8,
                     fillColor=NAVY, textAnchor="middle"))
    return d


# ===== DOCUMENTO =====
class Doc(BaseDocTemplate):
    def __init__(self, caminho, lang, **kw):
        self.lang = lang
        # usa LARG/ALT do modulo, que _paisagem() troca para os slides
        # topo maior: faixa com as DUAS logos (A1ELOS a esquerda, Global
        # Numerology a direita). Antonio, 08/12: a logo do site tem de estar
        # no topo dos PDFs empresariais, a direita do titulo.
        BaseDocTemplate.__init__(self, caminho, pagesize=(LARG, ALT),
                                 leftMargin=MARGEM, rightMargin=MARGEM,
                                 topMargin=30 * mm, bottomMargin=16 * mm, **kw)
        f = Frame(MARGEM, 16 * mm, LARG - 2 * MARGEM, ALT - 30 * mm - 16 * mm, id="f")
        self.addPageTemplates([PageTemplate(id="p", frames=[f], onPage=self._pagina)])

    def _pagina(self, c, doc):
        self._topo(c, doc)
        self._rodape(c, doc)

    def _topo(self, c, doc):
        """Faixa do topo: A1ELOS a esquerda, Global Numerology a direita."""
        if doc.page == 1:
            return                      # a capa ja traz a marca grande
        c.saveState()
        _reg, _bld, _rtl = _fontes(self.lang)
        y = ALT - 20 * mm
        alt_logo = 13 * mm

        # A1ELOS (esquerda)
        pa = os.path.join(RAIZ, "static", "A1ELOS-logo-pequeno.png")
        if os.path.exists(pa):
            try:
                c.drawImage(pa, MARGEM, y - 3.4 * mm, width=alt_logo,
                            height=alt_logo, mask="auto")
            except Exception:
                pass

        # Global Numerology (direita) — a logo que faltava
        pg = os.path.join(RAIZ, "static", "gn-logo-pequeno.png")
        if os.path.exists(pg):
            try:
                c.drawImage(pg, LARG - MARGEM - alt_logo, y - 3.4 * mm,
                            width=alt_logo, height=alt_logo, mask="auto")
            except Exception:
                pass

        # nomes discretos ao lado de cada logo
        c.setFont(_reg, 6.4)
        c.setFillColor(CINZA)
        c.drawString(MARGEM + alt_logo + 2.5 * mm, y + 1.2 * mm, "A1ELOS")
        c.drawRightString(LARG - MARGEM - alt_logo - 2.5 * mm, y + 1.2 * mm,
                          "Global Numerology")
        c.setStrokeColor(CINZA_L)
        c.setLineWidth(0.5)
        c.line(MARGEM, ALT - 25 * mm, LARG - MARGEM, ALT - 25 * mm)
        c.restoreState()

    def _rodape(self, c, doc):
        """Rodape enxuto: fio, contatos a esquerda, numeracao a direita.

        As DUAS marcas ficam no topo (A1ELOS a esquerda, Global Numerology a
        direita). Repetir a marca aqui embaixo era ruido.
        """
        c.saveState()
        reg, bld, _ = _fontes(self.lang)
        y = 10 * mm
        c.setStrokeColor(CINZA_L)
        c.setLineWidth(0.6)
        c.line(MARGEM, y + 4.5 * mm, LARG - MARGEM, y + 4.5 * mm)

        contato = "a1elos.consultoria@gmail.com · contato@a1elos.com · www.a1elos.com"
        c.setFont(reg, 6.4)
        c.setFillColor(CINZA)
        c.drawString(MARGEM, y, contato)

        total = getattr(doc, "_total_paginas", None) or doc.page
        c.setFont(bld, 7.2)
        c.setFillColor(GOLD)
        c.drawRightString(LARG - MARGEM, y, "%02d-%02d" % (doc.page, total))

        duns = "DUNS 942242668 · CONFIDENCIAL · 2026"
        c.setFont(reg, 5.6)
        c.setFillColor(CINZA)
        c.drawCentredString(LARG / 2.0, y, duns)
        c.restoreState()


def _logo(largura):
    # usa a versao reduzida: o A1ELOS.png original tem 2260x2297 e 7 MB, e
    # embutido em cada PDF fazia o arquivo passar de 8 MB. A reduzida tem
    # 394x400 e 147 KB, indistinguivel a 17 mm.
    p = os.path.join(RAIZ, "static", "A1ELOS-logo-pequeno.png")
    if not os.path.exists(p):
        p = os.path.join(RAIZ, "static", "A1ELOS.png")
    if not os.path.exists(p):
        return Spacer(1, 1)
    try:
        return Image(p, width=largura, height=largura)
    except Exception:
        return Spacer(1, 1)


def _fio(lang, espaco=5):
    """Linha fina de separacao entre blocos.

    Antonio (08/12): "aproximar as informacoes com algum tipo de linha de
    separacao". Em vez de empurrar cada bloco para uma folha nova, os blocos
    afins ficam na mesma folha, separados por este fio.
    """
    from reportlab.platypus import Flowable

    class _Fio(Flowable):
        def wrap(self, aw, ah):
            self.aw = aw
            return aw, espaco * 2 + 0.6

        def draw(self):
            self.canv.setStrokeColor(colors.HexColor("#D8DBE2"))
            self.canv.setLineWidth(0.5)
            self.canv.line(0, espaco, self.aw, espaco)

    return _Fio()


def _capa(lang):
    reg, bld, rtl = _fontes(lang)
    f = []
    # faixa navy desenhada como tabela de fundo
    cab = Table([[
        _logo(17 * mm),
        Table([[P(lang, esc(T(lang, "capa_titulo", "titulo")), 20, BRANCO, True, None, 23)],
               [P(lang, esc(T(lang, "capa_sub", "subtitulo")), 10.5, GOLD_L, False, None, 13)]],
              colWidths=[112 * mm])
    ]], colWidths=[22 * mm, 114 * mm], rowHeights=[24 * mm])
    cab.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (0, 0), "CENTER"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    f.append(cab)
    f.append(Spacer(1, 8))
    f.append(P(lang, esc(T(lang, "capa_nota")), 10, NAVY, True))
    f.append(Spacer(1, 2))
    f.append(P(lang, esc(T(lang, "capa_conf")), 8, CINZA))
    f.append(Spacer(1, 10))

    # KPIs da capa
    kpis = T(lang, "sobre_kpis") or []
    cel = []
    larg = (LARG - 2 * MARGEM - 9) / 4
    for k, v in (kpis[:4] if kpis else []):
        cel.append(cartao_kpi(lang, str(k), str(v), larg))
    if cel:
        t = Table([cel], colWidths=[larg] * len(cel))
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("LEFTPADDING", (0, 0), (-1, -1), 1.5),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 1.5),
                               ("TOPPADDING", (0, 0), (-1, -1), 0),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
        f.append(t)
    f.append(Spacer(1, 8))
    f.append(P(lang, esc(T(lang, "capa_linha")), 7.6, CINZA))
    return f


def _sumario(lang):
    f = [Faixa(lang, T(lang, "sumario_titulo", "sum_titulo"))]
    f.append(Spacer(1, 4))
    intro = T(lang, "sumario_intro", "sum_intro")
    if intro:
        f.append(P(lang, esc(intro), 8.8, CINZA, leading=12))
        f.append(Spacer(1, 7))
    itens = T(lang, "sumario_cards", "sum_itens") or []
    larg = (LARG - 2 * MARGEM - 12) / 2
    linhas = []
    for i in range(0, len(itens), 2):
        par = []
        for j in (i, i + 1):
            if j < len(itens):
                it = itens[j]
                num, tit, sub = (list(it) + ["", "", ""])[:3] if isinstance(it, (list, tuple)) else ("", str(it), "")
                par.append(cartao(lang, "%s  %s" % (num, tit), sub, larg))
            else:
                par.append("")
        linhas.append(par)
    if linhas:
        t = Table(linhas, colWidths=[larg, larg])
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("LEFTPADDING", (0, 0), (-1, -1), 3),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                               ("TOPPADDING", (0, 0), (-1, -1), 3),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
        f.append(t)
    return f


def _sobre(lang):
    f = [Faixa(lang, T(lang, "sobre_titulo"))]
    f.append(Spacer(1, 4))
    txt = T(lang, "sobre_texto")
    if txt:
        f.append(P(lang, esc(txt), 9, TINTA, leading=13))
        f.append(Spacer(1, 7))
    kpis = T(lang, "sobre_kpis", "sobre_metricas") or []
    if kpis:
        larg = (LARG - 2 * MARGEM - 9) / 4
        cel = [cartao_kpi(lang, str(k), str(v), larg) for k, v in kpis[:4]]
        t = Table([cel], colWidths=[larg] * len(cel))
        t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 1.5),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 1.5),
                               ("TOPPADDING", (0, 0), (-1, -1), 0),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
        f.append(t)
        f.append(Spacer(1, 8))
    duns = T(lang, "sobre_duns")
    if duns:
        caixa = Table([[P(lang, esc(duns), 8.4, NAVY, leading=12)]],
                      colWidths=[LARG - 2 * MARGEM])
        caixa.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), GOLD_BG),
                                   ("BOX", (0, 0), (-1, -1), 0.4, GOLD_L),
                                   ("LEFTPADDING", (0, 0), (-1, -1), 8),
                                   ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                                   ("TOPPADDING", (0, 0), (-1, -1), 7),
                                   ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
        f.append(caixa)
    return f


def _mercado(lang):
    f = [Faixa(lang, T(lang, "mercado_titulo"))]
    f.append(Spacer(1, 4))
    txt = T(lang, "mercado_texto")
    if txt:
        f.append(P(lang, esc(txt), 9, TINTA, leading=13))
        f.append(Spacer(1, 7))
    cards = T(lang, "mercado_cards") or []
    if cards:
        larg = (LARG - 2 * MARGEM - 9) / 2
        linhas = []
        for i in range(0, len(cards), 2):
            par = []
            for j in (i, i + 1):
                if j < len(cards):
                    k, v = (list(cards[j]) + ["", ""])[:2]
                    par.append(cartao_kpi(lang, "", str(k), larg, alto=6 * mm))
                    # numero grande extraido do texto quando houver
                    par.append("")
                else:
                    par.append("")
            if par:
                linhas.append(par)
        # cartoes 2x2: titulo + descricao
        grid = []
        for i in range(0, len(cards), 2):
            par = []
            for j in (i, i + 1):
                if j < len(cards):
                    k, v = (list(cards[j]) + ["", ""])[:2]
                    par.append(cartao(lang, str(k), str(v), larg, tam_t=9.5, tam_c=8))
                else:
                    par.append("")
            grid.append(par)
        t = Table(grid, colWidths=[larg, larg])
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("LEFTPADDING", (0, 0), (-1, -1), 3),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                               ("TOPPADDING", (0, 0), (-1, -1), 3),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
        f.append(t)
    # SEM grafico aqui de proposito: os quatro cartoes misturam unidades
    # (US$ tri, US$ bi, % de CAGR, % de usuarios). Comparar grandezas
    # diferentes numa mesma barra produz um grafico que mente — "US$ 6,8 tri"
    # ao lado de "74%" vira 6800B contra 74. Onde a unidade e unica (idiomas,
    # projecoes) ha grafico; aqui, cartoes.
    return f


def _alcance(lang):
    f = [Faixa(lang, T(lang, "alcance_titulo"))]
    f.append(Spacer(1, 4))
    txt = T(lang, "alcance_texto")
    if txt:
        f.append(P(lang, esc(txt), 8.8, CINZA, leading=12))
        f.append(Spacer(1, 6))
    linhas = T(lang, "linhas_idiomas") or []
    if linhas:
        pares = [(str(x[0]), str(x[1])) for x in linhas if len(x) >= 2]
        _alt = max(64, 6.0 * len(pares) + 16)
        f.append(graf_barras_h(lang, pares, LARG - 2 * MARGEM - 10, _alt, destaque=0))
        f.append(Spacer(1, 3))
        tot = T(lang, "total_linha") or "TOTAL"
        dado = T(lang, "total_dado") or ""
        f.append(P(lang, "%s: %s" % (esc(tot), esc(dado)), 9, NAVY, True))
    return f


def _problema(lang):
    f = [Faixa(lang, T(lang, "problema_titulo"))]
    f.append(Spacer(1, 4))
    esq_t = T(lang, "problema_col_esq_titulo")
    dir_t = T(lang, "problema_col_dir_titulo")
    esq = T(lang, "problema_col_esq") or []
    dir_txt = T(lang, "problema_col_dir")
    larg = (LARG - 2 * MARGEM - 10) / 2
    ce = [P(lang, esc(esq_t), 9.5, VERM, True)]
    ce.append(Spacer(1, 4))
    for it in esq[:4]:
        _l = (list(it) + ["", ""])
        tit, desc = _l[0], _l[1]
        ce.append(P(lang, "<b>%s</b>" % esc(tit), 8.4, NAVY))
        ce.append(P(lang, esc(desc), 7.8, CINZA, leading=10.5))
        ce.append(Spacer(1, 4))
    cd = [P(lang, esc(dir_t), 9.5, NAVY, True)]
    cd.append(Spacer(1, 4))
    if dir_txt:
        cd.append(P(lang, esc(dir_txt), 8.2, CINZA, leading=11.5))
    t = Table([[ce, cd]], colWidths=[larg, larg])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (0, 0), (0, 0), 8),
                           ("RIGHTPADDING", (0, 0), (0, 0), 8),
                           ("LEFTPADDING", (1, 0), (1, 0), 8),
                           ("RIGHTPADDING", (1, 0), (1, 0), 8),
                           ("TOPPADDING", (0, 0), (-1, -1), 8),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                           ("BACKGROUND", (0, 0), (0, 0), colors.HexColor("#FBF1F0")),
                           ("BACKGROUND", (1, 0), (1, 0), GOLD_BG),
                           ]))
    f.append(t)
    dest = T(lang, "problema_destaque")
    if dest:
        f.append(Spacer(1, 8))
        c = Table([[P(lang, esc(dest), 8.8, BRANCO, True, leading=12)]],
                  colWidths=[LARG - 2 * MARGEM])
        c.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NAVY),
                               ("LEFTPADDING", (0, 0), (-1, -1), 9),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                               ("TOPPADDING", (0, 0), (-1, -1), 8),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
        f.append(c)
    return f


def _solucao(lang):
    f = [Faixa(lang, T(lang, "solucao_titulo"))]
    f.append(Spacer(1, 4))
    txt = T(lang, "solucao_texto")
    if txt:
        f.append(P(lang, esc(txt), 8.8, CINZA, leading=12))
        f.append(Spacer(1, 7))
    cols = T(lang, "solucao_colunas") or []
    if cols:
        larg = (LARG - 2 * MARGEM - 12) / 3
        cel = []
        for i, it in enumerate(cols[:3]):
            _l2 = (list(it) + ["", ""])
            tit, desc = _l2[0], _l2[1]
            reg, bld, rtl = _fontes(lang)
            corpo = Table([[P(lang, "%d" % (i + 1), 17, GOLD, True, TA_CENTER, 19)],
                           [P(lang, esc(tit), 8.8, NAVY, True, None, 11)],
                           [P(lang, esc(desc), 7.4, CINZA, None, 10)]],
                          colWidths=[larg - 6])
            cel.append(corpo)
        t = Table([cel], colWidths=[larg] * len(cel))
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("ALIGN", (0, 0), (-1, 0), "CENTER"),
                               ("BOX", (0, 0), (-1, -1), 0.7, CINZA_L),
                               ("INNERGRID", (0, 0), (-1, -1), 0.7, CINZA_L),
                               ("BACKGROUND", (0, 0), (-1, -1), BRANCO),
                               ("LEFTPADDING", (0, 0), (-1, -1), 8),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                               ("TOPPADDING", (0, 0), (-1, -1), 9),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 9)]))
        f.append(t)
    return f


def _tabela_estilo(lang, dados, larguras=None, tam=7.6, alinha_num=True):
    """Tabela com cabecalho navy, zebra e bordas finas."""
    reg, bld, rtl = _fontes(lang)
    if not dados:
        return Spacer(1, 1)
    linhas = []
    for i, row in enumerate(dados):
        cels = []
        for j, v in enumerate(row):
            # DEFEITO CORRIGIDO: o cabecalho ficava a esquerda e os numeros
            # a direita, entao a coluna parecia vazia (o leitor via o titulo
            # longe do valor). Cabecalho e dado agora usam o MESMO alinhamento.
            al = None
            if alinha_num and j > 0:
                al = TA_RIGHT if not rtl else TA_LEFT
            cels.append(P(lang, esc(v), tam, BRANCO if i == 0 else TINTA,
                          i == 0, al, tam * 1.35))
        linhas.append(cels)
    larg = larguras or [None] * len(dados[0])
    total = LARG - 2 * MARGEM
    if larguras and len(larguras) == len(dados[0]) and all(larguras):
        colw = [total * x / 100 for x in larguras]
    else:
        colw = [total / len(dados[0])] * len(dados[0])
    t = Table(linhas, colWidths=colw, repeatRows=1)
    est = [("BACKGROUND", (0, 0), (-1, 0), NAVY),
           ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
           ("GRID", (0, 0), (-1, -1), 0.4, CINZA_L),
           ("LEFTPADDING", (0, 0), (-1, -1), 5),
           ("RIGHTPADDING", (0, 0), (-1, -1), 5),
           ("TOPPADDING", (0, 0), (-1, -1), 4),
           ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
    for i in range(1, len(linhas)):
        if i % 2 == 0:
            est.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F7F8FA")))
    t.setStyle(TableStyle(est))
    return t


def _projecoes(lang):
    f = [Faixa(lang, T(lang, "projecoes_curto_titulo", "projecoes_titulo"))]
    f.append(Spacer(1, 4))
    txt = T(lang, "projecoes_curto_texto", "projecoes_texto")
    if txt:
        f.append(P(lang, esc(txt), 8.6, CINZA, leading=12))
        f.append(Spacer(1, 7))
    tab = T(lang, "projecoes_curto_tabela", "projecoes") or []
    cats, s1, s2 = [], [], []
    for row in tab:
        if len(row) >= 3:
            cats.append(str(row[0]))
            s1.append(_num_br(row[1]) or 0)
            s2.append(_num_br(row[2]) or 0)
    if cats:
        nome1 = T(lang, "graf_cons") or ""
        nome2 = T(lang, "graf_otim") or ""
        f.append(graf_barras_v_agrupadas(lang, cats, s1, s2,
                                         LARG - 2 * MARGEM - 10, 62,
                                         nome1, nome2))
        f.append(Spacer(1, 6))
        cab = T(lang, "projecoes_header") or ["", "", ""]
        dados = [list(cab)] + [list(r) for r in tab]
        f.append(_tabela_estilo(lang, dados, [25, 37, 38]))
    return f


def _tracao(lang):
    f = [Faixa(lang, T(lang, "tracao_titulo"))]
    f.append(Spacer(1, 8))
    kpis = T(lang, "tracao_kpis", "tracao_metricas") or []
    if kpis:
        larg = (LARG - 2 * MARGEM - 12) / 4
        cel = [cartao_kpi(lang, str(k), str(v), larg, alto=20 * mm) for k, v in kpis[:4]]
        t = Table([cel], colWidths=[larg] * len(cel))
        t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 2),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 2)]))
        f.append(t)
    return f


def _roteiro(lang):
    f = [Faixa(lang, T(lang, "roteiro_titulo"))]
    f.append(Spacer(1, 4))
    txt = T(lang, "roteiro_texto")
    if txt:
        f.append(P(lang, esc(txt), 8.8, CINZA, leading=12))
        f.append(Spacer(1, 10))
    fases = T(lang, "roteiro_itens", "roteiro_fases") or []
    if fases:
        f.append(linha_tempo(lang, fases, LARG - 2 * MARGEM - 10, 30))
        f.append(Spacer(1, 6))
        larg = (LARG - 2 * MARGEM - 12) / max(len(fases), 1)
        cel = []
        for _f in fases:
            _fl = (list(_f) + ["", ""])
            tit, desc = _fl[0], _fl[1]
            t2 = str(tit).split("·")[-1].strip() if "·" in str(tit) else str(tit)
            cel.append(Table([[P(lang, esc(t2), 8, NAVY, True, None, 10)],
                              [P(lang, esc(desc), 6.8, CINZA, None, 9)]],
                             colWidths=[larg - 8]))
        t = Table([cel], colWidths=[larg] * len(cel))
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("LEFTPADDING", (0, 0), (-1, -1), 4),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                               ("TOPPADDING", (0, 0), (-1, -1), 0)]))
        f.append(t)
    return f


def _negocio(lang):
    f = [Faixa(lang, T(lang, "negocio_titulo", "modelo_titulo"))]
    f.append(Spacer(1, 6))
    cols = T(lang, "negocio_colunas", "modelo_itens") or []
    if cols:
        # Antonio (08/12): a pizza deve ocupar espaco similar ao das tabelas,
        # para ressaltar os dados. Antes eram 86x52pt num canto.
        _larg_pizza = (LARG - 2 * MARGEM) * 0.46
        _alt_pizza = _larg_pizza * 0.72
        larg = (LARG - 2 * MARGEM) - _larg_pizza - 8
        esqu = graf_pizza(lang, [(str(a), str(b)) for a, b in cols],
                          _larg_pizza, _alt_pizza)
        cel = []
        for _c in cols:
            _cl = (list(_c) + ["", ""])
            tit, desc = _cl[0], _cl[1]
            cel.append(Table([[P(lang, esc(tit), 8, NAVY, True, None, 10)],
                              [P(lang, esc(desc), 6.8, CINZA, None, 9)]],
                             colWidths=[larg - 4]))
        dir_ = Table([cel] if len(cel) == 1 else [[c] for c in cel],
                     colWidths=[larg])
        dir_.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                                  ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                  ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                  ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
        t = Table([[esqu, dir_]], colWidths=[_larg_pizza, larg])
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("LEFTPADDING", (0, 0), (-1, -1), 0),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
        f.append(t)
    return f


def _invest(lang):
    f = [Faixa(lang, T(lang, "invest_titulo"))]
    f.append(Spacer(1, 4))
    txt = T(lang, "invest_texto")
    if txt:
        f.append(P(lang, esc(txt), 8.8, CINZA, leading=12))
        f.append(Spacer(1, 7))
    dados = T(lang, "invest_dados", "invest_metricas") or []
    if dados:
        larg = (LARG - 2 * MARGEM - 12) / 3
        cel = [cartao_kpi(lang, str(k), str(v), larg, GOLD, 20 * mm) for k, v in dados[:3]]
        t = Table([cel], colWidths=[larg] * len(cel))
        t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 2),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 2)]))
        f.append(t)
        f.append(Spacer(1, 8))
    cont = T(lang, "invest_contato") or []
    if cont:
        ce = []
        for k, v in cont:
            ce.append([P(lang, esc(k), 7, CINZA), P(lang, esc(v), 8.2, NAVY, True, None, 10)])
        t = Table([[c] for c in ce], colWidths=[LARG - 2 * MARGEM])
        t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 8),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                               ("TOPPADDING", (0, 0), (-1, -1), 3),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                               ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F7F8FA")),
                               ("BOX", (0, 0), (-1, -1), 0.5, CINZA_L)]))
        f.append(t)
        f.append(Spacer(1, 6))
    aloc = T(lang, "invest_alocacao", "invest_aloc")
    if aloc:
        f.append(P(lang, esc(aloc), 8.4, GOLD, True))
    return f


def _pix(lang):
    f = [Faixa(lang, T(lang, "pix_titulo"))]
    f.append(Spacer(1, 4))
    txt = T(lang, "pix_texto")
    if txt:
        f.append(P(lang, esc(txt), 8.8, CINZA, leading=12))
        f.append(Spacer(1, 7))
    kpis = T(lang, "pix_kpis", "pix_metricas") or []
    if kpis:
        larg = (LARG - 2 * MARGEM - 12) / 4
        cel = [cartao_kpi(lang, str(k), str(v), larg, VERDE, 20 * mm) for k, v in kpis[:4]]
        t = Table([cel], colWidths=[larg] * len(cel))
        t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 2),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 2)]))
        f.append(t)
        f.append(Spacer(1, 6))
    fonte = T(lang, "pix_fonte", "pix_fontes")
    if fonte:
        f.append(P(lang, esc(fonte), 7, CINZA, leading=9.5))
    return f


def _referencias(lang):
    f = [Faixa(lang, T(lang, "ref_titulo"))]
    f.append(Spacer(1, 4))
    intro = T(lang, "ref_intro")
    if intro:
        f.append(P(lang, esc(intro), 8.4, CINZA))
        f.append(Spacer(1, 6))
    for k, v in (T(lang, "ref_lista", "ref_itens") or []):
        f.append(P(lang, "<b>%s</b> — %s" % (esc(k), esc(v)), 8, TINTA, leading=11))
        f.append(Spacer(1, 3))
    return f


def _final(lang):
    frase = T(lang, "frase_final", "final_frase") or ""
    selo = T(lang, "selo_final") or []
    f = [Spacer(1, 40)]
    c = Table([[P(lang, esc(frase), 20, BRANCO, True, TA_CENTER, 24)]],
              colWidths=[LARG - 2 * MARGEM], rowHeights=[34 * mm])
    c.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NAVY),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("ALIGN", (0, 0), (-1, -1), "CENTER")]))
    f.append(c)
    if selo:
        txt = " · ".join(str(x) for x in selo)
        f.append(Spacer(1, 6))
        f.append(P(lang, esc(txt), 8.4, GOLD if False else CINZA, True, TA_CENTER))
    return f


def _novos_mercados(lang):
    """Os 3 novos mercados (+442 milhoes de falantes)."""
    f = [Faixa(lang, T(lang, "mercados_titulo", "novos_titulo"))]
    f.append(Spacer(1, 4))
    txt = T(lang, "mercados_texto", "novos_texto")
    if txt:
        f.append(P(lang, esc(txt), 8.8, CINZA, leading=12))
        f.append(Spacer(1, 7))
    cards = T(lang, "mercados_cards", "novos_cards") or []
    if cards:
        larg = (LARG - 2 * MARGEM - 12) / 3
        cel = []
        for it in cards[:3]:
            _l = (list(it) + ["", ""])
            cel.append(Table([[P(lang, esc(_l[0]), 9, NAVY, True, None, 11)],
                              [P(lang, esc(_l[1]), 7.2, CINZA, None, 9.6)]],
                             colWidths=[larg - 6]))
        t = Table([cel], colWidths=[larg] * len(cel))
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("BOX", (0, 0), (-1, -1), 0.6, CINZA_L),
                               ("INNERGRID", (0, 0), (-1, -1), 0.6, CINZA_L),
                               ("LEFTPADDING", (0, 0), (-1, -1), 8),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                               ("TOPPADDING", (0, 0), (-1, -1), 8),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
        f.append(t)
        f.append(Spacer(1, 6))
    rod = T(lang, "mercados_rodape")
    if rod:
        f.append(P(lang, esc(rod), 8.2, GOLD, True, leading=11))
    return f


def _preco(lang):
    """Filosofia de preco consciente."""
    f = [Faixa(lang, T(lang, "preco_titulo"))]
    f.append(Spacer(1, 4))
    esq = T(lang, "preco_esq", "preco_texto")
    if esq:
        c = Table([[P(lang, esc(esq), 10, NAVY, True, None, 14)]],
                  colWidths=[LARG - 2 * MARGEM])
        c.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), GOLD_BG),
                               ("BOX", (0, 0), (-1, -1), 0.4, GOLD_L),
                               ("LEFTPADDING", (0, 0), (-1, -1), 10),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                               ("TOPPADDING", (0, 0), (-1, -1), 9),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 9)]))
        f.append(c)
        f.append(Spacer(1, 7))
    pil = T(lang, "preco_pilares", "preco_cards") or []
    if pil:
        larg = (LARG - 2 * MARGEM - 12) / 3
        cel = []
        for it in pil[:3]:
            _l = (list(it) + ["", ""])
            cel.append(Table([[P(lang, esc(_l[0]), 8.6, NAVY, True, None, 10)],
                              [P(lang, esc(_l[1]), 7, CINZA, None, 9)]],
                             colWidths=[larg - 6]))
        t = Table([cel], colWidths=[larg] * len(cel))
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("LEFTPADDING", (0, 0), (-1, -1), 4),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                               ("TOPPADDING", (0, 0), (-1, -1), 0)]))
        f.append(t)
    return f


def _portfolio(lang):
    """Portfolio: 24 produtos em niveis."""
    f = [Faixa(lang, T(lang, "portfolio_titulo"))]
    f.append(Spacer(1, 4))
    txt = T(lang, "portfolio_texto")
    if txt:
        f.append(P(lang, esc(txt), 8.8, CINZA, leading=12))
        f.append(Spacer(1, 6))
    tab = T(lang, "portfolio_tabela") or []
    if tab:
        dados = [list(r) for r in tab]
        f.append(_tabela_estilo(lang, dados, [14, 46, 22, 18], tam=7.4))
        f.append(Spacer(1, 6))
    rod = T(lang, "portfolio_rodape")
    if rod:
        f.append(P(lang, esc(rod), 7.6, CINZA, leading=10))
    return f


def _rh_destaque(lang):
    """Destaque do 24o produto: Compatibilidade de Equipes (RH)."""
    f = [Faixa(lang, T(lang, "rh_destaque_titulo", "destaque_titulo"))]
    f.append(Spacer(1, 4))
    selo = T(lang, "destaque_selo")
    if selo:
        f.append(P(lang, esc(selo), 7.6, GOLD, True))
        f.append(Spacer(1, 4))
    txt = T(lang, "rh_destaque_texto", "destaque_texto")
    if txt:
        f.append(P(lang, esc(txt), 8.6, TINTA, leading=12))
        f.append(Spacer(1, 6))
    cards = T(lang, "destaque_cards") or []
    if cards:
        larg = (LARG - 2 * MARGEM - 12) / 2
        linhas = []
        for i in range(0, len(cards), 2):
            par = []
            for j in (i, i + 1):
                if j < len(cards):
                    _l = (list(cards[j]) + ["", ""])
                    par.append(Table([[P(lang, esc(_l[0]), 8.2, NAVY, True, None, 10)],
                                      [P(lang, esc(_l[1]), 7, CINZA, None, 9)]],
                                     colWidths=[larg - 8]))
                else:
                    par.append("")
            linhas.append(par)
        t = Table(linhas, colWidths=[larg, larg])
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("LEFTPADDING", (0, 0), (-1, -1), 5),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                               ("TOPPADDING", (0, 0), (-1, -1), 3),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
        f.append(t)
    return f


def _banners(lang):
    """Banners publicitarios e receita recorrente."""
    f = [Faixa(lang, T(lang, "banners_titulo"))]
    f.append(Spacer(1, 4))
    tab = T(lang, "banners_tabela") or []
    if tab:
        f.append(_tabela_estilo(lang, [list(r) for r in tab], [26, 20, 24, 30], tam=7.4))
        f.append(Spacer(1, 5))
    nota = T(lang, "banners_formatos", "banners_nota")
    if nota:
        f.append(P(lang, esc(nota), 7.2, CINZA, leading=9.5))
    return f


def _b2b(lang):
    """Pacotes B2B e descontos progressivos."""
    f = [Faixa(lang, T(lang, "b2b_titulo"))]
    f.append(Spacer(1, 4))
    txt = T(lang, "b2b_texto")
    if txt:
        f.append(P(lang, esc(txt), 8.6, CINZA, leading=12))
        f.append(Spacer(1, 5))
    tab = T(lang, "b2b_tabela") or []
    if tab:
        f.append(_tabela_estilo(lang, [list(r) for r in tab], [16, 16, 34, 34], tam=7.2))
    return f


# ===== MONTAGEM =====
_TRAVA = None


def _paisagem(ligar):
    """Troca as dimensoes globais para paisagem (slides) e devolve o anterior.

    As tabelas leem LARG/ALT no momento da montagem, entao a troca basta. A
    trava evita que duas requisicoes simultaneas se cruzem.
    """
    global LARG, ALT, MARGEM, _TRAVA
    if _TRAVA is None:
        import threading
        _TRAVA = threading.Lock()
    _TRAVA.acquire()
    ant = (LARG, ALT, MARGEM)
    if ligar:
        from reportlab.lib.pagesizes import A4 as _A4, landscape as _ls
        LARG, ALT = _ls(_A4)
        MARGEM = 14 * mm
    return ant


def _restaurar(ant):
    global LARG, ALT, MARGEM
    LARG, ALT, MARGEM = ant
    try:
        _TRAVA.release()
    except Exception:
        pass


def gerar_documento(lang="pt", caminho=None, paisagem=False):
    """Gera a Apresentacao Empresarial.

    paisagem=False -> A4 vertical, o documento (rota /api/apresentacao)
    paisagem=True  -> A4 horizontal, o slide (rota /api/apresentacao-slides)
    """
    lang = lang if lang in CONTEUDO else "pt"
    import tempfile
    sufixo = "slides" if paisagem else "emp"
    caminho = caminho or os.path.join(tempfile.gettempdir(),
                                      "apresentacao_%s_%s.pdf" % (sufixo, lang))
    ant = _paisagem(paisagem)
    try:
        # DUAS PASSADAS para saber o TOTAL de folhas: a numeracao pedida e
        # "01-13 / 02-13", e o total so existe depois de montar o documento.
        # A primeira passada conta, a segunda grava o PDF final.
        n = 0
        try:
            n = _montar_pdf(lang, caminho, apenas_contar=True) or 0
        except Exception as _e:
            logger.warning("contagem de paginas falhou: %s", _e)
        return _montar_pdf(lang, caminho, total=n)
    finally:
        _restaurar(ant)


def _montar_pdf(lang, caminho, total=0, apenas_contar=False):
    doc = Doc(caminho, lang)
    doc._total_paginas = total

    # EMPACOTAMENTO POR DENSIDADE (Antonio, 08/12: "corte o espaco em branco,
    # reduza o numero de paginas"). Antes cada bloco tinha PageBreak depois de
    # si e cada folha usava ~55% da altura, sobrando 340-500pt. Agora os blocos
    # correm um atras do outro com fio de separacao, e a quebra acontece pelo
    # espaco que sobra: a primeira folha carrega quantos blocos couberem.
    fluxo = []
    fluxo += _capa(lang)
    fluxo.append(PageBreak())

    def _blocos(lista):
        saida = []
        for k, b in enumerate(lista):
            saida += b
            if k < len(lista) - 1:
                saida.append(_fio(lang, 7))
        return saida

    fluxo += _blocos([_sumario(lang), _sobre(lang)])
    fluxo += _blocos([_mercado(lang), _problema(lang)])
    fluxo += _blocos([_solucao(lang), _alcance(lang)])
    fluxo += _blocos([_novos_mercados(lang), _preco(lang)])
    fluxo += _blocos([_portfolio(lang)])
    fluxo += _blocos([_rh_destaque(lang), _projecoes(lang)])
    fluxo += _blocos([_tracao(lang), _roteiro(lang)])
    fluxo += _blocos([_negocio(lang), _banners(lang)])
    fluxo += _blocos([_b2b(lang), _invest(lang)])
    fluxo += _blocos([_pix(lang), _referencias(lang)])
    fluxo += _blocos([_final(lang)])

    doc.build(fluxo)
    if apenas_contar:
        return doc.page          # numero de paginas da ultima folha
    return caminho


def gerar_slides_visual(lang="pt", caminho=None):
    """Alias: os slides usam o mesmo gerador; mantido para clareza."""
    return gerar_documento(lang, caminho)


if __name__ == "__main__":
    import sys
    L = sys.argv[1] if len(sys.argv) > 1 else "pt"
    p = gerar_documento(L, "/tmp/emp_%s.pdf" % L)
    print("gerado:", p, os.path.getsize(p), "bytes")
