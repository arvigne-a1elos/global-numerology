# -*- coding: utf-8 -*-
"""PDF de códigos do Bônus Coletivo — para o comprador imprimir e distribuir.

Pedido do Antonio (10/12): o comprador precisa RECEBER os códigos em PDF,
com identificação interna por produto, para saber quantos de cada foram
solicitados e conferir a entrega.

Formato:
  - página 1: resumo do pedido (quantos códigos, por produto, lote interno)
  - páginas seguintes: os códigos, em colunas, com o produto de cada um
  - se o pedido tem UM produto só, sai a LISTA LIMPA: só os códigos, para
    imprimir e cortar, sem nada que ajude a saber de onde vieram.
"""
import os
import uuid
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, PageBreak)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.lib import colors

# Nomes de exibicao dos produtos (o main tambem tem; repetido aqui para nao
# criar import circular main <-> pdf_bonus).
PRODUTO_NOME_BONUS = {
    "express": "Mapa Express", "vida": "Qual Vida/Ano", "completo": "Mapa Completo",
    "ia": "Pesquisa IA de Nomes", "urna": "Validacao Nome de Urna",
    "eleitoral": "Numero Eleitoral", "imovel": "Numero do Imovel",
    "calendario": "Calendario Mensal Energetico", "artistico": "Validacao Nome Artistico",
    "bebe": "Planejamento Nome de Bebe", "assinatura": "Validacao de Assinaturas",
    "negocio": "Nome para Negocio/Produto", "casal": "Mapa do Casal",
    "familia": "Mapa Familia Premium", "coletivo": "Bonus Coletivo",
    "compatibilidade_equipes": "Compatibilidade de Equipes",
    "nome_pet": "Nome do Pet", "nickname": "Nickname Digital",
    "nome_dominio": "Nome do Dominio", "nome_canal": "Nome do Canal",
    "nome_equipe": "Nome da Equipe", "nome_ong": "Nome de ONG/Instituto/Fundacao",
    "nome_projeto": "Nome do Projeto", "nome_evento": "Nome do Evento",
}

GOLD = colors.HexColor("#C9A94E")
DARK = colors.HexColor("#1A1A1A")
GRAY = colors.HexColor("#8A8A8A")
LGRAY = colors.HexColor("#F4F1E8")

_CAMINHOS = ["static/fonts/DejaVuSans.ttf", "fonts/DejaVuSans.ttf",
             "static/fonts/DejaVuSans.ttf"]
_CAMINHOS_B = ["static/fonts/DejaVuSans-Bold.ttf", "fonts/DejaVuSans-Bold.ttf",
               "static/fonts/DejaVuSans-Bold.ttf"]


def _fonte(nome, caminhos):
    for p in caminhos:
        try:
            if os.path.exists(p):
                pdfmetrics.registerFont(TTFont(nome, p))
                return nome
        except Exception:
            continue
    return "Helvetica"


