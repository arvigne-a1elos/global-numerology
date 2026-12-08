# -*- coding: utf-8 -*-
"""apresentacao_moeda.py — Conversao monetaria da Apresentacao Empresarial.

PROBLEMA QUE ISTO CORRIGE (medido em 07/12/2026):

  Os PDFs que existiam usavam um cambio fixo inventado de 1,55 e um fator por
  idioma aplicado sobre valores QUE JA ESTAVAM EM MILHOES. Resultado:

    pt  Mapa Express/Completo  R$ 8-17
    en  Express/Complete Map   US$ 17-44      <- os mesmos numeros, outro simbolo
    pt  Seed      R$ 3,5 mi
    en  Seed      US$ 5.4 mi                  <- 3,5 x 1,55 (cambio invertido)
    pt  Ano 3     R$ 3,50M
    ru  Ano 3     RUB 192,5M                  <- 3,50 x 55, em cima de milhoes
    ar  Seed      SAR 23,1 mi                 <- moeda que o Antonio nao usa

  O valor real: R$ 3,5 milhoes = US$ 615 mil (nao 5,4 milhoes). Um investidor
  que descobre isso perde a confianca no documento inteiro.

O QUE ESTE MODULO FAZ:
  Dado o valor em BRL e o idioma, devolve o valor convertido pela cotacao REAL
  de 07/12/2026 e formatado no padrao local. As tabelas de projecao, preco e
  patrocinio sao geradas por calculo aqui — nunca mais fixadas a mao.

CAMBIO (07/12/2026, fonte no rodape da apresentacao):
  1 US$ = R$ 5,70      | 1 EUR = R$ 6,17
  USD/JPY 160,59 · USD/CNY 6,6664 · USD/IDR 18.395 · USD/VND 26.162,7
  USD/TRY 50,965 · USD/ILS 3,10 · USD/SAR 3,75
  RUB: o BC europeu suspendeu a referencia; usamos 80 RUB/US$ (taxa de mercado
  corrente, arredondada e declarada na nota).
"""

# ===== CAMBIO (07/12/2026) =====
CAMBIO = {
    "USD": 5.70,        # 1 US$ em BRL
    "EUR": 6.17,        # 1 EUR em BRL
    "GBP": 7.41,
}
# quantas unidades da moeda local valem 1 US$
POR_USD = {
    "USD": 1.0,
    "EUR": 1 / 1.0865,   # EUR/USD 1,0865 -> 1 US$ = 0,9204 EUR
    "JPY": 160.59,
    "CNY": 6.6664,
    "IDR": 18395.0,
    "VND": 26162.7,
    "TRY": 50.965,
    "ILS": 3.10,
    "SAR": 3.75,
    "AED": 3.6725,   # xe.com, 07/12/2026
    "RUB": 80.0,
}

# idioma -> (codigo da moeda, simbolo, quantas casas, separador decimal, separador de milhar)
MOEDA = {
    "pt": ("BRL", "R$",   0, ",", "."),
    "en": ("USD", "US$",  0, ".", ","),
    "es": ("EUR", "€",    0, ",", "."),
    "it": ("EUR", "€",    0, ",", "."),
    "fr": ("EUR", "€",    0, ",", " "),
    "de": ("EUR", "€",    0, ",", "."),
    "ja": ("JPY", "¥",    0, ".", ","),
    "zh": ("CNY", "¥",    0, ".", ","),
    "ru": ("RUB", "₽",    0, ",", " "),
    "he": ("ILS", "₪",    0, ".", ","),
    # AED (dirham dos Emirados) — decisao do Antonio em 08/12, para casar com
    # a capa do arabe. Antes era SAR e o PDF cobrava/mostrava moeda diferente.
    "ar": ("AED", "AED",  0, ".", ","),
    "id": ("IDR", "Rp",   0, ",", "."),
    "tr": ("TRY", "₺",    0, ",", "."),
    "vi": ("VND", "₫",    0, ",", "."),
}


def _brl_para(lang, valor_brl):
    """Converte um valor em BRL para a moeda do idioma."""
    cod = MOEDA.get(lang, MOEDA["pt"])[0]
    if cod == "BRL":
        return float(valor_brl)
    usd = float(valor_brl) / CAMBIO["USD"]
    return usd * POR_USD.get(cod, 1.0)


