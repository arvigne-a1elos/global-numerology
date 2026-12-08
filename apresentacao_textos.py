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


# ===== 2b. MOEDA: projecao e investimento passam a ser CALCULADOS =====
# Os PDFs antigos usavam um cambio fixo inventado de 1,55 e um fator por
# idioma aplicado sobre valores JA EM MILHOES:
#   R$ 3,5 mi  ->  US$ 5,4 mi      (o real e US$ 614 mil)
#   R$ 3,50M   ->  RUB 192,5 mi    (o real e RUB 49,1 mi)
# Agora tudo sai do valor em BRL pela cotacao real de 07/12/2026.
#
# PRECOS DE PRODUTO (portfolio_tabela, destaque_selo) NAO SAO TOCADOS:
# decisao do Antonio em 07/12 — as capas foram feitas a mao no Stripe, elevaram
# 4 dias de trabalho e seguem o criterio de Preco Consciente (faixa propria por
# mercado, nao cambio). Converter pela cotacao quebraria a coerencia com as 336
# artes e obrigaria a refazer todas.
def _aplicar_moeda():
    try:
        import apresentacao_moeda as M
    except Exception as e:
        logger.error("moeda indisponivel (%s): tabelas mantidas como estao", e)
        return
    LBL = {
        "pt": ("Ano", "Rodada Seed", "Valuation Pré-Money", "Até 20%"),
        "en": ("Year", "Seed Round", "Pre-Money Valuation", "Up to 20%"),
        "es": ("Año", "Ronda Seed", "Valoración Pre-Money", "Hasta 20%"),
        "it": ("Anno", "Round Seed", "Valutazione Pre-Money", "Fino al 20%"),
        "fr": ("Année", "Tour Seed", "Valorisation Pre-Money", "Jusqu'à 20%"),
        "de": ("Jahr", "Seed-Runde", "Pre-Money-Bewertung", "Bis zu 20%"),
        "ja": ("年", "シードラウンド", "プレマネー評価額", "最大20%"),
        "zh": ("第", "种子轮", "投资前估值", "最高20%"),
        "ru": ("Год", "Seed-раунд", "Оценка до инвестиций", "до 20%"),
        "he": ("שנה", "סבב Seed", "הערכה לפני השקעה", "עד 20%"),
        "ar": ("السنة", "جولة التأسيس", "التقييم قبل الاستثمار", "حتى 20%"),
        "id": ("Tahun", "Ronde Seed", "Valuasi Pra-Modal", "Hingga 20%"),
        "tr": ("Yıl", "Seed Turu", "Yatırım Öncesi Değerleme", "%20'ye kadar"),
        "vi": ("Năm", "Vòng Seed", "Định giá trước gọi vốn", "Tối đa 20%"),
    }
    for L in IDIOMAS:
        d = CONTEUDO[L]
        lbl = LBL.get(L, LBL["pt"])

        # 1) projecao financeira
        linhas = []
        for i, (rot, c, o) in enumerate(M.projecao(L), 1):
            if L == "zh":
                rot = "第%d年" % i
            linhas.append([rot, c, o])
        d["projecoes_curto_tabela"] = linhas
        d["projecoes_tabela"] = linhas
        d["projecoes"] = linhas

        # 2) investimento (Seed e valuation sao valores de negocio, nao vitrine)
        antigo = d.get("invest_dados") or []
        equity_rot = "Equity"
        if len(antigo) >= 3:
            try:
                equity_rot = antigo[2][1]
            except Exception:
                pass
        d["invest_dados"] = [(M.seed(L), lbl[1]),
                             (M.valuation(L), lbl[2]),
                             (lbl[3], equity_rot)]
        d["invest_metricas"] = d["invest_dados"]

        # 3) patrocinio de banners
        tab = M.banners(L)
        existente = d.get("banners_tabela") or []
        cab = list(existente[0]) if (existente and len(existente[0]) == 4) else ["Seg", "Fixo", "Temp", "Perfil"]
        perfil = [r[3] if len(r) > 3 else "" for r in existente[1:]]
        novo = [cab]
        for i, r in enumerate(tab):
            novo.append([r[0], r[1], r[2], perfil[i] if i < len(perfil) else ""])
        d["banners_tabela"] = novo


