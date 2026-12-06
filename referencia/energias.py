# -*- coding: utf-8 -*-
"""referencia/energias.py - fonte unica dos ROTULOS das 9 energias, 14 idiomas.

DECISAO 05/12/2026 - opcao C (hibrida):
  doutrina -> rotulo oficial. PDF e todo texto entregue ao cliente.
  curto    -> contração do MESMO conceito, so onde a largura exigir.
              Nunca sinonimo: abrevia a palavra doutrinaria, nao troca a ideia.

Estado de hoje: curto identico a doutrina nas 9 energias e nos 14 idiomas.
O campo existe para o mecanismo hibrido; o dado nao diverge.

Mestres 11/22/33 herdam do base 2/4/6 (decisao 1a).

PROIBIDO: qualquer outro arquivo definir rotulo de energia.
Descricoes: ENERGIA_DESC em static/produtos.js, ja nos 14 idiomas.
"""

ROTULOS = {
    1: {"pt": "Iniciativa", "en": "Initiative", "es": "Iniciativa", "it": "Iniziativa",
        "fr": "Initiative", "de": "Initiative", "ja": "主導性", "zh": "主动",
        "ru": "Инициатива", "id": "Inisiatif", "tr": "İnisiyatif", "vi": "Khởi xướng",
        "he": "יוזמה", "ar": "المبادرة"},
    2: {"pt": "Sensibilidade", "en": "Sensitivity", "es": "Sensibilidad", "it": "Sensibilità",
        "fr": "Sensibilité", "de": "Sensibilität", "ja": "感受性", "zh": "敏感",
        "ru": "Чувствительность", "id": "Sensitivitas", "tr": "Hassasiyet", "vi": "Nhạy cảm",
        "he": "רגישות", "ar": "الحساسية"},
    3: {"pt": "Brilho", "en": "Brilliance", "es": "Brillo", "it": "Splendore",
        "fr": "Éclat", "de": "Ausstrahlung", "ja": "輝き", "zh": "光芒",
        "ru": "Яркость", "id": "Kecerlangan", "tr": "Işıltı", "vi": "Tỏa sáng",
        "he": "זוהר", "ar": "الإشراق"},
    4: {"pt": "Estrutura", "en": "Structure", "es": "Estructura", "it": "Struttura",
        "fr": "Structure", "de": "Struktur", "ja": "構造", "zh": "结构",
        "ru": "Структура", "id": "Struktur", "tr": "Yapı", "vi": "Cấu trúc",
        "he": "מבנה", "ar": "البنية"},
    5: {"pt": "Desejo", "en": "Desire", "es": "Deseo", "it": "Desiderio",
        "fr": "Désir", "de": "Verlangen", "ja": "欲望", "zh": "欲望",
        "ru": "Желание", "id": "Hasrat", "tr": "Arzu", "vi": "Khát khao",
        "he": "תשוקה", "ar": "الرغبة"},
    6: {"pt": "Espiritualidade", "en": "Spirituality", "es": "Espiritualidad", "it": "Spiritualità",
        "fr": "Spiritualité", "de": "Spiritualität", "ja": "霊性", "zh": "灵性",
        "ru": "Духовность", "id": "Spiritualitas", "tr": "Tinsellik", "vi": "Tâm linh",
        "he": "רוחניות", "ar": "الروحانية"},
    7: {"pt": "Sabedoria", "en": "Wisdom", "es": "Sabiduría", "it": "Saggezza",
        "fr": "Sagesse", "de": "Weisheit", "ja": "知恵", "zh": "智慧",
        "ru": "Мудрость", "id": "Kebijaksanaan", "tr": "Bilgelik", "vi": "Trí tuệ",
        "he": "חכמה", "ar": "الحكمة"},
    8: {"pt": "Poder", "en": "Power", "es": "Poder", "it": "Potere",
        "fr": "Pouvoir", "de": "Macht", "ja": "力", "zh": "权力",
        "ru": "Власть", "id": "Kekuatan", "tr": "Güç", "vi": "Sức mạnh",
        "he": "כוח", "ar": "القوة"},
    9: {"pt": "Maturidade", "en": "Maturity", "es": "Madurez", "it": "Maturità",
        "fr": "Maturité", "de": "Reife", "ja": "成熟", "zh": "成熟",
        "ru": "Зрелость", "id": "Kedewasaan", "tr": "Olgunluk", "vi": "Trưởng thành",
        "he": "בגרות", "ar": "النضج"},
}

# Contração por idioma. Hoje identico ao doutrinario; preencher so se a
# largura exigir. Ex.: CURTO[6]["pt"] = "Espírito" (mesma ideia, mais curta).
CURTO = {}

MESTRES = {11: 2, 22: 4, 33: 6}

IDIOMAS = ("pt", "en", "es", "it", "fr", "de", "ja", "zh",
           "ru", "id", "tr", "vi", "he", "ar")


def rotulo(numero, lang="pt", curto=False):
    """Rotulo da energia. Mestres 11/22/33 herdam do base 2/4/6."""
    try:
        n = int(numero or 0)
    except (TypeError, ValueError):
        return ""
    n = MESTRES.get(n, n)
    lg = str(lang or "pt").split("-")[0].lower()
    if curto and CURTO.get(n, {}).get(lg):
        return CURTO[n][lg]
    base = ROTULOS.get(n) or {}
<<<<<<< HEAD
    return base.get(lg) or base.get("pt", "")
=======
    return base.get(lg) or base.get("pt", "")
>>>>>>> 22e9ae02ae8886e7a3bde122bba0d2d975cee15d
