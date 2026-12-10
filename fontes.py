# -*- coding: utf-8 -*-
# ================================================================
# fontes.py — FONTE ÚNICA DE VERDADE das fontes de PDF (A1ELOS)
# REGRA DE OURO: nenhum outro arquivo do projeto decide fonte.
# Todo gerador de PDF chama: fonte_para(lang) e preparar_texto(txt, lang).
# ================================================================
import os, logging
logger = logging.getLogger(__name__)

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.cidfonts import UnicodeCIDFont

# --- Registro já feito? evita registrar duas vezes ---
_REGISTRADO = False

# Candidatos de caminho de fonte TTF (ordem: local -> projeto -> sistema)
_CAMINHOS = {
    "DejaVu": [
        "static/fonts/DejaVuSans.ttf", "fonts/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ],
    "DejaVu-Bold": [
        "static/fonts/DejaVuSans-Bold.ttf", "fonts/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ],
    "NotoSansVi": [
        "static/fonts/NotoSans-Regular.ttf", "fonts/NotoSans-Regular.ttf",
    ],
    "NotoSansVi-Bold": [
        "static/fonts/NotoSans-Bold.ttf", "fonts/NotoSans-Bold.ttf",
    ],
    "NotoSansHebrew": [
        "static/fonts/NotoSansHebrew-Regular.ttf", "fonts/NotoSansHebrew-Regular.ttf",
    ],
    "NotoNaskhArabic": [
        "static/fonts/NotoNaskhArabic-Regular.ttf", "fonts/NotoNaskhArabic-Regular.ttf",
    ],
    # CJK EMBUTIDO (10/12): sem TTF de verdade, japones e chines imprimiam
    # "\x00\x00" no PDF. As fontes CID do ReportLab (Heisei/STSong) nao
    # servem: o ReportLab nao consegue mapear familia/estilo delas em
    # Paragraph, e a STSong nem registra. Estas duas vem do Noto (SIL OFL).
    "NotoSansJP": ["static/fonts/NotoSansJP-Regular.ttf",
                   "fonts/NotoSansJP-Regular.ttf"],
    "NotoSansSC": ["static/fonts/NotoSansSC-Regular.ttf",
                   "fonts/NotoSansSC-Regular.ttf"],
    "NotoSansJP-Bold": ["static/fonts/NotoSansJP-Regular.ttf",
                        "fonts/NotoSansJP-Regular.ttf"],
    "NotoSansSC-Bold": ["static/fonts/NotoSansSC-Regular.ttf",
                        "fonts/NotoSansSC-Regular.ttf"],
}

def _registrar_ttf(nome_fonte, nome_registro):
    for p in _CAMINHOS.get(nome_fonte, []):
        try:
            if os.path.exists(p):
                pdfmetrics.registerFont(TTFont(nome_registro, p, subfontIndex=0))
                # ReportLab exige a FAMILIA registrada (nao so a fonte) para que
                # Paragraph aceite o fontName. Sem esta linha, todo Paragraph em
                # arabe/hebraico estoura "Can't map determine family/bold/italic"
                # e o PDF sai vazio.
                try:
                    pdfmetrics.registerFontFamily(
                        nome_registro, normal=nome_registro, bold=nome_registro,
                        italic=nome_registro, boldItalic=nome_registro)
                except Exception:
                    pass
                return True
        except Exception:
            continue
    return False

def registrar_tudo():
    """Registra TODAS as fontes dos 14 idiomas. Chame 1x na inicialização."""
    global _REGISTRADO
    if _REGISTRADO:
        return
    # Latinos + cirílico (ru) + turco (tr) + vietnamita (parcial)
    _registrar_ttf("DejaVu", "DejaVu")
    _registrar_ttf("DejaVu-Bold", "DejaVu-Bold")
    # Vietnamita completo (diacríticos ư, ữ, ộ...)
    _registrar_ttf("NotoSansVi", "NotoSansVi")
    _registrar_ttf("NotoSansVi-Bold", "NotoSansVi-Bold")
    # Hebraico
    _registrar_ttf("NotoSansHebrew", "NotoSansHebrew")
    # Árabe
    _registrar_ttf("NotoNaskhArabic", "NotoNaskhArabic")
    # CJK — TTF de verdade primeiro (imprime glifo); CID como ultimo recurso
    _registrar_ttf("NotoSansJP", "NotoSansJP")
    _registrar_ttf("NotoSansSC", "NotoSansSC")
    _registrar_ttf("NotoSansJP-Bold", "NotoSansJP-Bold")
    _registrar_ttf("NotoSansSC-Bold", "NotoSansSC-Bold")
    for cid in ("HeiseiKakuGo-W5", "HeiseiMin-W3", "STSong-Light"):
        try:
            pdfmetrics.registerFont(UnicodeCIDFont(cid))
        except Exception:
            pass
    _REGISTRADO = True
    logger.info("fontes.py: registro de fontes dos 14 idiomas concluído")

# ===== MAPA ÚNICO: idioma -> (regular, bold) =====
FONTE_POR_IDIOMA = {
    "pt": ("DejaVu", "DejaVu-Bold"),
    "en": ("DejaVu", "DejaVu-Bold"),
    "es": ("DejaVu", "DejaVu-Bold"),
    "it": ("DejaVu", "DejaVu-Bold"),
    "fr": ("DejaVu", "DejaVu-Bold"),
    "de": ("DejaVu", "DejaVu-Bold"),
    "id": ("DejaVu", "DejaVu-Bold"),
    "tr": ("DejaVu", "DejaVu-Bold"),
    "ru": ("DejaVu", "DejaVu-Bold"),
    "vi": ("NotoSansVi", "NotoSansVi-Bold"),       # cai em DejaVu se Noto não existir
    # ARABE E HEBRAICO USAM DEJAVU (08/12)
    # Motivo medido: NotoNaskhArabic e NotoSansHebrew NAO tem glifos latinos
    # (cmap sem 'A', sem 'a'), entao "Maria Silva" saia em branco, e o shaping
    # do proprio ReportLab ja renderiza o arabe corretamente. DejaVu cobre
    # latino + arabe + hebraico no mesmo paragrafo, sem preparacao manual.
    # A preparacao (reshaper+bidi) continua existindo, mas NAO e aplicada
    # aqui: aplicar por cima do shaping do ReportLab inverte o texto.
    "he": ("DejaVu", "DejaVu-Bold"),
    "ar": ("DejaVu", "DejaVu-Bold"),
    # ja/zh: TTF embutida. Antes apontavam para CID do ReportLab, que
    # imprimia "\x00" (o texto estava traduzido, mas o glifo nao saia).
    "ja": ("NotoSansJP", "NotoSansJP-Bold"),
    "zh": ("NotoSansSC", "NotoSansSC-Bold"),
}
IDIOMAS_RTL = {"he", "ar"}

def fonte_para(lang):
    """Única função de consulta de fonte. Nunca retorna Helvetica."""
    registrar_tudo()
    reg, bold = FONTE_POR_IDIOMA.get(lang, ("DejaVu", "DejaVu-Bold"))
    # Rede de segurança: se a fonte pedida não foi registrada, cai em DejaVu
    try:
        pdfmetrics.getFont(reg)
    except Exception:
        reg, bold = "DejaVu", "DejaVu-Bold"
    return reg, bold

# ===== SHAPING/BIDI para árabe e hebraico =====
try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    _BIDI_OK = True
except Exception:
    _BIDI_OK = False

FONTE_LATINA = "DejaVu"


def latinizar_para_rtl(texto, lang):
    """Envolve trechos latinos em <font> para nao sumirem no PDF arabe/hebraico.

    DEFEITO (08/12): NotoNaskhArabic e NotoSansHebrew NAO tem glifos latinos
    (verificado: 'A' e 'a' ausentes do cmap). Num PDF em arabe, "Maria Silva"
    era impresso em branco — o cliente via a compatibilidade sem os nomes.
    Aqui cada sequencia latina recebe a fonte DejaVu; o resto fica na arabe.
    """
    if not texto or lang not in IDIOMAS_RTL:
        return texto
    import re as _re
    def _troca(m):
        return '<font name="%s">%s</font>' % (FONTE_LATINA, m.group(0))
    # sequencias com letras latinas (com acento), digitos e pontuacao de nome
    return _re.sub(r"[A-Za-z\u00C0-\u024F][A-Za-z\u00C0-\u024F0-9 .,'\-]*",
                   _troca, str(texto))


def preparar_texto(texto, lang):
    """IDENTIDADE — nao transforma nada.

    DEFEITO HISTORICO (corrigido 08/12): esta funcao aplicava
    arabic_reshaper + bidi ANTES de o ReportLab desenhar. Como o ReportLab ja
    faz o shaping correto para fonte TTF, a preparacao manual invertia o texto
    ('توافق الفريق' virava 'ﻖﻳﺮﻔﻟﺍ ﻖﻓﺍﻮﺗ') e, aplicada duas vezes, desfazia a si
    mesma. Medido: fonte DejaVu SEM preparacao imprime o arabe certo, com nome
    latino e acento no meio.

    Mantida como identidade para nao quebrar as chamadas existentes.
    """
    return texto