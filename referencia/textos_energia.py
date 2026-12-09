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

# Bloco do Pet por energia, nos 14 idiomas (D-11: biologico e tecnico).
# Fica aqui porque o Pet tem texto proprio — nao herda o generico, que fala
# de desejo e paixao e nao descreve comportamento animal.
try:
    from referencia.pet_trad import PET_TRAD as _PET_TRAD, texto as _pet_texto
except Exception:
    try:
        from pet_trad import PET_TRAD as _PET_TRAD, texto as _pet_texto
    except Exception:
        _PET_TRAD, _pet_texto = {}, None

try:
    from nome_energia import energia_nome_dual
except Exception:
    energia_nome_dual = None

PADRAO = "pt"

# Texto por produto x energia (D-02/D-06). Vazio ate a redacao: a cascata
# cai no generico, que e o comportamento atual. Formato:
#   {"nome_pet": {"pt": {5: "Afeto e carencia", ...}, "en": {...}}}
PRODUTO_CURTO = {
    "nome_pet": {
        "pt": {
            1: "Iniciativa e curiosidade",
            2: "Vínculo e sensibilidade",
            3: "Vivacidade e presença",
            4: "Rotina e território",
            5: "Afeto e carência",
            6: "Cuidado e convivência",
            7: "Observação e reserva",
            8: "Território e proteção",
            9: "Serenidade e companhia",
            11: "Companheirismo e parceria",
            22: "Guarda e estrutura",
            33: "Proteção do grupo",
        },
    },
    "nome_dominio": {
        "pt": {
            1: "Autoridade e pioneirismo",
            2: "Confiança e parceria",
            3: "Visibilidade e criatividade",
            4: "Solidez e organização",
            5: "Movimento e alcance",
            6: "Comunidade e cuidado",
            7: "Especialização e pesquisa",
            8: "Poder e autoridade",
            9: "Alcance global e propósito",
            11: "Projeção internacional",
            22: "Estrutura de longo prazo",
            33: "Comunidade e serviço",
        },
    },
    "nome_projeto": {
        "pt": {
            1: "Início e pioneirismo",
            2: "Aliança e parceria",
            3: "Comunicação e visibilidade",
            4: "Método e cronograma",
            5: "Expansão e alcance",
            6: "Equipe e responsabilidade",
            7: "Pesquisa e profundidade",
            8: "Resultado e autoridade",
            9: "Conclusão e legado",
            11: "Propósito e inspiração",
            22: "Construção em escala",
            33: "Impacto coletivo",
        },
    },
    "nome_evento": {
        "pt": {
            1: "Abertura e convocação",
            2: "Recepção e encontro",
            6: "Acolhimento e celebração",
            11: "Encontro e inspiração",
            22: "Estrutura e grande porte",
            33: "Encontro coletivo",
        },
    },
    "nome_canal": {
        "pt": {
            3: "Expressão e carisma",
            8: "Autoridade e influência",
            9: "Alcance e propósito",
            11: "Inspiração e alcance",
            22: "Estrutura de conteúdo",
            33: "Comunidade e propósito",
        },
    },
}

# Regra da Dualidade: o mestre herda o texto do numero base.
# 11 -> 2, 22 -> 4, 33 -> 6 (REGRA-DUALIDADE.md)
MESTRE_BASE = {11: 2, 22: 4, 33: 6}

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