def _code_pdf(codes, pedido="", empresa="", lang="pt"):
    """codes: [{"codigo":..., "produto":...}] — devolve o caminho do PDF.

    O LOTE (identificação interna) é derivado do pedido: e o mesmo em todos
    os códigos daquela compra, entao serve para conferir a entrega sem
    revelar nada a quem receber um codigo solto.
    """
    F = _fonte("CodeDejaVu", _CAMINHOS)
    FB = _fonte("CodeDejaVuB", _CAMINHOS_B)

    path = os.path.join("static/relatorios", f"bonus_{uuid.uuid4().hex[:10]}.pdf")
    os.makedirs("static/relatorios", exist_ok=True)

    st_t = ParagraphStyle("t", fontName=FB, fontSize=17, leading=21,
                          textColor=GOLD, alignment=TA_CENTER, spaceAfter=4)
    st_s = ParagraphStyle("s", fontName=F, fontSize=9.5, leading=13,
                          textColor=DARK, alignment=TA_CENTER, spaceAfter=2)
    st_h = ParagraphStyle("h", fontName=FB, fontSize=11, leading=14,
                          textColor=GOLD, alignment=TA_LEFT, spaceAfter=4)
    st_p = ParagraphStyle("p", fontName=F, fontSize=9, leading=12.5,
                          textColor=DARK, alignment=TA_JUSTIFY)
    st_code = ParagraphStyle("c", fontName=F, fontSize=10.5, leading=14,
                             textColor=DARK, alignment=TA_LEFT)
    st_prod = ParagraphStyle("pr", fontName=F, fontSize=7, leading=9,
                             textColor=GRAY, alignment=TA_LEFT)

    # agrupa por produto, na ordem em que apareceram
    ordem, por_prod = [], {}
    for c in codes:
        p = c.get("produto") or "produto"
        if p not in por_prod:
            por_prod[p] = []
            ordem.append(p)
        por_prod[p].append(c["codigo"])

    total = len(codes)
    lote = (pedido or "")[-8:].upper() or "--------"
    um_produto = len(ordem) == 1

    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=15 * mm,
                            rightMargin=15 * mm, topMargin=14 * mm,
                            bottomMargin=14 * mm)
    e = []

    if um_produto:
        # LISTA LIMPA: so os codigos, para recortar e distribuir.
        e.append(Paragraph("A1ELOS", st_t))
        e.append(Paragraph(
            "%d códigos — imprima, recorte e entregue um a cada pessoa."
            % total, st_s))
        e.append(Paragraph(
            "Registre sempre em CAIXA ALTA. Os símbolos fazem parte do código.",
            st_s))
        e.append(Spacer(1, 6))
        _grade(e, por_prod[ordem[0]], st_code, 3)
    else:
        e.append(Paragraph("A1ELOS — Códigos de Bônus", st_t))
        e.append(Paragraph(
            "Pedido %s · Lote %s" % (pedido or "-", lote), st_s))
        if empresa:
            e.append(Paragraph(empresa, st_s))
        e.append(Spacer(1, 10))

        e.append(Paragraph("Resumo do pedido", st_h))
        linhas = [["Produto", "Código interno", "Quantidade"]]
        for p in ordem:
            linhas.append([PRODUTO_NOME_BONUS.get(p, p),
                           "A1-%s-%s" % (lote, p.upper()[:6]),
                           str(len(por_prod[p]))])
        linhas.append(["TOTAL", "", str(total)])
        tb = Table(linhas, colWidths=[95 * mm, 50 * mm, 30 * mm])
        tb.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), GOLD),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, -1), F),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.4, GRAY),
            ("BACKGROUND", (0, 1), (-1, -2), LGRAY),
            ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#EDE7D3")),
            ("FONTNAME", (0, -1), (-1, -1), FB),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        e.append(tb)
        e.append(Spacer(1, 5))
        e.append(Paragraph(
            "O código interno (A1-LOTE-PRODUTO) identifica o que foi "
            "comprado sem revelar o código de resgate. Cada código vale uma "
            "vez, em qualquer produto do site.", st_p))
        e.append(Spacer(1, 6))
        e.append(Paragraph(
            "<b>REGISTRE O CÓDIGO EM CAIXA ALTA.</b> O código usa só letras "
            "maiúsculas, números e símbolos. Escreva sempre em MAIÚSCULAS na "
            "sua lista ou cadastro — é o formato que não gera dúvida no papel "
            "e ao passar por telefone. O site também aceita minúscula, mas a "
            "sua lista precisa ser confiável.", st_p))
        e.append(Spacer(1, 4))
        e.append(Paragraph(
            "Os símbolos (! @ $ % * + - _ = : ; . , ~) fazem parte do código "
            "e devem ser repassados: são eles que impedem a cópia.", st_p))
        e.append(PageBreak())

        for p in ordem:
            e.append(Paragraph(
                "%s — %d código(s)" % (PRODUTO_NOME_BONUS.get(p, p),
                                       len(por_prod[p])), st_h))
            _grade(e, por_prod[p], st_code, 2)
            e.append(PageBreak())

    # DUNS no rodape dos codigos (Antonio, 10/12): e o numero reconhecido
    # internacionalmente; o CNPJ nao diz nada a um parceiro estrangeiro.
    _rodape = "A1ELOS Assessoria e Consultoria · DUNS 942242668"

    def _pe(canvas, doc_):
        canvas.saveState()
        canvas.setFont(F, 7)
        canvas.setFillColor(GRAY)
        canvas.drawCentredString(A4[0] / 2.0, 10 * mm, _rodape)
        canvas.drawRightString(A4[0] - 15 * mm, 10 * mm, str(doc_.page))
        canvas.restoreState()

    doc.build(e, onFirstPage=_pe, onLaterPages=_pe)
    return path


def _grade(e, codigos, st_code, por_linha):
    """Coloca os códigos em colunas, cada um com um traço para recortar."""
    dados, linha = [], []
    for i, cod in enumerate(codigos, 1):
        linha.append(Paragraph("%d. %s" % (i, cod.replace("&", "&amp;")
                                           .replace("<", "&lt;")), st_code))
        if len(linha) == por_linha:
            dados.append(linha)
            linha = []
    if linha:
        linha += [""] * (por_linha - len(linha))
        dados.append(linha)
    if not dados:
        return
    largura = (A4[0] - 30 * mm) / por_linha
    tb = Table(dados, colWidths=[largura] * por_linha)
    tb.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "CodeDejaVu"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#E0DCCF")),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    e.append(tb)
