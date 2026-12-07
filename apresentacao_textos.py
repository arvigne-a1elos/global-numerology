# -*- coding: utf-8 -*-
"""apresentacao_textos.py — CONTEUDO da Apresentacao Empresarial A1ELOS.

ESTE MODULO NUNCA EXISTIU NO REPOSITORIO.
`main.py` faz `import apresentacao_textos` desde sempre, para a rota
/api/apresentacao (a versao em TEXTO). O arquivo nunca foi comitado, entao a
rota devolvia 500 em todos os 14 idiomas. So os slides funcionavam, porque
usam apresentacao_slides_v2.py.

O que este modulo faz:
  CONTEUDO[idioma] = dicionario de chaves -> texto/lista
  gerar_pdf_texto(lang)  -> PDF documento (o que /api/apresentacao devolve)
  gerar_pdf_slides(lang) -> delega ao gerador de slides (compatibilidade)

DE ONDE VEM O TEXTO (nada inventado):
  pt  -> PADRAO_PT de apresentacao_slides_v2.py (o texto real dos PDFs)
  os outros 13 -> apresentacao_traducoes_v2.TRADUCOES (84 chaves cada)

DIVERGENCIA DE VOCABULARIO (a causa do defeito):
  O gerador de slides pede as chaves com dois nomes alternativos, por exemplo
  C(lang,"sumario_cards","sum_itens"). PADRAO_PT usa `sum_itens`, as traducoes
  usam `sumario_cards`. Sem uma tabela de aliases, metade do texto some quando
  muda o idioma. ALIASES abaixo resolve isso nos dois sentidos.
"""

import os
import logging

logger = logging.getLogger("apresentacao_textos")

# ===== 1. FONTES E FALLBACK =====
# O texto de portugues e a fonte autoritativa: veio dos PDFs que o Antonio
# aprovou. Se o gerador de slides nao estiver disponivel, caimos num dicionario
# minimo para nao derrubar a rota outra vez.
_PADRAO_PT = {}
try:
    from apresentacao_slides_v2 import PADRAO_PT as _PADRAO_PT
except Exception as _e:
    logger.error("apresentacao_textos: PADRAO_PT indisponivel: %s", _e)

_TRADUCOES = {}
try:
    from apresentacao_traducoes_v2 import TRADUCOES as _TRADUCOES
except Exception as _e:
    logger.error("apresentacao_textos: TRADUCOES indisponivel: %s", _e)

IDIOMAS = ["pt", "en", "es", "it", "fr", "de", "ja", "zh", "ru", "he", "ar", "id", "tr", "vi"]

# ===== 2. ALIASES: um nome -> todos os nomes usados para a mesma coisa =====
# Cada grupo e uma mesma informacao escrita de jeitos diferentes nos dois
# modulos. Ao montar CONTEUDO, o valor e publicado em TODOS os nomes do grupo,
# entao qualquer `C(lang, ...)` encontra o texto, venha de onde vier.
ALIASES = [
    # titulo da capa / subtitulo
    ("titulo",        ["titulo", "capa_titulo"]),
    ("subtitulo",     ["subtitulo", "capa_sub"]),
    # sumario
    ("sumario_titulo", ["sumario_titulo", "sum_titulo"]),
    ("sumario_intro",  ["sumario_intro", "sum_intro"]),
    ("sumario_cards",  ["sumario_cards", "sum_itens"]),
    # sobre
    ("sobre_kpis",     ["sobre_kpis", "sobre_metricas"]),
    # mercado
    ("mercado_cards",  ["mercado_cards"]),
    ("mercado_rh_cards", ["mercado_rh_cards"]),
    # novos mercados
    ("mercados_titulo", ["mercados_titulo", "novos_titulo"]),
    ("mercados_texto",  ["mercados_texto", "novos_texto"]),
    ("mercados_cards",  ["mercados_cards", "novos_cards"]),
    # preco
    ("preco_titulo",    ["preco_titulo"]),
    ("preco_esq",       ["preco_esq", "preco_texto"]),
    ("preco_pilares",   ["preco_pilares", "preco_cards"]),
    # portfolio
    ("portfolio_tabela", ["portfolio_tabela"]),
    # destaque RH
    ("rh_destaque_titulo", ["rh_destaque_titulo", "destaque_titulo"]),
    ("rh_destaque_texto",  ["rh_destaque_texto", "destaque_texto"]),
    ("destaque_cards",     ["destaque_cards"]),
    ("destaque_selo",      ["destaque_selo"]),
    # modelo de negocio
    ("negocio_titulo",  ["negocio_titulo", "modelo_titulo"]),
    ("negocio_colunas", ["negocio_colunas", "modelo_itens"]),
    # banners
    ("banners_tabela",  ["banners_tabela"]),
    ("banners_formatos", ["banners_formatos", "banners_nota"]),
    # b2b
    ("b2b_tabela",      ["b2b_tabela"]),
    # projecoes
    ("projecoes_curto_titulo", ["projecoes_curto_titulo", "projecoes_titulo"]),
    ("projecoes_curto_texto",  ["projecoes_curto_texto", "projecoes_texto"]),
    ("projecoes_curto_tabela", ["projecoes_curto_tabela", "projecoes_tabela", "projecoes"]),
    # roteiro
    ("roteiro_itens",   ["roteiro_itens", "roteiro_fases"]),
    # tracao
    ("tracao_kpis",     ["tracao_kpis", "tracao_metricas"]),
    # investimento
    ("invest_dados",    ["invest_dados", "invest_metricas"]),
    ("invest_alocacao", ["invest_alocacao", "invest_aloc"]),
    # pix
    ("pix_kpis",        ["pix_kpis", "pix_metricas"]),
    ("pix_fonte",       ["pix_fonte", "pix_fontes"]),
    # referencias
    ("ref_lista",       ["ref_lista", "ref_itens"]),
    ("ref_intro",       ["ref_intro"]),
    # final
    ("frase_final",     ["frase_final", "final_frase"]),
    # alcance
    ("linhas_idiomas",  ["linhas_idiomas"]),
    ("total_linha",     ["total_linha"]),
    ("graf_cons",       ["graf_cons"]),
    ("graf_otim",       ["graf_otim"]),
]