NOTA_ENDERECO = {
 "pt": "A energia do endereço é a energia daquele lugar. Quando o nome aparece junto com outras informações, a energia muda — não por acaso, mas porque cada letra e cada número carregam a sua. Use esse endereço para as campanhas em que essa energia favorece.",
 "en": "The address energy is the energy of that place. When the name appears together with other information, the energy changes — not by chance, but because every letter and every number carries its own. Use that address for the campaigns where this energy works in your favour.",
 "es": "La energía de la dirección es la energía de ese lugar. Cuando el nombre aparece junto a otra información, la energía cambia — no por azar, sino porque cada letra y cada número llevan la suya. Use esa dirección para las campañas en que esa energía le favorece.",
 "it": "L'energia dell'indirizzo è l'energia di quel luogo. Quando il nome appare insieme ad altre informazioni, l'energia cambia — non per caso, ma perché ogni lettera e ogni numero portano la loro. Usi quell'indirizzo per le campagne in cui questa energia la favorisce.",
 "fr": "L'énergie de l'adresse est l'énergie de ce lieu. Quand le nom apparaît avec d'autres informations, l'énergie change — pas par hasard, mais parce que chaque lettre et chaque chiffre portent la leur. Utilisez cette adresse pour les campagnes où cette énergie vous favorise.",
 "de": "Die Energie der Adresse ist die Energie dieses Ortes. Erscheint der Name zusammen mit anderen Informationen, verändert sich die Energie — nicht zufällig, sondern weil jeder Buchstabe und jede Zahl ihre eigene tragen. Nutzen Sie diese Adresse für die Kampagnen, in denen diese Energie Ihnen nützt.",
 "ja": "アドレスのエネルギーは、その場所のエネルギーです。名前が他の情報と共に現れると、エネルギーは変わります。偶然ではなく、一文字一数字がそれぞれのエネルギーを持つからです。そのエネルギーが有利に働くキャンペーンに、そのアドレスをお使いください。",
 "zh": "地址的能量就是那个地方的能量。当名字与其他信息一起出现时，能量会改变——不是偶然，而是因为每个字母、每个数字都带着自己的能量。请把该地址用于这种能量对您有利的活动。",
 "ru": "Энергия адреса — это энергия того места. Когда имя появляется вместе с другой информацией, энергия меняется — не случайно, а потому что каждая буква и каждая цифра несут свою. Используйте этот адрес для кампаний, где эта энергия вам помогает.",
 "id": "Energi alamat adalah energi tempat itu. Ketika nama muncul bersama informasi lain, energinya berubah — bukan kebetulan, karena setiap huruf dan setiap angka membawa energinya sendiri. Gunakan alamat itu untuk kampanye yang diuntungkan oleh energi tersebut.",
 "tr": "Adresin enerjisi o yerin enerjisidir. İsim başka bilgilerle birlikte göründüğünde enerji değişir — tesadüfen değil, çünkü her harf ve her rakam kendi enerjisini taşır. Bu adresi, bu enerjinin size yarar sağladığı kampanyalar için kullanın.",
 "vi": "Năng lượng của địa chỉ là năng lượng của nơi đó. Khi tên xuất hiện cùng thông tin khác, năng lượng thay đổi — không phải ngẫu nhiên, mà vì mỗi chữ cái và mỗi con số đều mang năng lượng riêng. Hãy dùng địa chỉ đó cho những chiến dịch mà năng lượng ấy có lợi cho bạn.",
 "he": "האנרגיה של הכתובת היא האנרגיה של אותו מקום. כשהשם מופיע יחד עם מידע אחר, האנרגיה משתנה — לא במקרה, אלא מפני שכל אות וכל ספרה נושאות את שלהן. השתמשו בכתובת הזו לקמפיינים שבהם האנרגיה הזאת מיטיבה עמכם.",
 "ar": "طاقة العنوان هي طاقة ذلك المكان. عندما يظهر الاسم مع معلومات أخرى تتغيّر الطاقة — لا بالمصادفة، بل لأن كل حرف وكل رقم يحمل طاقته. استخدم ذلك العنوان في الحملات التي تفيدك فيها هذه الطاقة.",
}

def _idioma(lang):
    return lang if lang in CURTO else PADRAO

def _numero(n):
    try:
        return int(str(n).strip())
    except (TypeError, ValueError):
        return 0

def _dig(n):
    """Reduz para 1-9 preservando os mestres 11, 22 e 33."""
    n = _numero(n)
    if n <= 0:
        return 0
    while n > 9 and n not in (11, 22, 33):
        n = sum(int(d) for d in str(n))
    return n


