# ============================================================
# A1ELOS GLOBAL NUMEROLOGY — FONTE DE VERDADE ABSOLUTA
# referencia/cissay.py
# Quadro das Relações dos Números entre Si
# Fonte canônica: Monique Cissay, "A Numerologia", p. 159
# Legenda: 1=Dissonância | 2=Média (Acordo/Desacordo) | 3=Acordo | 4=Acordo perfeito
# ------------------------------------------------------------
# REGRAS CONSOLIDADAS (12/11/2026)
# 1. Acento NÃO zera letra: É=E=5, Á=A=1, Ã=A=1, Ç=C=3
# 2. Tabela pythagórica padrão A1..I9, J1..R9, S1..Z8
# 3. Número da pessoa = reduzir(energia_nome + energia_data)
# 4. reduzir() preserva 11 e 22 (números mestres)
# 5. O PRIMEIRO nome da lista ocupa a LINHA (margem esquerda)
# 6. Grau = MATRIZ[linha][coluna] — um único cruzamento
# 7. 22 x 22 = exceção especial, sem grau numérico
# 8. 7 pares de dualidade geram alerta no PDF
# ============================================================

import unicodedata

GRAUS = {
    1: "Dissonância",
    2: "Média - Acordo/Desacordo",
    3: "Acordo",
    4: "Acordo perfeito",
}

COLUNAS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 22]

MATRIZ = {
    1:  [1, 2, 4, 3, 4, 1, 3, 4, 4, 4, 4],
    2:  [2, 2, 2, 3, 2, 4, 2, 4, 1, 3, 2],
    3:  [4, 2, 4, 1, 4, 3, 3, 3, 3, 3, 3],
    4:  [3, 3, 1, 2, 1, 3, 3, 2, 1, 1, 4],
    5:  [4, 2, 4, 1, 4, 1, 2, 3, 3, 2, 2],
    6:  [4, 4, 3, 3, 1, 2, 2, 3, 2, 3, 3],
    7:  [3, 2, 2, 4, 2, 2, 4, 1, 2, 2, 1],
    8:  [1, 4, 3, 2, 1, 3, 1, 1, 1, 4, 3],
    9:  [4, 1, 3, 4, 3, 2, 4, 2, 1, 4, 3],
    11: [4, 3, 3, 1, 2, 3, 2, 4, 4, 2, 3],
    22: [4, 2, 3, 4, 2, 3, 1, 3, 3, 3, None],
}

ESPECIAL_22_22 = (
    "Extremo raro — dois 22 (quatro 11): energia imensa e imprevisível. "
    "União ou confronto, sempre a um preço alto demais para ambos. "
    "Depende de fatores complementares; a sorte está lançada."
)

DUAIS = {
    frozenset((1, 6)),
    frozenset((1, 8)),
    frozenset((3, 7)),
    frozenset((4, 7)),
    frozenset((4, 9)),
    frozenset((5, 8)),
    frozenset((7, 9)),
}

ALERTA_DUALIDADE = (
    "A dualidade da relação permite convergência e divergência e a "
    "instabilidade é uma situação permanente, não havendo uma condição única "
    "e estável nessa relação, mas um cenário de permanente condicionamento "
    "de posturas individuais de ambas as partes."
)

CONFERIR = list(DUAIS)


# ------------------------------------------------------------
# TABELA DE LETRAS — REGRA 1 e 2
# ------------------------------------------------------------
LETRAS_BASE = {
    "A": 1, "B": 2, "C": 3, "D": 4, "E": 5,
    "F": 6, "G": 7, "H": 8, "I": 9,
    "J": 1, "K": 2, "L": 3, "M": 4, "N": 5,
    "O": 6, "P": 7, "Q": 8, "R": 9,
    "S": 1, "T": 2, "U": 3, "V": 4, "W": 5,
    "X": 6, "Y": 7, "Z": 8,
}

LETRAS_ESPECIAIS = {
    "Đ": "D",   # vietnamita — D implosivo, valor 4
    "Æ": "AE",  # dinamarquês/norueguês
    "Ø": "O",   # dinamarquês/norueguês
    "Ł": "L",   # polonês
    "Þ": "TH",  # islandês
    "ß": "SS",  # alemão
    "Ơ": "O",   # vietnamita
    "Ư": "U",   # vietnamita
    "Ğ": "G",   # turco
    "İ": "I",   # turco
    "Œ": "OE",  # francês
    "Ħ": "H",   # maltês
}