# ===== 2c. MENCAO AOS 3% REMOVIDA, PATAMAR MANTIDO =====
# Decisao do Antonio (07/12): a conversao de 3% nao existe nesses numeros
# (R$ 318 mil sobre 160 milhoes de pessoas = R$ 0,002 por pessoa) e qualquer
# investidor faz essa conta em segundos. Sai a mencao; FICA o patamar — o preco
# consciente calibrado por poder de compra regional, que e o que sustenta a
# tese de ganhar todos os mercados com o mesmo valor relativo sem ficar caro
# em nenhum.
_PROJ_TEXTO = {
 "pt": "Base: o patamar de preço consciente, calibrado por poder de compra regional — o mesmo valor relativo em cada mercado, sem ficar caro em nenhum. Resgate de bônus entre 70% e 90%. Ancorada em mercados verificados: HR Tech, Employer Branding e Corporate Wellness.",
 "en": "Base: the conscious pricing tier, calibrated by regional purchasing power — the same relative value in every market, without becoming expensive in any. Bonus redemption between 70% and 90%. Anchored in verified markets: HR Tech, Employer Branding and Corporate Wellness.",
 "es": "Base: el nivel de precio consciente, calibrado por poder adquisitivo regional — el mismo valor relativo en cada mercado, sin volverse caro en ninguno. Canje de bonos entre el 70% y el 90%. Anclada en mercados verificados: HR Tech, Employer Branding y Bienestar Corporativo.",
 "it": "Base: il livello di prezzo consapevole, calibrato sul potere d'acquisto regionale — lo stesso valore relativo in ogni mercato, senza diventare caro in nessuno. Riscatto bonus tra il 70% e il 90%. Ancorata a mercati verificati: HR Tech, Employer Branding e Benessere Aziendale.",
 "fr": "Base : le palier de prix conscient, calibré selon le pouvoir d'achat régional — la même valeur relative dans chaque marché, sans devenir cher dans aucun. Rachat de bonus entre 70% et 90%. Ancrée sur des marchés vérifiés : HR Tech, Employer Branding et Bien-être en Entreprise.",
 "de": "Basis: die bewusste Preisstufe, kalibriert am regionalen Kaufkraftniveau — derselbe relative Wert in jedem Markt, ohne in einem teuer zu werden. Bonus-Einlösung zwischen 70% und 90%. Verankert an verifizierten Märkten: HR Tech, Employer Branding und Betriebliches Wohlbefinden.",
 "ja": "基盤：地域の購買力に合わせて調整した意識的価格帯。どの市場でも同じ相対的価値を持ち、どこでも高くならない。ボーナス利用70%〜90%。検証済み市場に基づく：HRテック、雇用ブランディング、企業ウェルネス。",
 "zh": "基础：按区域购买力校准的自觉价格档位——每个市场获得同等相对价值，在任何国家都不会显得昂贵。奖励兑换率70%至90%。依据已验证市场：HR科技、雇主品牌、企业健康。",
 "ru": "Основа: осознанный ценовой уровень, откалиброванный по региональной покупательной способности — одинаковая относительная ценность на каждом рынке, без дороговизны в любом из них. Погашение бонусов от 70% до 90%. Опора на проверенные рынки: HR Tech, Employer Branding и Corporate Wellness.",
 "he": "בסיס: מדרגת מחיר מודעת, מכוילת לפי כוח קנייה אזורי — אותו ערך יחסי בכל שוק, בלי להתייקר באף אחד מהם. מימוש בונוסים בין 70% ל-90%. מעוגן בשווקים מאומתים: HR Tech, Employer Branding ו-Corporate Wellness.",
 "ar": "الأساس: مستوى تسعير واعٍ، معايَر حسب القوة الشرائية الإقليمية — القيمة النسبية نفسها في كل سوق، دون أن يصبح مكلفاً في أي منها. استرداد المكافآت بين 70% و90%. مرتكز على أسواق موثقة: HR Tech وEmployer Branding وCorporate Wellness.",
 "id": "Dasar: tingkat harga sadar, dikalibrasi menurut daya beli regional — nilai relatif yang sama di setiap pasar, tanpa menjadi mahal di salah satunya. Penukaran bonus antara 70% dan 90%. Berpijak pada pasar terverifikasi: HR Tech, Employer Branding, dan Corporate Wellness.",
 "tr": "Temel: bölgesel satın alma gücüne göre kalibre edilmiş bilinçli fiyat kademesi — her pazarda aynı göreli değer, hiçbirinde pahalılaşmadan. Bonus kullanımı %70 ile %90 arası. Doğrulanmış pazarlara dayanır: HR Tech, Employer Branding ve Corporate Wellness.",
 "vi": "Cơ sở: bậc giá có ý thức, hiệu chỉnh theo sức mua khu vực — cùng một giá trị tương đối ở mọi thị trường, không trở nên đắt ở bất kỳ đâu. Đổi thưởng từ 70% đến 90%. Neo trên các thị trường đã kiểm chứng: HR Tech, Employer Branding và Corporate Wellness.",
}