def curto(numero, lang="pt", produto=""):
    """Uma linha sobre a energia. Usada em TODA linha da tabela.

    Cascata (decisao D-02/D-06):
      1. texto proprio do produto para aquela energia
      2. texto generico da energia
      3. texto do numero base do mestre (11->2, 22->4, 33->6)

    O degrau 3 corrige o defeito registrado em 05/12: _dig() preserva o mestre
    de proposito, e o dicionario so tem as chaves 1-9, entao curto(11)
    devolvia string vazia e o nome de energia mestra aparecia sem descricao.
    """
    n = _numero(numero)
    if not n:
        return ""
    idioma = _idioma(lang)
    tabela = CURTO.get(idioma) or CURTO[PADRAO]

    # 1. Pet: bloco proprio nos 14 idiomas. Vem ANTES do generico porque o
    #    texto generico fala de desejo e paixao, inadequado para animal (D-11).
    if produto == "nome_pet" and _pet_texto:
        achado_pet = _pet_texto(idioma, n, "curto")
        if achado_pet:
            return achado_pet

    # 2. texto proprio do produto — MAS SO NO IDIOMA PEDIDO.
    # DEFEITO CORRIGIDO (08/12): a cascata caia em PADRAO (portugues) antes de
    # tentar o generico traduzido. Como PRODUTO_CURTO so tem "pt" nos 5
    # produtos (nome_pet, nome_dominio, nome_projeto, nome_evento, nome_canal),
    # o cliente em INGLES, ARABE, JAPONES lia portugues no PDF — "Expressão e
    # carisma" aparecia no relatorio em ingles.
    # Agora: texto do produto SO se existir no idioma; senao cai no generico,
    # que tem os 14 idiomas. O pt continua igual.
    if produto:
        propio = PRODUTO_CURTO.get(produto) or {}
        achado = (propio.get(idioma) or {}).get(n)
        if achado:
            return achado

    # 2. texto generico da energia
    achado = tabela.get(n)
    if achado:
        return achado

    # 3. mestre cai no base
    base = MESTRE_BASE.get(n)
    if base:
        return tabela.get(base, "")
    return ""

