# -*- coding: utf-8 -*-
"""referencia/textos_energia.py
Camada de TEXTO das energias nos cards de nome.
CURTO  -> uma linha por energia. Aparece em toda linha da tabela que NAO atingiu o alvo,
          para o consulente decidir se aceita ou nao aquela energia.
LONGO  -> paragrafo da energia. Aparece apenas quando o nome ATINGE a energia alvo.
          Fonte: referencia.semantica (camada de autoridade, 14 idiomas).
Tambem monta os enderecos virtuais (canal e dominio) e calcula a energia de cada um.
"""
import unicodedata

try:
    from referencia.semantica import obter_texto_energia
except Exception:
    from semantica import obter_texto_energia

try:
    from nome_energia import energia_nome_dual
except Exception:
    energia_nome_dual = None

PADRAO = "pt"

CURTO = {
 "pt": {1: "Iniciativa e começo", 2: "Cooperação e parceria", 3: "Expressão e brilho",
        4: "Estrutura e trabalho", 5: "Desejo e movimento", 6: "Espiritualidade e cuidado",
        7: "Sabedoria e estudo", 8: "Poder e realização", 9: "Conclusão e maturidade"},
 "en": {1: "Initiative and beginnings", 2: "Cooperation and partnership", 3: "Expression and radiance",
        4: "Structure and work", 5: "Desire and movement", 6: "Spirituality and care",
        7: "Wisdom and study", 8: "Power and achievement", 9: "Closure and maturity"},
 "es": {1: "Iniciativa y comienzo", 2: "Cooperación y alianza", 3: "Expresión y brillo",
        4: "Estructura y trabajo", 5: "Deseo y movimiento", 6: "Espiritualidad y cuidado",
        7: "Sabiduría y estudio", 8: "Poder y logro", 9: "Cierre y madurez"},
 "it": {1: "Iniziativa e inizio", 2: "Cooperazione e alleanza", 3: "Espressione e splendore",
        4: "Struttura e lavoro", 5: "Desiderio e movimento", 6: "Spiritualità e cura",
        7: "Saggezza e studio", 8: "Potere e realizzazione", 9: "Chiusura e maturità"},
 "fr": {1: "Initiative et commencement", 2: "Coopération et alliance", 3: "Expression et éclat",
        4: "Structure et travail", 5: "Désir et mouvement", 6: "Spiritualité et soin",
        7: "Sagesse et étude", 8: "Pouvoir et accomplissement", 9: "Achèvement et maturité"},
 "de": {1: "Initiative und Neubeginn", 2: "Kooperation und Partnerschaft", 3: "Ausdruck und Strahlkraft",
        4: "Struktur und Arbeit", 5: "Verlangen und Bewegung", 6: "Spiritualität und Fürsorge",
        7: "Weisheit und Studium", 8: "Macht und Verwirklichung", 9: "Abschluss und Reife"},
 "ja": {1: "主導と始まり", 2: "協調と提携", 3: "表現と輝き", 4: "構造と労働",
        5: "欲望と流動", 6: "霊性と慈しみ", 7: "知恵と探究", 8: "力と達成", 9: "完結と成熟"},
 "zh": {1: "主动与开端", 2: "合作与结盟", 3: "表达与光芒", 4: "结构与实干",
        5: "欲望与流动", 6: "灵性与关怀", 7: "智慧与钻研", 8: "权力与成就", 9: "收束与成熟"},
 "ru": {1: "Инициатива и начало", 2: "Сотрудничество и союз", 3: "Выражение и сияние",
        4: "Структура и труд", 5: "Желание и движение", 6: "Духовность и забота",
        7: "Мудрость и познание", 8: "Власть и свершение", 9: "Завершение и зрелость"},
 "id": {1: "Inisiatif dan awal", 2: "Kerja sama dan kemitraan", 3: "Ekspresi dan kilau",
        4: "Struktur dan kerja", 5: "Hasrat dan gerak", 6: "Spiritualitas dan kepedulian",
        7: "Kebijaksanaan dan studi", 8: "Kekuatan dan pencapaian", 9: "Penutupan dan kedewasaan"},
 "tr": {1: "Girişim ve başlangıç", 2: "İş birliği ve ortaklık", 3: "İfade ve ışıltı",
        4: "Yapı ve emek", 5: "Arzu ve hareket", 6: "Tinsellik ve şefkat",
        7: "Bilgelik ve öğrenme", 8: "Güç ve başarı", 9: "Tamamlanma ve olgunluk"},
 "vi": {1: "Chủ động và khởi đầu", 2: "Hợp tác và kết nối", 3: "Biểu đạt và rạng rỡ",
        4: "Cấu trúc và lao động", 5: "Khát khao và chuyển động", 6: "Tâm linh và chăm sóc",
        7: "Trí tuệ và nghiên cứu", 8: "Quyền lực và thành tựu", 9: "Khép lại và trưởng thành"},
 "he": {1: "יוזמה והתחלה", 2: "שיתוף פעולה וברית", 3: "ביטוי וזוהר", 4: "מבנה ועמל",
        5: "תשוקה ותנועה", 6: "רוחניות וטיפול", 7: "חכמה ולמידה", 8: "כוח והגשמה", 9: "סגירה ובגרות"},
 "ar": {1: "المبادرة والبداية", 2: "التعاون والشراكة", 3: "التعبير والإشراق", 4: "البنية والعمل",
        5: "الرغبة والحركة", 6: "الروحانية والرعاية", 7: "الحكمة والدراسة", 8: "القوة والإنجاز",
        9: "الإتمام والنضج"},
}