def formata(lang, valor, casas=None):
    """Formata numero no padrao do idioma, com simbolo da moeda."""
    if valor is None:
        return ""
    _, simb, c_padrao, dec, mil = MOEDA.get(lang, MOEDA["pt"])
    casas = c_padrao if casas is None else casas
    neg = valor < 0
    v = abs(float(valor))
    s = ("%.*f" % (casas, v))
    inteiro, _, frac = s.partition(".")
    # separador de milhar
    grupos = []
    while len(inteiro) > 3:
        grupos.insert(0, inteiro[-3:])
        inteiro = inteiro[:-3]
    grupos.insert(0, inteiro)
    inteiro = mil.join(grupos)
    saida = inteiro + (dec + frac if frac else "")
    if neg:
        saida = "-" + saida
    # moedas sem casa decimal e de valor alto nao levam simbolo colado
    if lang in ("id", "vi", "tr"):
        return "%s %s" % (simb, saida)
    return "%s %s" % (simb, saida) if simb not in ("R$", "US$", "€", "₪", "¥", "₽", "﷼", "₺", "₫", "Rp") else "%s%s" % (simb, saida)


def compacto(lang, valor):
    """Versao curta: R$ 318 mil, US$ 56k, ¥ 5,1 mi... Usada em tabela."""
    if valor is None:
        return ""
    _, simb, _, dec, mil = MOEDA.get(lang, MOEDA["pt"])
    v = abs(float(valor))
    # escala local
    if v >= 1e9:
        n, suf = v / 1e9, _sufixo(lang, "B")
    elif v >= 1e6:
        n, suf = v / 1e6, _sufixo(lang, "M")
    elif v >= 1e3:
        n, suf = v / 1e3, _sufixo(lang, "K")
    else:
        n, suf = v, ""
    txt = ("%.2f" % n).rstrip("0").rstrip(".") if n < 100 else ("%.0f" % n)
    txt = txt.replace(".", dec)
    if mil and mil != "." and len(txt.replace(dec, "")) > 3:
        pass
    return "%s %s%s" % (simb, txt, suf)


def _sufixo(lang, tipo):
    T = {
        "pt": {"K": " mil", "M": " mi", "B": " bi"},
        "en": {"K": "k", "M": "M", "B": "B"},
        "es": {"K": " mil", "M": " M", "B": " mil M"},
        "it": {"K": " mila", "M": " Mln", "B": " Mld"},
        "fr": {"K": " k", "M": " M", "B": " Md"},
        "de": {"K": " Tsd.", "M": " Mio.", "B": " Mrd."},
        "ja": {"K": "千", "M": "百万", "B": "十億"},
        "zh": {"K": "千", "M": "百万", "B": "十亿"},
        "ru": {"K": " тыс.", "M": " млн", "B": " млрд"},
        "he": {"K": " אלף", "M": " מיליון", "B": " מיליארד"},
        "ar": {"K": " ألف", "M": " مليون", "B": " مليار"},
        "id": {"K": " ribu", "M": " juta", "B": " miliar"},
        "tr": {"K": " bin", "M": " milyon", "B": " milyar"},
        "vi": {"K": " nghìn", "M": " triệu", "B": " tỷ"},
    }
    return (T.get(lang) or T["pt"])[tipo]


# ===== TABELAS DERIVADAS =====
# Valores de origem, em BRL — os mesmos do PDF aprovado em portugues.
PROJECAO_BRL = [
    (1, 318_000, 810_000),
    (2, 630_000, 1_800_000),
    (3, 1_200_000, 3_500_000),
    (4, 2_200_000, 6_200_000),
    (5, 3_700_000, 9_600_000),
]

SEED_BRL = 3_500_000
VALUTION_BRL = 14_000_000

BANNERS_BRL = [
    ("pais", 800, 500),
    ("continente", 1800, 1200),
    ("mundo", 3500, 2500),
    ("exclusivo", 6000, 4500),
]

FAIXAS_BRL = [
    ("basico", 8, 17),
    ("intermediario", 8, 26),
    ("avancado", 35, 44),
    ("premium", 98, 98),
]

DESTAQUE_RH_BRL = 98