def longo(numero, lang="pt", produto=""):
    """Paragrafo da energia. Usada SO quando o nome atinge o alvo.

    Mestres: obter_texto_energia recebe o proprio 11/22/33 e devolve vazio
    (ENERGIA_SEMANTICA so tem 1-9). A Regra da Dualidade manda explicar o par,
    entao o mestre cai no texto do base. Sem isto, todo nome que ATINGE uma
    energia mestra saia sem paragrafo no PDF.
    """
    n = _numero(numero)
    if not n:
        return ""
    idioma = _idioma(lang)
    # Pet: paragrafo proprio, coerente com comportamento animal
    if produto == "nome_pet" and _pet_texto:
        t_pet = _pet_texto(idioma, n, "longo")
        if t_pet:
            return t_pet
    texto = obter_texto_energia(n, idioma) or ""
    if texto:
        return texto
    base = MESTRE_BASE.get(n)
    if base:
        return obter_texto_energia(base, _idioma(lang)) or ""
    return ""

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
# AGGREGACAO DO NOME (Antonio, 09/12): o cliente digita so o nome e o
# produto calcula TODOS os enderecos onde esse nome vai aparecer — com o
# sufixo do pais dele. Antes:
#   - o padrao do canal era "<nome>.<plataforma>.com", que nao existe: o
#     canal do YouTube e youtube.com/<nome>, nao a1elos.youtube.com;
#   - tudo em http, e hoje e https;
#   - faltava o caminho curto com /c/ e /@, que e como os canais vivem.
PADROES_ENDERECO = {
    "nome_canal": [
        "https://www.youtube.com/@{s}",
        "https://www.youtube.com/c/{s}",
        "https://www.youtube.com/{s}",
        "https://www.twitch.tv/{s}",
        "https://www.tiktok.com/@{s}",
        "https://www.instagram.com/{s}",
    ],
    "nome_dominio": [
        "https://www.{s}.com",
        "https://www.{s}.com.br",
        "https://www.{s}.net",
        "https://www.{s}.org",
        "https://www.{s}.com.br/blog",
    ],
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


NOTA_ENDERECO = {
 "pt": "A energia do endereço é a energia daquele lugar. Quando o nome aparece junto com outras informações, a energia muda — não por acaso, mas porque cada letra e cada número carregam a sua. Use esse endereço para as campanhas em que essa energia favorece.",
 "en": "The address energy is the energy of that place. When the name appears together with other information, the energy changes — not by chance, but because every letter and every number carries its own. Use that address for the campaigns where this energy works in your favour.",
 "es": "La energía de la dirección es la energía de ese lugar. Cuando el nombre aparece junto a otra información, la energía cambia — no por azar, sino porque cada letra y cada número llevan la suya. Use esa dirección para las campañas en que esa energía le favorece.",
 "it": "L'energia dell'indirizzo è l'energia di quel luogo. Quando il nome appare insieme ad altre informazioni, l'energia cambia — non per caso, ma perché ogni lettera e ogni numero portano la loro. Usi quell'indirizzo per le campagne in cui questa energia la favorisce.",
 "fr": "L'énergie de l'adresse est l'énergie de ce lieu. Quand le nom apparaît avec d'autres informations, l'énergie change — pas par hasard, mais parce que chaque lettre et chaque chiffre portent la leur. Utilisez cette adresse pour les campagnes où cette énergie vous favorise.",
 "de": "Die Energie der Adresse ist die Energie dieses Ortes. Erscheint der Name zusammen mit anderen Informationen, verändert sich die Energie — nicht zufällig, sondern weil jeder Buchstabe und jede Zahl ihre eigene tragen. Nutzen Sie diese Adresse für die Kampagnen, in denen diese Energie Ihnen nützt.",
 "ja": "アドレスのエネルギーは、その場所のエネルギーです。名前が他の情報と共に現れると、エネルギーは変わります。偶然ではなく、一文字一数字がそれぞれのエネルギーを持つからです。そのエネルギーが有利に働くキャンペーンに、そのアドレスをお使いください。",
 "zh": "地址的能量就是那个地方的能量。当名字与其他信息一起出现时，能量会改变——不是偶然，而是因为每个字母、每个数字都带着自己的能量。请把该地址用于这种能量对您有利的活动。",
 "ru": "Энергия адреса — это энергия того места. Когда имя появляется вместе с другой информацией, энергия меняется — не случайно, а потому что каждая буква и каждая цифра несут свою. Используйте этот адрес для кампаний, где эта энергия вам помогает.",
 "id": "Energi alamat adalah energi tempat itu. Ketika nama muncul bersama informasi lain, energinya berubah — bukan kebetulan, karena setiap huruf dan setiap angka membawa energinya sendiri. Gunakan alamat itu untuk kampanye yang diuntungkan oleh energi tersebut.",
 "tr": "Adresin enerjisi o yerin enerjisidir. İsim başka bilgilerle birlikte göründüğünde enerji değişir — tesadüfen değil, çünkü her harf ve her rakam kendi enerjisini taşır. Bu adresi, bu enerjinin size yarar sağladığı kampanyalar için kullanın.",
 "vi": "Năng lượng của địa chỉ là năng lượng của nơi đó. Khi tên xuất hiện cùng thông tin khác, năng lượng thay đổi — không phải ngẫu nhiên, mà vì mỗi chữ cái và mỗi con số đều mang năng lượng riêng. Hãy dùng địa chỉ đó cho những chiến dịch mà năng lượng ấy có lợi cho bạn.",
 "he": "האנרגיה של הכתובת היא האנרגיה של אותו מקום. כשהשם מופיע יחד עם מידע אחר, האנרגיה משתנה — לא במקרה, אלא מפני שכל אות וכל ספרה נושאות את שלהן. השתמשו בכתובת הזו לקמפיינים שבהם האנרגיה הזאת מיטיבה עמכם.",
 "ar": "طاقة العنوان هي طاقة ذلك المكان. عندما يظهر الاسم مع معلومات أخرى تتغيّر الطاقة — لا بالمصادفة، بل لأن كل حرف وكل رقم يحمل طاقته. استخدم ذلك العنوان في الحملات التي تفيدك فيها هذه الطاقة.",
}


def nota_endereco(lang="pt"):
    """Enquadramento da energia do endereco. Nao e erro: e a energia do lugar."""
    return NOTA_ENDERECO.get(str(lang or "pt").split("-")[0].lower()) or NOTA_ENDERECO["pt"]