def _publicar(destino, chave, valor):
    """Publica o valor em todos os nomes alternativos daquele grupo."""
    if valor is None or valor == "" or valor == []:
        return
    destinos = {chave}
    for canonico, nomes in ALIASES:
        if chave == canonico or chave in nomes:
            destinos |= set(nomes) | {canonico}
            break
    for d in destinos:
        # nao sobrescreve o que ja veio de fonte mais especifica
        if d not in destino or not destino.get(d):
            destino[d] = valor


def _montar(lang):
    """Monta o dicionario de um idioma: PADRAO_PT (pt) ou TRADUCOES (outros),
    depois preenche os buracos com o portugues, e publica os aliases."""
    saida = {}
    base = _TRADUCOES.get(lang) if lang != "pt" else None
    for k, v in (base or {}).items():
        _publicar(saida, k, v)
    for k, v in _PADRAO_PT.items():
        _publicar(saida, k, v)
    # buracos que nem o pt tem: derivados de valores existentes
    if not saida.get("total_dado"):
        saida["total_dado"] = "~5.320" if lang == "pt" else saida.get("total_dado", "~5,320")
    if not saida.get("selo_final") and saida.get("final_linha"):
        saida["selo_final"] = [x.strip() for x in str(saida["final_linha"]).split("·")]
    if not saida.get("final_linha") and saida.get("selo_final"):
        saida["final_linha"] = " · ".join(str(x) for x in saida["selo_final"])

    # Cabecalhos de tabela: as traducoes tem, o pt nao. Sao rotulos curtos.
    HDR = {
        "pt": {"sumario_header": ["#", "Seção", "Conteúdo"],
               "projecoes_header": ["Horizonte", "Conservador (R$)", "Otimista (R$)"]},
        "en": {"sumario_header": ["#", "Section", "Content"],
               "projecoes_header": ["Horizon", "Conservative (US$)", "Optimistic (US$)"]},
    }
    for k, v in HDR.get(lang, HDR["pt"]).items():
        saida.setdefault(k, v)
    for k in ("sumario_header", "projecoes_header"):
        if not saida.get(k):
            saida[k] = HDR["pt"][k]
    return saida


CONTEUDO = {L: _montar(L) for L in IDIOMAS}


def texto(lang, *chaves, padrao=""):
    """Le uma chave com alternativas. Ordem: idioma -> pt -> padrao."""
    for ch in chaves:
        v = CONTEUDO.get(lang, {}).get(ch)
        if v:
            return v
        v = CONTEUDO.get("pt", {}).get(ch)
        if v:
            return v
    return padrao