SEM_VARIACAO = {
 "pt": "Busque outras energias ou títulos para modificar a energia do texto.",
 "en": "Try other energies or titles to change the energy of the text.",
 "es": "Busca otras energías o títulos para cambiar la energía del texto.",
 "it": "Cerca altre energie o titoli per cambiare l'energia del testo.",
 "fr": "Cherchez d'autres énergies ou titres pour modifier l'énergie du texte.",
 "de": "Suchen Sie andere Energien oder Titel, um die Energie des Textes zu verändern.",
 "ja": "テキストのエネルギーを変えるには、別のエネルギーや肩書きをお試しください。",
 "zh": "请尝试其他能量或头衔，以改变文本的能量。",
 "ru": "Попробуйте другие энергии или титулы, чтобы изменить энергию текста.",
 "id": "Coba energi atau gelar lain untuk mengubah energi teks.",
 "tr": "Metnin enerjisini değiştirmek için başka enerjiler veya unvanlar deneyin.",
 "vi": "Hãy thử năng lượng hoặc danh xưng khác để thay đổi năng lượng của văn bản.",
 "he": "נסו אנרגיות או תארים אחרים כדי לשנות את אנרגיית הטקסט.",
 "ar": "جرّب طاقات أو ألقابًا أخرى لتغيير طاقة النص.",
}

def _idioma(lang):
    return lang if lang in CURTO else PADRAO

def _numero(n):
    try:
        return int(str(n).strip())
    except (TypeError, ValueError):
        return 0

def curto(numero, lang="pt"):
    """Uma linha sobre a energia. Usada em TODA linha da tabela."""
    n = _numero(numero)
    if n in (11, 22, 33):
        n = _dig(n)
    if not n:
        return ""
    return (CURTO.get(_idioma(lang)) or CURTO[PADRAO]).get(n, "")

def longo(numero, lang="pt"):
    """Paragrafo da energia. Usada SO quando o nome atinge o alvo."""
    n = _numero(numero)
    if not n:
        return ""
    return obter_texto_energia(n, _idioma(lang)) or ""

def dica_variacao(lang="pt"):
    """Recado quando nao existe variacao viavel do nome pesquisado."""
    return SEM_VARIACAO.get(_idioma(lang)) or SEM_VARIACAO[PADRAO]

def slug(nome):
    """Transforma o nome no miolo de um endereco virtual: a1elos."""
    s = unicodedata.normalize("NFD", str(nome or ""))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return "".join(c for c in s.lower() if c.isalnum())

# Padroes de endereco por produto. Acrescente ou remova linhas a vontade:
# cada item e um texto com {s} (o nome) e {p} (a plataforma).
PADROES_ENDERECO = {
    "nome_canal":   ["http://www.{s}.{p}.com", "http://www.{s}.{p}.com.br"],
    "nome_dominio": ["http://www.{s}.com", "http://www.{s}.com.br"],
}

def enderecos(produto, nome, plataforma="", web=True):
    """Lista [(url, energia)] dos enderecos virtuais do produto.

    Se o consulente ja digitou o endereco completo, ele e usado como veio.
    Se digitou so o nome, o endereco e montado pelo padrao do produto.
    """
    if energia_nome_dual is None:
        return []
    bruto = str(nome or "").strip()
    if not bruto:
        return []
    parece_endereco = "://" in bruto or ("." in bruto and " " not in bruto)
    if parece_endereco:
        url = bruto if "://" in bruto else "http://" + bruto
        return [(url, energia_nome_dual(url, web=web).get("energia", 0))]
    modelos = PADROES_ENDERECO.get(produto)
    if not modelos:
        return []
    s = slug(bruto)
    if not s:
        return []
    p = slug(plataforma) or "site"
    saida, vistos = [], set()
    for m in modelos:
        url = m.format(s=s, p=p)
        if url in vistos:
            continue
        vistos.add(url)
        e = energia_nome_dual(url, web=web).get("energia", 0)
        saida.append((url, e))
    return saida