# rotulo de "ano" por idioma, para nao depender de import circular
ANO = {
    "pt": "Ano", "en": "Year", "es": "Año", "it": "Anno", "fr": "Année",
    "de": "Jahr", "ja": "年", "zh": "第", "ru": "Год", "he": "שנה",
    "ar": "السنة", "id": "Tahun", "tr": "Yıl", "vi": "Năm",
}


def projecao(lang):
    """[(rotulo_ano, conservador, otimista)] na moeda do idioma."""
    ano = ANO.get(lang, "Ano")
    saida = []
    for n, c, o in PROJECAO_BRL:
        saida.append(("%s %d" % (ano, n),
                      compacto(lang, _brl_para(lang, c)),
                      compacto(lang, _brl_para(lang, o))))
    return saida


def seed(lang):
    return compacto(lang, _brl_para(lang, SEED_BRL))


def valuation(lang):
    return compacto(lang, _brl_para(lang, VALUTION_BRL))


def banners(lang):
    """Tabela de patrocinio na moeda do idioma."""
    rot = {
        "pais": {"pt": "País", "en": "Country", "es": "País", "it": "Paese",
                 "fr": "Pays", "de": "Land", "ja": "国", "zh": "国家",
                 "ru": "Страна", "he": "מדינה", "ar": "الدولة",
                 "id": "Negara", "tr": "Ülke", "vi": "Quốc gia"},
        "continente": {"pt": "Continente", "en": "Continent", "es": "Continente",
                       "it": "Continente", "fr": "Continent", "de": "Kontinent",
                       "ja": "大陸", "zh": "大洲", "ru": "Континент",
                       "he": "יבשת", "ar": "القارة", "id": "Benua",
                       "tr": "Kıta", "vi": "Châu lục"},
        "mundo": {"pt": "Mundo", "en": "World", "es": "Mundo", "it": "Mondo",
                  "fr": "Monde", "de": "Welt", "ja": "世界", "zh": "全球",
                  "ru": "Мир", "he": "עולם", "ar": "العالم", "id": "Dunia",
                  "tr": "Dünya", "vi": "Thế giới"},
        "exclusivo": {"pt": "Patrocínio Exclusivo", "en": "Exclusive Sponsorship",
                      "es": "Patrocinio Exclusivo", "it": "Sponsorizzazione Esclusiva",
                      "fr": "Parrainage Exclusif", "de": "Exklusives Sponsoring",
                      "ja": "独占スポンサー", "zh": "独家赞助", "ru": "Эксклюзивное спонсорство",
                      "he": "חסות בלעדית", "ar": "رعاية حصرية",
                      "id": "Sponsor Eksklusif", "tr": "Özel Sponsorluk",
                      "vi": "Tài trợ độc quyền"},
    }
    saida = []
    for chave, fixo, temp in BANNERS_BRL:
        saida.append([rot[chave].get(lang, rot[chave]["pt"]),
                      compacto(lang, _brl_para(lang, fixo)),
                      compacto(lang, _brl_para(lang, temp))])
    return saida


def faixas(lang):
    """Faixa de preco por nivel, na moeda do idioma."""
    saida = []
    for chave, de, ate in FAIXAS_BRL:
        a = compacto(lang, _brl_para(lang, de))
        b = compacto(lang, _brl_para(lang, ate))
        saida.append((chave, a if de == ate else "%s–%s" % (a, b)))
    return saida


def destaque_rh(lang):
    return compacto(lang, _brl_para(lang, DESTAQUE_RH_BRL))


if __name__ == "__main__":
    from apresentacao_textos import IDIOMAS
    print("%-4s %-14s %-14s %-16s %s" % ("lang", "Seed", "Valuation", "Ano1 cons.", "Ano5 otim."))
    for L in IDIOMAS:
        p = projecao(L)
        print("  %-3s %-14s %-14s %-16s %s" % (
            L, seed(L), valuation(L), p[0][1], p[-1][2]))
    print()
    print("=== conferencia: R$ 3,5 mi em cada moeda ===")
    for L in IDIOMAS:
        cod, simb = MOEDA[L][0], MOEDA[L][1]
        print("  %-3s %-4s %-14s (R$ 3.500.000)" % (L, cod, seed(L)))