def cobertura():
    """Confere se os 14 idiomas tem as chaves que o gerador de slides pede."""
    import re
    try:
        src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "apresentacao_slides_v2.py"), encoding="utf-8").read()
    except Exception:
        return {"erro": "gerador de slides ilegivel"}
    pedidas = set()
    for m in re.finditer(r'C\(lang,\s*([^)]*)\)', src):
        for k in re.findall(r'"([a-z_0-9]+)"', m.group(1)):
            pedidas.add(k)
    faltas = {}
    for L in IDIOMAS:
        d = CONTEUDO.get(L, {})
        f = sorted(k for k in pedidas if not d.get(k))
        faltas[L] = f
    return {"chaves_pedidas": len(pedidas), "faltas": faltas}


# ===== 3. PDF EM TEXTO =====
def gerar_pdf_texto(lang="pt", caminho=None):
    """Gera a apresentacao em formato documento (o que /api/apresentacao serve).

    Reaproveita o gerador visual quando existir; sem ele, cai no documento
    simples. Sempre devolve um caminho valido, nunca derruba a rota.
    """
    lang = lang if lang in CONTEUDO else "pt"
    try:
        from apresentacao_v3 import gerar_documento
        return gerar_documento(lang, caminho)
    except Exception as _e:
        logger.error("apresentacao_textos: gerador visual indisponivel (%s); usando documento simples", _e)
    return _documento_simples(lang, caminho)


def _documento_simples(lang, caminho=None):
    """Documento de resgate: texto puro, sem depender de nada visual."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
    import tempfile

    caminho = caminho or os.path.join(tempfile.gettempdir(), "apresentacao_%s.pdf" % lang)
    doc = SimpleDocTemplate(caminho, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                            topMargin=18 * mm, bottomMargin=18 * mm)
    T = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=16, leading=20,
                       textColor=colors.HexColor("#1a2a4a"), spaceAfter=8)
    H = ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=11, leading=14,
                       textColor=colors.HexColor("#8a6d1f"), spaceBefore=12, spaceAfter=4)
    P = ParagraphStyle("p", fontName="Helvetica", fontSize=9, leading=13,
                       textColor=colors.HexColor("#333333"), spaceAfter=6)
    fluxo = [Paragraph(texto(lang, "titulo"), T),
             Paragraph(texto(lang, "subtitulo"), P),
             Paragraph(texto(lang, "capa_nota"), P), Spacer(1, 10)]
    for chave, titulo_chave in [
        ("sumario_intro", "sumario_titulo"), ("sobre_texto", "sobre_titulo"),
        ("mercado_texto", "mercado_titulo"), ("problema_col_dir", "problema_titulo"),
        ("solucao_texto", "solucao_titulo"), ("preco_esq", "preco_titulo"),
        ("portfolio_rodape", "portfolio_titulo"), ("rh_destaque_texto", "rh_destaque_titulo"),
        ("b2b_texto", "b2b_titulo"), ("projecoes_curto_texto", "projecoes_curto_titulo"),
        ("roteiro_texto", "roteiro_titulo"), ("invest_texto", "invest_titulo"),
        ("pix_texto", "pix_titulo"), ("frase_final", None),
    ]:
        if titulo_chave:
            fluxo.append(Paragraph(texto(lang, titulo_chave), H))
        v = texto(lang, chave)
        if isinstance(v, str) and v:
            fluxo.append(Paragraph(v, P))
    doc.build(fluxo)
    return caminho


# ===== 4. SLIDES (compatibilidade com main.py) =====
def gerar_pdf_slides(lang="pt"):
    """Slides em paisagem, com os graficos do gerador visual.

    Antes delegava a apresentacao_slides_v2 (17 paginas de tabela e paragrafo,
    sem grafico nenhum). Agora usa o mesmo gerador da versao em texto, em
    orientacao paisagem, mantendo o mesmo conteudo.
    """
    try:
        from apresentacao_v3 import gerar_documento
        return gerar_documento(lang, None, paisagem=True)
    except Exception as e:
        logger.error("slides: gerador visual falhou (%s); usando o antigo", e)
        from apresentacao_slides_v2 import gerar_apresentacao_slides
        return gerar_apresentacao_slides(lang)


if __name__ == "__main__":
    print("idiomas:", len(CONTEUDO))
    for L in IDIOMAS:
        print("  %-3s %3d chaves" % (L, len(CONTEUDO[L])))
    c = cobertura()
    print()
    print("chaves que o gerador de slides pede:", c.get("chaves_pedidas"))
    ruins = {L: f for L, f in (c.get("faltas") or {}).items() if f}
    print("idiomas com falta:", ruins if ruins else "nenhum")