# ===== 2d. PIX: o numero certo, do Banco Central =====
# O documento dizia "76,4% da populacao usa Pix". O BC informa 148 milhoes de
# pessoas que enviaram ou receberam Pix em dez/2025 — cerca de 69% da populacao
# residente e 86% da adulta. 76,4% nao corresponde a nenhum dos dois.
_PIX_KPI = {
 "pt": ("148 mi", "pessoas usaram Pix em dez/2025"),
 "en": ("148M", "people used Pix in Dec 2025"),
 "es": ("148 mi", "personas usaron Pix en dic/2025"),
 "it": ("148 mln", "persone hanno usato Pix a dic/2025"),
 "fr": ("148 M", "personnes ont utilisé Pix en déc/2025"),
 "de": ("148 Mio.", "Menschen nutzten Pix im Dez. 2025"),
 "ja": ("1.48億人", "2025年12月にPixを利用"),
 "zh": ("1.48亿", "2025年12月使用Pix的人数"),
 "ru": ("148 млн", "человек пользовались Pix в дек. 2025"),
 "he": ("148 מיליון", "אנשים השתמשו ב-Pix בדצמ׳ 2025"),
 "ar": ("148 مليون", "استخدموا Pix في ديسمبر 2025"),
 "id": ("148 juta", "orang menggunakan Pix pada Des 2025"),
 "tr": ("148 milyon", "kişi Aralık 2025'te Pix kullandı"),
 "vi": ("148 triệu", "người dùng Pix tháng 12/2025"),
}


def _subst_seed(frase, novo):
    """Troca o valor antigo da seed pela cotacao real, dentro da frase."""
    import re as _re
    padrao = r"(R\$|US\$|€|£|¥|₽|₪|﷼|₺|₫|Rp)\s*[\d.,]+\s*(milh\w*|mi|M|m|k|K|百万|万|млн|מיליון|مليون|juta|milyon|tỷ)?"
    return _re.sub(padrao, novo, frase, count=1)


def _aplicar_correcoes():
    import apresentacao_moeda as M
    for L in IDIOMAS:
        d = CONTEUDO[L]
        if L in _PROJ_TEXTO:
            d["projecoes_curto_texto"] = _PROJ_TEXTO[L]
            d["projecoes_texto"] = _PROJ_TEXTO[L]
        if L in _PIX_KPI:
            novo_num, novo_rot = _PIX_KPI[L]
            kpis = list(d.get("pix_kpis") or [])
            for i, (n, r) in enumerate(kpis):
                if "76" in str(n):
                    kpis[i] = (novo_num, novo_rot)
                    break
            if kpis:
                d["pix_kpis"] = kpis
                d["pix_metricas"] = kpis

        # 3) o sumario citava a seed com o valor antigo.
        # DEFEITO CORRIGIDO (08/12): a primeira versao reescrevia QUALQUER card
        # com simbolo de moeda — e trocava o card "Bem-estar global US$ 6,8 tri"
        # pelo valor da seed ("R$ 3,5 mi"). Agora so o card cuja frase fala de
        # seed/rodada/investimento e reescrito.
        cards = list(d.get("sumario_cards") or d.get("sum_itens") or [])
        mudou = False
        SIMBOLOS = ("R$", "US$", "€", "£", "¥", "₽", "₪", "﷼", "AED", "₺", "₫", "Rp", "TL")
        CHAVES_SEED = ("seed", "rodada", "ronda", "semente", "raund", "round",
                       "tur", "turu", "vòng", "جولة", "种子", "シード", "סבב",
                       "раунд", "ronde", "투자")
        for i, c in enumerate(cards):
            if len(c) < 3:
                continue
            terceiro = str(c[2])
            junto = (" ".join(str(x) for x in c)).lower()
            if not any(k in junto for k in CHAVES_SEED):
                continue                      # nao e o card da seed
            pos = -1
            for simb in SIMBOLOS:
                k = terceiro.find(simb)
                if k >= 0 and (pos < 0 or k < pos):
                    pos = k
            if pos < 0:
                continue
            prefixo = terceiro[:pos].rstrip(" ·—-")
            cards[i] = (c[0], c[1], "%s · %s" % (prefixo, M.seed(L)))
            mudou = True
        if mudou:
            d["sumario_cards"] = cards
            d["sum_itens"] = cards


_aplicar_moeda()
_aplicar_correcoes()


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
