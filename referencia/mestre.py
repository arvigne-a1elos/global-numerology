# -*- coding: utf-8 -*-
"""Bloco do MESTRE — o que o cliente ve quando o numero e 11, 22 ou 33.

Regra do Antonio (09/12): "o 33 e energia 6 reduzida, o 11 e 2, o 22 e 4. Eles
devem ser APRESENTADOS ao cliente e junto com eles um texto complementar da
energia mestre anterior, nos casos em que ela aparecer. Nao e menos informacao,
e mais informacao."

Ou seja: quando a soma para em 11, o PDF mostra
    Caminho de Vida 11 — Inspiracao Divina   (e a energia 2 em destaque)
e um paragrafo dizendo que 11 e a vibracao mestra do 2, o que ela acrescenta e
o que ela cobra. Sem esse paragrafo, "11" fica solto e o cliente nao sabe o que
fazer com ele.

Este modulo so usa texto que JA EXISTE (CAM_I18N / SIG_I18N / EXPRESS_33) mais
o molde traduzido nos 14 idiomas. Nenhum texto semantico novo e inventado —
a regra de congelamento de 08/12 continua valendo.
"""
from __future__ import annotations

MESTRE_BASE = {11: 2, 22: 4, 33: 6}

# Nome do mestre como o cliente o conhece (vem do CAM_I18N, que ja e traduzido).
# Molde da frase de ligacao: {m} = mestre, {b} = energia base, {n} = nome do
# mestre, {t} = texto do mestre (CAM_I18N).
MOLDE = {
    "pt": "Aqui aparece uma vibração mestra: o {m} é a forma elevada do {b}. "
          "A energia de base é {b} — é ela que está em jogo no dia a dia. O {m} "
          "acrescenta o que o {b} sozinho não alcança, e cobra um preço mais alto "
          "por isso. Chama-se {n}: {t}",
    "en": "A master vibration appears here: {m} is the higher form of {b}. "
          "The base energy is {b} — that is what plays out day to day. {m} adds "
          "what {b} alone cannot reach, and asks a higher price for it. It is "
          "called {n}: {t}",
    "es": "Aquí aparece una vibración maestra: el {m} es la forma elevada del {b}. "
          "La energía de base es {b} — es la que está en juego en el día a día. "
          "El {m} añade lo que el {b} solo no alcanza, y cobra un precio más alto "
          "por ello. Se llama {n}: {t}",
    "it": "Qui compare una vibrazione maestra: il {m} è la forma elevata del {b}. "
          "L'energia di base è {b} — è quella in gioco ogni giorno. Il {m} "
          "aggiunge ciò che il {b} da solo non raggiunge, e chiede un prezzo più "
          "alto per questo. Si chiama {n}: {t}",
    "fr": "Une vibration maîtresse apparaît ici : le {m} est la forme élevée du "
          "{b}. L'énergie de base est {b} — c'est elle qui se joue au quotidien. "
          "Le {m} ajoute ce que le {b} seul ne peut atteindre, et en demande un "
          "prix plus élevé. Il s'appelle {n} : {t}",
    "de": "Hier erscheint eine Meisterschwingung: die {m} ist die erhöhte Form der "
          "{b}. Die Grundenergie ist {b} — sie wirkt im Alltag. Die {m} fügt "
          "hinzu, was die {b} allein nicht erreicht, und verlangt dafür einen "
          "höheren Preis. Sie heißt {n}: {t}",
    "ja": "ここにマスター数が現れます。{m}は{b}の高次の形です。基本のエネルギーは{b}で、"
          "日々に働くのはこちらです。{m}は{b}だけでは届かないものを加え、その分高い"
          "代償を求めます。その名は{n}：{t}",
    "zh": "此处出现大师数：{m} 是 {b} 的高阶形态。基础能量是 {b}，日常起作用的是它。"
          "{m} 补上了 {b} 单独达不到的部分，也因此索取更高的代价。它的名字是 {n}：{t}",
    "ru": "Здесь появляется мастер-вибрация: {m} — возвышенная форма {b}. "
          "Базовая энергия — {b}, именно она действует в повседневности. {m} "
          "добавляет то, чего {b} в одиночку не достигает, и требует за это "
          "более высокую цену. Её имя — {n}: {t}",
    "id": "Di sini muncul vibrasi master: {m} adalah bentuk luhur dari {b}. "
          "Energi dasarnya adalah {b} — itulah yang bekerja sehari-hari. {m} "
          "menambahkan apa yang tidak dapat dicapai {b} sendirian, dan meminta "
          "harga yang lebih tinggi untuk itu. Namanya {n}: {t}",
    "tr": "Burada bir usta titreşim görünür: {m}, {b}'nin yükselmiş biçimidir. "
          "Temel enerji {b}'dir — günlük hayatta işleyen odur. {m}, {b}'nin tek "
          "başına ulaşamadığını ekler ve bunun için daha yüksek bir bedel ister. "
          "Adı {n}: {t}",
    "vi": "Ở đây xuất hiện một rung động bậc thầy: {m} là dạng nâng cao của {b}. "
          "Năng lượng nền là {b} — chính nó vận hành hằng ngày. {m} bổ sung điều "
          "mà {b} một mình không đạt tới, và đòi một cái giá cao hơn cho điều đó. "
          "Tên của nó là {n}: {t}",
    "he": "כאן מופיע רטט מאסטר: {m} הוא הצורה המוגברת של {b}. אנרגיית הבסיס היא "
          "{b} — היא הפועלת ביום־יום. {m} מוסיף את מה ש־{b} לבדו אינו משיג, "
          "ודורש על כך מחיר גבוה יותר. שמו {n}: {t}",
    "ar": "تظهر هنا ذبذبة أستاذية: {m} هو الصيغة الأعلى للـ {b}. طاقة الأساس هي "
          "{b} — وهي التي تعمل في الحياة اليومية. يضيف {m} ما لا يبلغه {b} "
          "وحده، ويطلب ثمناً أعلى لذلك. اسمه {n}: {t}",
}


def eh_mestre(n):
    try:
        return int(n) in (11, 22, 33)
    except (TypeError, ValueError):
        return False


def texto_mestre(n, lang="pt"):
    """Paragrafo complementar para o mestre `n`, no idioma pedido.

    Devolve "" quando nao ha mestre. Usa o nome e o texto do CAM_I18N (que ja
    existe nos 14 idiomas) e o molde acima.
    """
    if not eh_mestre(n):
        return ""
    from dicionarios import get_cam
    n = int(n)
    base = MESTRE_BASE[n]
    nome, txt = get_cam(n, lang)
    if not nome:
        nome = "Mestre %d" % n
    molde = MOLDE.get(lang) or MOLDE["pt"]
    try:
        return molde.format(m=n, b=base, n=nome, t=txt or "")
    except (KeyError, IndexError):
        return ""