# ===== ROMANIZACAO (Antonio, 10/12) =====
# A tabela pitagorica tem 26 letras latinas. Nome em japones, chines, coreano,
# russo, grego, arabe ou hebraico nao somava nada e o cliente pagava por um PDF
# zerado. Decisao do Antonio: ROMANIZAR antes de calcular.
#
# Desenho: dependencia OPCIONAL. Se a biblioteca nao estiver instalada, o codigo
# antigo continua valendo (nao quebra a importacao nem o deploy). As bibliotecas
# de japones e chines pesam (10 MB e 3,6 MB) e por isso nao sao obrigatorias.

_ROM = {}


def _rom_jp(texto):
    """Japones: kana e kanji -> hepburn (Yamada Hanako)."""
    try:
        import pykakasi
        k = _ROM.get("jp")
        if k is None:
            k = pykakasi.kakasi()
            _ROM["jp"] = k
        return "".join(x.get("hepburn", "") for x in k.convert(texto))
    except Exception:
        return ""


def _rom_zh(texto):
    """Chines: ideogramas -> pinyin sem tom (Zhang Wei)."""
    try:
        from pypinyin import pinyin, Style
        return " ".join(x[0] for x in pinyin(texto, style=Style.NORMAL))
    except Exception:
        return ""


def _rom_ko(texto):
    """Coreano: transparencia de compatibilidade do Hangul -> romanizacao."""
    try:
        from unidecode import unidecode
        return unidecode(texto)
    except Exception:
        return ""


def _rom_geral(texto):
    """Russo, grego, arabe, hebraico, tailandes e o resto: unidecode."""
    try:
        from unidecode import unidecode
        return unidecode(texto)
    except Exception:
        return ""


def romanizar(nome):
    """Troca o alfabeto nao latino pelo latino, preservando o resto.

    Nome ja latino volta quase igual (so o acento do vietnamita, do turco, etc.
    passa pela normalizacao de acentos que ja existia). Nome misto tem cada
    parte romanizada. Se nada puder ser romanizado, devolve o original — nunca
    inventa letra.
    """
    texto = str(nome or "")
    if not texto.strip():
        return texto

    def _bloco(t):
        # japones: hiragana, katakana, kanji de uso comum
        if any('\u3040' <= c <= '\u30ff' or '\u4e00' <= c <= '\u9fff'
               or '\u3400' <= c <= '\u4dbf' for c in t):
            r = _rom_jp(t)
            if r.strip():
                return r
        # hangul
        if any('\uac00' <= c <= '\ud7af' for c in t):
            r = _rom_ko(t)
            if r.strip():
                return r
        return ""

    # separa por caracteres latinos x nao-latinos e romaniza so o trecho nao-latino
    saida, buffer = [], ""
    for c in texto:
        latino = (c.isascii() or '\u00c0' <= c <= '\u024f')
        if latino:
            if buffer:
                saida.append(_bloco(buffer) or _rom_geral(buffer) or buffer)
                buffer = ""
            saida.append(c)
        else:
            buffer += c
    if buffer:
        saida.append(_bloco(buffer) or _rom_geral(buffer) or buffer)
    return "".join(saida)


def normalizar_nome(nome):
    """Remove acentos preservando a letra-base. É=E, Á=A, Ç=C.
    Aplica as substituições de LETRAS_ESPECIAIS antes de remover acentos.
    ROMANIZA o que nao for latino (japones, chines, russo, arabe...), para que
    nome em outro alfabeto tenha energia em vez de zero."""
    n = str(nome).upper()
    if any(ord(c) > 0x024F for c in n):
        n = romanizar(str(nome)).upper()
    for orig, sub in LETRAS_ESPECIAIS.items():
        n = n.replace(orig, sub)
    n = unicodedata.normalize("NFD", n)
    n = "".join(c for c in n if unicodedata.category(c) != "Mn")
    return "".join(c for c in n if c.isalpha())


def energia_nome(nome):
    """Soma as letras do nome. Acento não zera; a letra-base vale."""
    n = normalizar_nome(nome)
    return sum(LETRAS_BASE.get(c, 0) for c in n)


# ---- Regra WEB: digito e @ contam; pontuacao vale zero ----
SIMBOLO_WEB = {"@": 1}

def energia_nome_web(texto):
    """Soma o endereco como ele e usado de verdade.
    Letra pela tabela pitagorica, digito por si mesmo, @ vale 1,
    ponto, barra, hifen e espaco valem 0. Nao altera normalizar_nome."""
    s = str(texto or "").upper()
    for orig, sub in LETRAS_ESPECIAIS.items():
        s = s.replace(orig, sub)
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    total = 0
    for c in s:
        if "A" <= c <= "Z":
            total += LETRAS_BASE.get(c, 0)
        elif c.isdigit():
            total += int(c)
        elif c in SIMBOLO_WEB:
            total += SIMBOLO_WEB[c]
    return total


MESTRES = (11, 22, 33)

def reduzir(n, preservar_mestres=False):
    """Reduz a um dígito. Com preservar_mestres=True para em 11, 22 ou 33."""
    mestres = MESTRES if preservar_mestres else ()
    while n > 9 and n not in mestres:
        n = sum(int(d) for d in str(n))
    return n

def reduzir_dual(n):
    """Entrega os dois: número vigente (mestre quando houver) e base reduzida."""
    m = reduzir(n, preservar_mestres=True)
    if m in MESTRES:
        return {"numero": m, "base": sum(int(d) for d in str(m)), "mestre": True}
    return {"numero": m, "base": m, "mestre": False}


def energia_data(nasc, mestre=True):
    """Soma os dígitos da data AAAA-MM-DD e reduz.

    MESTRE NO CAMINHO DE VIDA (Antonio, 09/12): "ser mestre e merito de alma,
    no caso de Caminho de Vida". Se a soma dos digitos da data para EXATAMENTE
    em 11, 22 ou 33, esse e o Caminho de Vida — nao a reducao dele.
    Antes esta funcao reduzia sempre: 17/01/2000 (soma 11) devolvia 2 e a
    pessoa nunca via o 11 que ela realmente tem.
    `mestre=False` mantem o comportamento antigo para quem precisa da base
    reduzida (compatibilidade, por exemplo).
    """
    try:
        s = sum(int(c) for c in str(nasc) if c.isdigit())
        return reduzir(s, preservar_mestres=bool(mestre))
    except Exception:
        return None


def numero_pessoa(nome, nasc_iso):
    """Regra 3: N = reduzir(energia do nome + energia da data).

    A COMPATIBILIDADE usa a base REDUZIDA da data (mestre=False). Regra do
    Antonio: o 33 existe so na leitura, nao na compatibilidade — a MATRIZ nao
    tem linha 33. Sem isto, a data que para em 11 mudaria o numero de
    entrada na tabela e o casal/familia/equipe receberia outro grau.
    """
    en = energia_nome(nome)
    ed = energia_data(nasc_iso, mestre=False)
    if ed is None:
        return None
    return reduzir(en + ed)


# ------------------------------------------------------------
# CRUZAMENTO
# ------------------------------------------------------------
def _idx(num):
    return COLUNAS.index(num)


def obter_grau(n_linha, n_coluna):
    """Grau direcional. n_linha = primeiro nome da lista (topo).
    Retorna None no 22x22."""
    if n_linha == 22 and n_coluna == 22:
        return None
    try:
        return MATRIZ[n_linha][_idx(n_coluna)]
    except (KeyError, ValueError, IndexError):
        return None


def obter_rotulo(n_linha, n_coluna):
    if n_linha == 22 and n_coluna == 22:
        return ESPECIAL_22_22
    return GRAUS.get(obter_grau(n_linha, n_coluna), "Não catalogado")


def eh_dual(grau):
    """Dualidade: sempre que o cruzamento resultar em 2."""
    return grau == 2


def compatibilidade(n_linha, n_coluna):
    if n_linha == 22 and n_coluna == 22:
        return {"linha": n_linha, "coluna": n_coluna, "grau": None,
                "rotulo": ESPECIAL_22_22, "especial": True,
                "dual": False, "alerta_dualidade": None}
    g = obter_grau(n_linha, n_coluna)
    d = eh_dual(g)                          # ← grau, não (n1, n2)
    return {"linha": n_linha, "coluna": n_coluna, "grau": g,
            "rotulo": obter_rotulo(n_linha, n_coluna), "especial": False,
            "dual": d, "alerta_dualidade": ALERTA_DUALIDADE if d else None}
    return {"linha": n_linha, "coluna": n_coluna, "grau": g,
            "rotulo": obter_rotulo(n_linha, n_coluna), "especial": False,
            "dual": d,
            "alerta_dualidade": ALERTA_DUALIDADE if d else None}
