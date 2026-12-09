# -*- coding: utf-8 -*-
"""A1ELOS - energia de nomes, romanizacao e sugestao por energia alvo (v3).
Regra: nomes em escrita latina em TODOS os idiomas (numerologia pitagorica
so atribui valor a A-Z). O banco e construido e verificado no import.
"""
import unicodedata
from referencia.cissay import reduzir_dual, energia_nome_web

LETRA = {c: (i % 9) + 1 for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ")}
ESP = {"\u00c6": "AE", "\u0152": "OE", "\u00d8": "O", "\u0110": "D",
       "\u0141": "L", "\u00de": "TH", "\u00d0": "D", "\u0126": "H",
       "\u0166": "T", "\u014a": "N"}


def normalizar(t):
    s = str(t or "").upper()
    for k, v in ESP.items():
        s = s.replace(k, v)
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return "".join(c for c in s if "A" <= c <= "Z")


def precisa_romanizar(t):
    """True quando o texto tem letras nao-latinas (energia seria 0)."""
    s = str(t or "")
    tem_letra = any(c.isalpha() for c in s)
    if not tem_letra:
        return False
    return len(normalizar(s)) == 0

def energia_nome(nome):
    """(energia vigente, soma bruta). Preserva 11/22/33 - e o par vem de energia_nome_dual."""
    r = energia_nome_dual(nome)
    return (r["energia"], r["soma"])


def energia_nome_dual(nome, web=False):
    """Energia vigente + base + mestre. Fonte unica: referencia.cissay.
    web=True soma digitos e @ (nickname e dominio)."""
    if web:
        soma = energia_nome_web(nome)
    else:
        limpo = normalizar(nome)
        soma = sum(LETRA.get(c, 0) for c in limpo) if limpo else 0
        soma += sum(int(c) for c in str(nome) if c.isdigit())
    if not soma:
        return {"energia": 0, "energia_base": 0, "mestre": False, "soma": 0}
    d = reduzir_dual(soma)
    return {"energia": d["numero"], "energia_base": d["base"],
            "mestre": d["mestre"], "soma": soma}

def _dig(n):
    n = abs(int(n))
    while n > 9:
        n = sum(int(d) for d in str(n))
    return n


def reduzir(n):
    while n > 9 and n not in (11, 22):
        n = sum(int(d) for d in str(n))
    return n


# Sementes reais, em escrita latina, por idioma e tipo.
SEEDS = {
 "pt": {"cao":["Thor","Luna","Bela","Rex","Kira","Nina","Max","Zoe","Alma","Duna"],
        "gato":["Mimi","Loki","Nala","Simba","Frida","Tom","Sombra","Jade","Nino"],
        "passaro":["Kiwi","Piu","Azul","Loro","Pingo","Zeca","Juju","Nico"],
        "reptil":["Draco","Naga","Kaa","Shen","Viper","Zara","Tuga","Onix"],
        "outro":["Aurora","Nova","Atlas","Lumi","Sage","Vega","Aria","Iris"]},
 "en": {"cao":["Thor","Luna","Bella","Rex","Kira","Nina","Max","Zoe","Amber","Dune"],
        "gato":["Mimi","Loki","Nala","Simba","Frida","Tom","Shadow","Jade","Nino"],
        "passaro":["Kiwi","Peep","Blue","Loro","Pingo","Zack","Juju","Nico"],
        "reptil":["Draco","Naga","Kaa","Shen","Viper","Zara","Tuga","Onyx"],
        "outro":["Aurora","Nova","Atlas","Lumi","Sage","Vega","Aria","Iris"]},
 "es": {"cao":["Thor","Luna","Bela","Rex","Kira","Nina","Max","Zoe","Alma","Duna"],
        "gato":["Mimi","Loki","Nala","Simba","Frida","Tom","Sombra","Jade","Nino"],
        "passaro":["Kiwi","Pio","Azul","Loro","Pingo","Zeca","Juju","Nico"],
        "reptil":["Draco","Naga","Kaa","Shen","Viper","Zara","Tuga","Onix"],
        "outro":["Aurora","Nova","Atlas","Lumi","Sage","Vega","Aria","Iris"]},
 "it": {"cao":["Thor","Luna","Bella","Rex","Kira","Nina","Max","Zoe","Alma","Duna"],
        "gato":["Mimi","Loki","Nala","Simba","Frida","Tom","Ombra","Jade","Nino"],
        "passaro":["Kiwi","Pio","Azzurro","Loro","Pingo","Zeca","Juju","Nico"],
        "reptil":["Draco","Naga","Kaa","Shen","Viper","Zara","Tuga","Onice"],
        "outro":["Aurora","Nova","Atlas","Lumi","Sage","Vega","Aria","Iris"]},
 "fr": {"cao":["Thor","Luna","Belle","Rex","Kira","Nina","Max","Zoe","Alma","Dune"],
        "gato":["Mimi","Loki","Nala","Simba","Frida","Tom","Ombre","Jade","Nino"],
        "passaro":["Kiwi","Piou","Bleu","Loro","Pingo","Zack","Juju","Nico"],
        "reptil":["Draco","Naga","Kaa","Shen","Vipre","Zara","Tuga","Onyx"],
        "outro":["Aurore","Nova","Atlas","Lumi","Sage","Vega","Aria","Iris"]},
 "de": {"cao":["Thor","Luna","Bella","Rex","Kira","Nina","Max","Zoe","Alma","Dune"],
        "gato":["Mimi","Loki","Nala","Simba","Frida","Tom","Schatten","Jade","Nino"],
        "passaro":["Kiwi","Piep","Blau","Loro","Pingo","Zack","Juju","Nico"],
        "reptil":["Draco","Naga","Kaa","Shen","Viper","Zara","Tuga","Onyx"],
        "outro":["Aurora","Nova","Atlas","Lumi","Sage","Vega","Aria","Iris"]},
 "ja": {"cao":["Hana","Yuki","Sora","Haru","Riku","Mei","Aoi","Kaito","Momo","Taro"],
        "gato":["Mio","Kuro","Shiro","Neko","Yuki","Haru","Rin","Sora","Tama"],
        "passaro":["Piyo","Sora","Tori","Hana","Kii","Rin","Momo","Kaze"],
        "reptil":["Ryu","Kage","Hebi","Tatsu","Zara","Kira","Oni","Sora"],
        "outro":["Hikari","Nozomi","Kaede","Rin","Akira","Yui","Sakura","Kaze"]},
 "zh": {"cao":["Mei","Lan","Xin","Yu","Hao","Lin","Wen","Jun","Bao","Dou"],
        "gato":["Mi","Mao","Hei","Bai","Xiao","Lin","Yu","Xin","Hua"],
        "passaro":["Niao","Fei","Yu","Lan","Xin","Mei","Yun","He"],
        "reptil":["Long","She","Hu","Bao","Lin","Xin","Yu","Shan"],
        "outro":["Ming","Hua","Yun","Lan","Xin","Tao","Mei","Jun"]},
 "ru": {"cao":["Ivan","Anna","Misha","Natasha","Sasha","Boris","Lena","Yuri","Dasha"],
        "gato":["Murka","Vasya","Barsik","Masha","Pushok","Timka","Sonya","Ryzhik"],
        "passaro":["Ptichka","Kesha","Gavryusha","Chizhik","Sinichka","Ptakha","Klyuv"],
        "reptil":["Zmey","Gorynych","Drako","Kaa","Vip","Zara","Tuga","Oniks"],
        "outro":["Sveta","Vera","Nadezhda","Lada","Mir","Zarya","Iskra","Volya"]},
 "id": {"cao":["Thor","Luna","Bela","Rex","Kira","Nina","Max","Zoe","Bulan","Bintang"],
        "gato":["Mimi","Loki","Nala","Simba","Frida","Tom","Bayang","Jade","Nino"],
        "passaro":["Kiwi","Cicit","Biru","Loro","Pingo","Zeca","Juju","Nico"],
        "reptil":["Draco","Naga","Kaa","Shen","Viper","Zara","Tuga","Oniks"],
        "outro":["Aurora","Nova","Atlas","Lumi","Sage","Vega","Aria","Iris"]},
 "tr": {"cao":["Thor","Luna","Bela","Rex","Kira","Nina","Max","Zoe","Can","Duman"],
        "gato":["Mimi","Loki","Nala","Simba","Frida","Tom","Golge","Jade","Nino"],
        "passaro":["Kiwi","Cik","Mavi","Loro","Pingo","Zeca","Juju","Nico"],
        "reptil":["Draco","Naga","Kaa","Shen","Viper","Zara","Tuga","Oniks"],
        "outro":["Aurora","Nova","Atlas","Lumi","Sage","Vega","Aria","Iris"]},
 "vi": {"cao":["Thor","Luna","Bela","Rex","Kira","Nina","Max","Zoe","Mai","Sao"],
        "gato":["Mimi","Loki","Nala","Simba","Frida","Tom","Bong","Jade","Nino"],
        "passaro":["Kiwi","Chim","Xanh","Loro","Pingo","Zeca","Juju","Nico"],
        "reptil":["Draco","Naga","Kaa","Shen","Viper","Zara","Tuga","Oniks"],
        "outro":["Aurora","Nova","Atlas","Lumi","Sage","Vega","Aria","Iris"]},
 "he": {"cao":["Noa","Ariel","Tamar","Yosef","David","Maya","Eitan","Shira","Lavi","Dov"],
        "gato":["Mika","Lulu","Nuni","Simba","Keti","Bougi","Zohar","Riki"],
        "passaro":["Tzipor","Ofi","Nuri","Tzippi","Peri","Kanarit","Dror"],
        "reptil":["Tanin","Nahash","Draco","Kaa","Viper","Zara","Tuga","Oniks"],
        "outro":["Or","Shai","Roni","Gal","Tal","Noam","Aviv","Maayan"]},
 "ar": {"cao":["Layla","Omar","Amir","Nour","Yasmin","Karim","Salma","Zayn","Fares"],
        "gato":["Mimi","Loki","Nala","Simba","Frida","Tom","Qamar","Jade","Nino"],
        "passaro":["Asfur","Nour","Sama","Loro","Pingo","Zeca","Juju","Nico"],
        "reptil":["Tinnin","Afaa","Draco","Kaa","Viper","Zara","Tuga","Oniks"],
        "outro":["Nur","Sama","Amal","Huda","Rami","Lina","Dina","Farah"]},
}

# Nomes reais que completam as energias ausentes nas sementes.
# Aplicados sobre os SEEDS antes de gerar variantes.
EXTRA = {
 "pt": {
   "cao":     {5:"Duque", 6:"Pandora", 8:"Estrela"},
   "gato":    {4:"Amora", 6:"Pipoca", 9:"Zara"},
   "passaro": {2:"Tico", 3:"Mel", 4:"Lira", 5:"Kiara"},
   "reptil":  {3:"Naga", 6:"Tanin", 8:"Zeca", 9:"Draco"},
   "outro":   {3:"Amora", 4:"Lira", 6:"Pandora", 9:"Zara"},
 },
 "en": {
   "cao":     {5:"Duke", 6:"Pandora", 8:"Toby"},
   "gato":    {4:"Amber", 6:"Pippa", 9:"Zara"},
   "passaro": {2:"Tico", 3:"Sunny", 4:"Lira", 5:"Kiara"},
   "reptil":  {3:"Naga", 6:"Tanin", 8:"Zack", 9:"Draco"},
   "outro":   {3:"Amber", 4:"Lira", 6:"Pippa", 9:"Zara"},
 },
 "es": {
   "cao":     {5:"Duque", 6:"Pandora", 8:"Estrella"},
   "gato":    {4:"Amora", 6:"Pipoca", 9:"Zara"},
   "passaro": {2:"Tico", 3:"Mel", 4:"Lira", 5:"Kiara"},
   "reptil":  {3:"Naga", 6:"Tanin", 8:"Zeca", 9:"Draco"},
   "outro":   {3:"Amora", 4:"Lira", 6:"Pandora", 9:"Zara"},
 },
}

# Sufixos naturais usados SO para preencher energia faltante.
SUFIXOS = ["", "a", "o", "i", "e", "ia", "io", "el", "ar", "in", "on", "is", "us"]


# ===== v4: SEXO DO ANIMAL / DO NOME =====
# Banco curado com os 9 numeros para cada sexo. Nomes reais, verificados.
BANCO_SEXO = {
 "pt": {
  "cao": {
   "f": {1:'Zoe', 2:'Nina', 3:'Luna', 4:'Duna', 5:'Sombra', 6:'Lili', 7:'Meg', 8:'Estrela', 9:'Alma', 11:'Bela', 22:'Kiara', 33:'Pandora'},
   "m": {1:"Kiko",2:"Rex",3:"Tom",4:"Bolt",5:"Duque",6:"Kid",7:"Thor",8:"Simba",9:"Ciro",
         11:"Max",22:"Vento",33:"Pandora"}},
  "gato": {
   "f": {1:'Nala', 2:'Nina', 3:'Luna', 4:'Lia', 5:'Sombra', 6:'Lili', 7:'Meg', 8:'Mimi', 9:'Alma', 11:'Frida', 22:'Kiara', 33:'Pandora'},
   "m": {1:"Kiko",2:"Loki",3:"Tom",4:"Xerife",5:"Tigre",6:"Kid",7:"Nino",8:"Simba",9:"Guto",
         11:"Max",22:"Vento",33:"Pandora"}},
  "passaro": {
   "f": {1:'Piu', 2:'Nina', 3:'Mel', 4:'Lola', 5:'Kika', 6:'Lili', 7:'Kiwi', 8:'Estrela', 9:'Alma', 11:'Bela', 22:'Lira', 33:'Pipoca'},
   "m": {1:"Kiko",2:"Tico",3:"Kai",4:"Robin",5:"Nico",6:"Loro",7:"Pingo",8:"Zeca",9:"Liro",
         11:"Taz",22:"Vento",33:"Pandora"}},
  "reptil": {
   "f": {1:'Shen', 2:'Nina', 3:'Cobra', 4:'Kaa', 5:'Naga', 6:'Lili', 7:'Viper', 8:'Onix', 9:'Nagini', 11:'Bela', 22:'Kiara', 33:'Pandora'},
   "m": {1:"Kiko",2:"Rex",3:"Kai",4:"Tuga",5:"Draco",6:"Kid",7:"Pingo",8:"Zeca",9:"Liro",
         11:"Taz",22:"Vento",33:"Pandora"}},
  "outro": {
   "f": {1:"Lumi",2:"Iara",3:"Amora",4:"Maya",5:"Aura",6:"Lume",7:"Nova",8:"Estela",9:"Gaia",
         11:"Aurora",22:"Lira",33:"Pandora"},
   "m": {1:"Ivo",2:"Bento",3:"Kai",4:"Vertex",5:"Nilo",6:"Dino",7:"Nino",8:"Atlas",9:"Raiz",
         11:"Alfa",22:"Nexo",33:"Regnum"}},
 },
 "en": {
  "cao": {
   "f": {1:"Zoe",2:"Nina",3:"Luna",4:"Daisy",5:"Bella",6:"Pandora",7:"Meg",8:"Mimi",9:"Alma"},
   "m": {1:"Arlo",2:"Rex",3:"Tom",4:"Bolt",5:"Duke",6:"Kid",7:"Thor",8:"Simba",9:"Ciro"}},
  "gato": {
   "f": {1:"Nala",2:"Nina",3:"Luna",4:"Daisy",5:"Bella",6:"Pandora",7:"Meg",8:"Mimi",9:"Alma"},
   "m": {1:"Arlo",2:"Loki",3:"Tom",4:"Bolt",5:"Tiger",6:"Kid",7:"Nino",8:"Simba",9:"Guto"}},
  "passaro": {
   "f": {1:"Piu",2:"Nina",3:"Mel",4:"Lira",5:"Kika",6:"Pipoca",7:"Kiwi",8:"Stella",9:"Alma"},
   "m": {1:"Kiko",2:"Tico",3:"Kai",4:"Robin",5:"Nico",6:"Loro",7:"Pingo",8:"Zack",9:"Liro"}},
  "reptil": {
   "f": {1:"Shen",2:"Bella",3:"Cobra",4:"Kaa",5:"Naga",6:"Pandora",7:"Viper",8:"Onyx",9:"Nagini"},
   "m": {1:"Kiko",2:"Rex",3:"Kai",4:"Tuga",5:"Draco",6:"Kid",7:"Pingo",8:"Zack",9:"Liro"}},
  "outro": {
   "f": {1:"Lumi",2:"Aurora",3:"Kira",4:"Daisy",5:"Bella",6:"Pandora",7:"Meg",8:"Stella",9:"Alma"},
   "m": {1:"Kiko",2:"Rex",3:"Tom",4:"Bolt",5:"Duke",6:"Kid",7:"Thor",8:"Simba",9:"Ciro"}},
 },
}

FEMININOS = set("""ZOE LUNA BELA BELLA KIRA NINA ALMA DUNA PANDORA ESTRELA STELLA AMORA IRIS MIMI NALA
FRIDA SOMBRA JADE ZARA MEL HANA YUKI MIO KURO SHIRO NEKO RIN TAMA MEI LAN XIN YU LIN WEN HUA MI
MAO HEI BAI XIAO ANNA NATASHA LENA DASHA MURKA MASHA SONYA BOUGI RIKI NOA TAMAR MAYA SHIRA LAYLA
YASMIN SALMA BELLE OMRA BAYANG BULAN BINTANG SAKURA MOMO PIPOCA GINGER MISTY POPPY AMBER DAISY
LIA MEG KIKA LIRA PIU COCO NECA TITA BINA DORA PEROLA CACAU LILI TZIPOR OFI NURI TZIPPI PERI
KANARIT DROR HIKARI NOZOMI KAEDE AKIRA YUI SVETA VERA NADEZHDA LADA ZARYA ISKRA VOLYA AMAL HUDA
LINA DINA FARAH NUR SAMA AVIV MAYAAN SHIRA""".split())

MASCULINOS = set("""THOR REX MAX DUQUE DUKE ARLO BOLT SIMBA ZEUS TITA PINGO LOKI TOM NINO KIKO DRACO NAGA
KAA SHEN VIPER TUGA ONIX ONYX IVAN MISHA SASHA BORIS YURI VASYA BARSIK PUSHOK TIMKA RYZHIK KESHA
ZACK ZECA LIRO TICO KAITO HARU RIKU SORA AOI TARO AKIRA HAO JUN BAO TORI TATSU ONI LONG SHE
ARIEL YOSEF DAVID EITAN LAVI DOV OMAR AMIR NOUR KARIM ZAYN FARES RAMI ASLAN TIGRE TIGER KID
XERIFE GUTO ROBIN KAI NICO LORO CIRO CAIRO JACK FINN CODY TOBY BUSTER""".split())


def sexo_de(nome):
    """'f', 'm' ou '' (indefinido). Heuristica final: -a feminino, -o masculino."""
    n = normalizar(nome)
    if not n:
        return ""
    if n in FEMININOS:
        return "f"
    if n in MASCULINOS:
        return "m"
    if n.endswith("A"):
        return "f"
    if n.endswith("O"):
        return "m"
    return ""

# ===== NORMALIZACAO DE SEXO =====
# A JS envia a palavra completa (macho/femea); o nucleo compara com a letra ("m"/"f").
# Sem esta ponte, a comparacao falha em silencio e a inferencia assume o sexo.
_MACHO = {"m", "macho", "male", "masculino", "maschio", "mannlich",
          "男性", "男", "זכר", "ذكر", "erkek", "nam", "pria"}
_FEMEA = {"f", "femea", "fêmea", "female", "feminino", "femmina", "weiblich",
          "女性", "女", "נקבה", "أنثى", "kadin", "nu", "wanita"}

def normalizar_sexo(v):
    """Converte qualquer grafia de sexo para 'm', 'f' ou '' (desconhecido)."""
    s = str(v or "").strip().lower()
    s = s.replace("ê", "e").replace("á", "a").replace("í", "i")
    if s in _MACHO:
        return "m"
    if s in _FEMEA:
        return "f"
    return ""

def _inferir_sexo(nomes):
    """Deduz o sexo a partir dos nomes digitados (maioria)."""
    f = m = 0
    for n in (nomes or []):
        s = sexo_de(n)
        if s == "f":
            f += 1
        elif s == "m":
            m += 1
    if f > m:
        return "f"
    if m > f:
        return "m"
    return ""

def sugerir_nome(tipo, energia, lang="pt", usados=None, sexo=""):
    """Sugere 1 nome do MESMO tipo, com a energia exata e o MESMO sexo."""
    tipo = _normalizar_tipo(tipo)
    alvo = int(energia) if str(energia).isdigit() else 0
    if not alvo:
        return None
    # NAO reduzir mestre (09/12). `_dig(11)` dava 2, `_dig(22)` dava 4 e
    # `_dig(33)` dava 9: quem pedia 11 recebia o nome da energia 2, e as
    # chaves 11/22/33 do banco ficavam INALCANCAVEIS. O produto oferece
    # 1 a 9, 11, 22 e 33 — o mestre tem de voltar como mestre.
    if alvo not in (11, 22, 33):
        alvo = _dig(alvo)
    # 1) tipo fora do banco (youtube, gamer, loja...) cai em "outro"
    if tipo not in TIPOS_BANCO:
        tipo = "outro"
    originais = [str(u).strip() for u in (usados or []) if str(u).strip()]
    usados = set(normalizar(u) for u in (usados or []))
    ordens_lang = [lang] + [x for x in ("en", "pt") if x != lang]
    ordens_sexo = [sexo] if sexo in ("f", "m") else ["f", "m", ""]
    SUF_F = ["a", "ia", "ina", "ela", "ana", "ora", "ita"]
    SUF_M = ["o", "el", "on", "us", "io", "ino", "aro"]
    SUF_U = ["a", "o", "el", "in", "is"]

    # 0) variacao do PROPRIO nome pesquisado (regra do produto)
    # PULA NO PET (09/12): variar o nome que o dono digitou produzia aberracao
    # — "Thor" + sufixo de femea saia "Thorora". Para pet, o banco curado de
    # cao/gato/passaro e melhor que qualquer sufixo. Vai direto ao passo 1.
    _especies = ("cao", "gato", "passaro", "reptil")
    for base_nome in ([] if tipo in _especies else originais):
        raiz = base_nome.split()[0] if " " in base_nome else base_nome
        raiz = raiz.lstrip("@#")
        partes = [p for p in str(base_nome).replace("-", " ").split() if p.strip("@#")]
        if not partes:
            continue
        letras_do_texto = set(normalizar(" ".join(partes)))

        # A) texto com mais de uma palavra: junta as iniciais.
        # SO PARA TIPO DE MARCA (09/12). Nome de PESSOA nao se abrevia por
        # sufixo: "Maria Silva Souza" virava "MariaSS" e era entregue ao
        # cliente como sugestao de nome de bebe. Para pessoa, usa o banco
        # curado (valentina, helena...), que e nome de verdade.
        _eh_pessoa = tipo in ("bebe", "ia", "artistico", "assinatura")
        if len(partes) >= 2 and not _eh_pessoa:
            primeiro = partes[0]
            iniciais = "".join(p[0] for p in partes[1:] if p)
            for cand in (primeiro + iniciais, primeiro + "-" + iniciais):
                if normalizar(cand) in usados:
                    continue
                if energia_nome(cand)[0] == alvo:
                    return {"nome": cand, "idioma": lang, "sexo": sexo, "real": False}
            continue

        # B) palavra unica e curta: sufixo — tambem so para marca.
        if _eh_pessoa:
            continue
        nucleo = partes[0]
        if not nucleo.isalpha() or len(nucleo) < 3 or len(nucleo) > 6:
            continue
        ultima = normalizar(nucleo)[-1:]
        for s in (SUF_F if sexo == "f" else (SUF_M if sexo == "m" else SUF_U)):
            L = normalizar(s)[0] if s else ""
            if not L or L == ultima or L not in letras_do_texto:
                continue
            cand = nucleo + s
            if normalizar(cand) in usados:
                continue
            if energia_nome(cand)[0] == alvo:
                return {"nome": cand, "idioma": lang, "sexo": sexo, "real": False}

    # 1) banco curado por sexo    
    for sx in ordens_sexo:
        for l in ordens_lang:
            g = ((BANCO_SEXO.get(l) or {}).get(tipo) or {}).get(sx or "")
            nome = (g or {}).get(alvo)
            if nome and normalizar(nome) not in usados:
                return {"nome": nome, "idioma": l, "sexo": sx, "real": True}

    # 3) banco CURADO
    for l in ordens_lang:
        item = ((CURADO.get(l) or {}).get(tipo) or {}).get(alvo)
        if not item:
            continue
        sx_item = sexo_de(item["nome"])
        if sexo in ("f", "m") and sx_item and sx_item != sexo:
            continue
        if normalizar(item["nome"]) not in usados:
            return {"nome": item["nome"], "idioma": l, "sexo": sx_item, "real": item["real"]}

    # 4) variantes — só a partir de um nome REAL, nunca de um valor de reserva
    base_item = ((CURADO.get(lang) or {}).get(tipo) or {}).get(alvo)
    if not base_item:
        g = (BANCO_SEXO.get(lang) or BANCO_SEXO.get("pt") or {}).get(tipo) or {}
        for k in ("f", "m", ""):
            if (g.get(k) or {}).get(alvo):
                base_item = {"nome": g[k][alvo], "real": True}
                break
    if not base_item:
        return None          # <-- sem fonte real, não inventa nome

    fonte = base_item["nome"]
    suf = SUF_F if sexo == "f" else (SUF_M if sexo == "m" else SUF_U)
    for s in suf:
        cand = fonte + s
        if normalizar(cand) in usados:
            continue
        if energia_nome(cand)[0] == alvo:
            return {"nome": cand, "idioma": lang, "sexo": sexo, "real": False}
    return None

def avaliar_nomes(nomes, tipo, energia_alvo, lang="pt", sexo="", web=False):
    """3 nomes -> 3 avaliacoes; se nenhum bater, 1 sugestao = 4a opcao.
    O sexo e respeitado; se nao vier, e deduzido dos nomes digitados."""
    alvo = int(energia_alvo) if str(energia_alvo).isdigit() else 0
    if alvo > 9 and alvo not in (11, 22, 33):
        alvo = _dig(alvo)

    entradas = []
    for n in (nomes or []):
        n = (n or "").strip()
        if not n:
            continue
        d = energia_nome_dual(n, web=web)
        entradas.append({"nome": n, "energia": d["energia"],
                         "energia_base": d["energia_base"], "mestre": d["mestre"],
                         "soma": d["soma"],
                         "bate": (alvo > 0 and alvo in (d["energia"], d["energia_base"])),
                         "sexo": sexo_de(n),
                         "romanizar": precisa_romanizar(n)})
    sx = normalizar_sexo(sexo) or _inferir_sexo([x["nome"] for x in entradas])
    escolhido = None
    for x in entradas:
        if x["bate"]:
            escolhido = x["nome"]
            break

    # PET TAMBEM SUGERE (Antonio, 09/12, revendo a decisao de 08/12): o Pet
    # era o UNICO dos 12 produtos de nome sem sugestao, e o cliente ficava com
    # a medicao e nenhuma opcao. A sugestao do pet sai do banco de pet
    # (cao/gato/passaro/reptil), que ja existe em BANCOS_PROPRIOS — nome de
    # gente nunca aparece aqui.
    # O card promete "Sugestoes" e o PDF tem de entregar SEMPRE (09/12).
    # Antes a sugestao so aparecia quando nenhum nome digitado batia: quem
    # acertava a energia de primeira nao recebia sugestao nenhuma e o card
    # ficava devendo o item que vendeu.
    sug = None
    if alvo:
        sug = sugerir_nome(tipo, alvo, lang, [x["nome"] for x in entradas], sx)
        # Se a unica opcao for um nome que o cliente ja digitou, nao repete:
        # o PDF ja mostra esse nome na tabela.
        if sug and any(normalizar(sug["nome"]) == normalizar(x["nome"])
                       for x in entradas):
            sug = None

    return {
        "energia_alvo": alvo,
        "tipo": tipo,
        "idioma": lang,
        "sexo": sx,
        "sexo_inferido": (sexo not in ("f", "m")),
        "entradas": entradas,
        "escolhido": (escolhido or (sug["nome"] if sug else (entradas[0]["nome"] if entradas else None))),
        "dica": (not sug and not escolhido),
        "sugestao": sug["nome"] if sug else None,
        "sugestao_idioma": sug["idioma"] if sug else None,
        "sugestao_real": sug["real"] if sug else None,
        "sugestao_sexo": sug["sexo"] if sug else None,
        "total_opcoes": len(entradas) + (1 if sug else 0),
    }

def _construir():
    tab = {}
    for lang, tipos in SEEDS.items():
        tab[lang] = {}
        ex_lang = EXTRA.get(lang, {})
        for tipo, nomes in tipos.items():
            mapa = {}
            for n in nomes:                              # 1) nomes reais
                e = energia_nome(n)[0]
                if e and e not in mapa:
                    mapa[e] = {"nome": n, "real": True}
            for e, n in (ex_lang.get(tipo) or {}).items():   # 2) EXTRA reais
                if e not in mapa and energia_nome(n)[0] == e:
                    mapa[e] = {"nome": n, "real": True}
            for n in nomes:                              # 3) variantes
                for s in SUFIXOS[1:]:
                    c = n + s
                    e = energia_nome(c)[0]
                    if e and e not in mapa:
                        mapa[e] = {"nome": c, "real": False}
            tab[lang][tipo] = mapa
    return tab

RESERVA = ["en", "es", "pt"]

# ===== CONSTRUCAO DO BANCO (precisa vir depois de SEEDS, EXTRA e _construir) =====
CURADO = _construir()
_faltando = [(l, t, e) for l in SEEDS for t in SEEDS[l]
             for e in range(1, 10)
             if e not in ((CURADO.get(l) or {}).get(t) or {})]
if _faltando:
    import logging
    logging.getLogger(__name__).warning(
        "nome_energia: %d combinacoes idioma/tipo/energia sem nome curado", len(_faltando))

def _sugerir_nome_antigo(tipo, energia, lang="pt", usados=None):
    alvo = int(energia) if str(energia).isdigit() else 0
    if not alvo:
        return None
    alvo = _dig(alvo)
    usados = set(normalizar(u) for u in (usados or []))

    for l in [lang] + [x for x in RESERVA if x != lang]:
        grupo = (CURADO.get(l) or {}).get(tipo) or {}
        item = grupo.get(alvo)
        if item and normalizar(item["nome"]) not in usados:
            return {"nome": item["nome"], "idioma": l, "real": item["real"]}
    for l in [lang] + [x for x in RESERVA if x != lang]:
        grupo = (CURADO.get(l) or {}).get("outro") or {}
        item = grupo.get(alvo)
        if item and normalizar(item["nome"]) not in usados:
            return {"nome": item["nome"], "idioma": l, "real": item["real"]}
    return None


def _avaliar_nomes_antigo(nomes, tipo, energia_alvo, lang="pt"):
    alvo = int(energia_alvo) if str(energia_alvo).isdigit() else 0
    alvo = _dig(alvo) if alvo else 0

    entradas = []
    for n in (nomes or []):
        n = (n or "").strip()
        if not n:
            continue
        e, soma = energia_nome(n)
        entradas.append({"nome": n, "energia": e, "soma": soma,
                         "bate": (alvo > 0 and e == alvo),
                         "romanizar": precisa_romanizar(n)})

    escolhido = None
    for x in entradas:
        if x["bate"]:
            escolhido = x["nome"]
            break

    sug = None
    if not escolhido and alvo:
        sug = sugerir_nome(tipo, alvo, lang, [x["nome"] for x in entradas])

    return {
        "energia_alvo": alvo,
        "tipo": tipo,
        "idioma": lang,
        "entradas": entradas,
        "escolhido": escolhido or (sug["nome"] if sug else None) or (entradas[0]["nome"] if entradas else None),
        "sugestao": sug["nome"] if sug else None,
        "sugestao_idioma": sug["idioma"] if sug else None,
        "sugestao_real": sug["real"] if sug else None,
        "total_opcoes": len(entradas) + (1 if sug else 0),
    }

# ===== BANCO_SEXO AUTOMATICO =====
# 14 idiomas x (5 tipos de semente + 7 tipos reais) x 2 sexos x 9 energias.
# Nomes vem de SEEDS; lacunas de energia sao completadas com variantes de sufixo.

TIPOS_SEMENTE = ("cao", "gato", "passaro", "reptil", "outro")
# "nome_pet" SAIU daqui (09/12): a chave "nome_pet" do BANCO_SEXO tinha nomes
# inventados por sufixo ("Thorela", "Thorana", "Belao") e buracos nas energias
# 6/22/33. O pet e identificado pela ESPECIE (cao/gato/passaro/reptil) — o
# alias "nome_pet" -> "cao" ja existe em _ALIAS_TIPO e leva ao banco curado.
TIPOS_REAIS = ("bebe", "artistico", "assinatura", "negocio")
# Os 6 produtos de nome de MARCA usavam banco proprio cheio de nome inventado
# por sufixo ("Auroraa", "Novaina", "Auroraon") e com buracos nas energias
# 11/22/33. Desde 09/12 eles usam o banco "outro", curado e completo.
TIPOS_MARCA = ("nickname", "nome_dominio", "nome_canal",
               "nome_equipe", "nome_projeto", "nome_evento")
TIPOS_BANCO = tuple(TIPOS_SEMENTE) + tuple(TIPOS_REAIS)

_ORIGEM_TIPO = {
    "nome_pet": "cao", "nickname": "outro", "nome_dominio": "outro",
    "nome_canal": "outro", "nome_equipe": "outro",
    "nome_projeto": "outro", "nome_evento": "outro",
    "bebe": "outro", "artistico": "outro",
    "assinatura": "outro", "negocio": "outro",
}

# ===== BANCOS PROPRIOS (08/12) =====
# Nomes curados por PRODUTO, 1 por energia (1-9, 11, 22, 33) e por sexo.
# Antes, bebe/artistico/assinatura/negocio herdavam o banco "outro", que e
# feito de nomes de pet: o cliente do Bebe recebia "Meg"/"Thor" como sugestao.
BANCOS_PROPRIOS = {
 'pt': {
  'bebe': {
   'f': {1:'Gabriela', 2:'Liz', 3:'Alice', 4:'Vitória', 5:'Sofia', 6:'Maria', 7:'Ana', 8:'Valentina', 9:'Helena', 11:'Lorena', 22:'Isabela', 33:'Cecília'},
   'm': {1:'Otávio', 2:'Bento', 3:'Heitor', 4:'Miguel', 5:'Arthur', 6:'Lorenzo', 7:'Rafael', 8:'Samuel', 9:'Davi', 11:'Lucas', 22:'Bastião', 33:'Vicente'},
  },
  'artistico': {
   'f': {1:'Íris', 2:'Nina', 3:'Luna', 4:'Maya', 5:'Aura', 6:'Mara', 7:'Lua', 8:'Estela', 9:'Vênus', 11:'Aurora', 22:'Lira', 33:'Cecília'},
   'm': {1:'Ícaro', 2:'Áris', 3:'Kai', 4:'Pan', 5:'Nilo', 6:'Hugo', 7:'Ares', 8:'Atlas', 9:'Ariel', 11:'Orfeu', 22:'Vento', 33:'Vicente'},
  },
  'assinatura': {
   'f': {1:'Vera', 2:'Dora', 3:'Rita', 4:'Lia', 5:'Aura', 6:'Celeste', 7:'Nara', 8:'Clara', 9:'Alma', 11:'Bela', 22:'Nilda', 33:'Heloísa'},
   'm': {1:'Caio', 2:'Áris', 3:'Rui', 4:'Igor', 5:'Léo', 6:'Artur', 7:'Eno', 8:'Atlas', 9:'Davi', 11:'Mário', 22:'Bastião', 33:'Vicente'},
  },
  'negocio': {
   'f': {1:'Vera', 2:'Ética', 3:'Ilha', 4:'Prisma', 5:'Aura', 6:'Lume', 7:'Nova', 8:'Ferro', 9:'Viva', 11:'Aurora', 22:'Nexo', 33:'Regnum'},
   'm': {1:'Vértice', 2:'Flow', 3:'Porto', 4:'Vertex', 5:'Core', 6:'Cume', 7:'Prime', 8:'Atlas', 9:'Zen', 11:'Zenit', 22:'Nexo', 33:'Regnum'},
  },
 },
 'en': {
  'bebe': {
   'f': {1:'Gabriela', 2:'Liz', 3:'Alice', 4:'Vitória', 5:'Emma', 6:'Maria', 7:'Isabella', 8:'Valentina', 9:'Helena', 11:'Eloise', 22:'Isabela', 33:'Cecilia'},
   'm': {1:'Otávio', 2:'Bento', 3:'Theo', 4:'Miguel', 5:'Arthur', 6:'Lorenzo', 7:'Rafael', 8:'Bernard', 9:'Gabriel', 11:'Lucas', 22:'David', 33:'Michael'},
  },
  'artistico': {
   'f': {1:'Iris', 2:'Nina', 3:'Luna', 4:'Maya', 5:'Aura', 6:'Stella', 7:'Lua', 8:'Ariana', 9:'Venus', 11:'Aurora', 22:'Lira', 33:'Cecília'},
   'm': {1:'Ícaro', 2:'Aris', 3:'Orpheus', 4:'Pan', 5:'Nilo', 6:'Hugo', 7:'Ares', 8:'Apollo', 9:'Ariel', 11:'Orfeu', 22:'Vento', 33:'Vicente'},
  },
  'assinatura': {
   'f': {1:'Vera', 2:'Dora', 3:'Rita', 4:'Lia', 5:'Bella', 6:'Celeste', 7:'Nara', 8:'Clara', 9:'Alma', 11:'Bela', 22:'Nilda', 33:'Heloísa'},
   'm': {1:'Gil', 2:'Aris', 3:'Kai', 4:'Igor', 5:'Leo', 6:'Quim', 7:'Eno', 8:'Ray', 9:'Davi', 11:'Mário', 22:'David', 33:'Vicente'},
  },
  'negocio': {
   'f': {1:'Vera', 2:'Alpha', 3:'Prism', 4:'Vertex', 5:'Bella', 6:'Lume', 7:'Nova', 8:'Ferro', 9:'Viva', 11:'Aurora', 22:'Nexo', 33:'Regnum'},
   'm': {1:'Zenith', 2:'Flow', 3:'Magnus', 4:'Vertex', 5:'Core', 6:'Cume', 7:'Prime', 8:'Orb', 9:'Path', 11:'Alfa', 22:'Nexo', 33:'Regnum'},
  },
 },
}


_ALIAS_TIPO = {
    "cachorro": "cao", "cao": "cao", "gato": "gato",
    # o produto se chama "nome_pet"; a especie vem no campo tipo_pet. Sem este
    # alias o pet caia em "outro" (banco de marca) e recebia "Lume"/"Regnum".
    "nome_pet": "cao", "pet": "cao",
    "passaro": "passaro", "reptil": "reptil",
    "youtube": "nome_canal", "podcast": "nome_canal",
    "tiktok": "nome_canal", "twitch": "nome_canal",
    "show": "nome_evento", "congresso": "nome_evento",
    "festa": "nome_evento", "curso": "nome_evento", "palestra": "nome_evento",
    "pessoal": "nome_projeto", "social": "nome_projeto",
    "cultural": "nome_projeto", "empresarial": "nome_projeto",
    "banda": "nome_equipe", "esportiva": "nome_equipe",
    "loja": "nome_dominio", "empresa": "nome_dominio",
    "blog": "nome_dominio", "portfolio": "nome_dominio",
    "gamer": "nickname", "profissional": "nickname",
    "criador": "nickname", "artista": "nickname",
    # DEFEITO (08/12): bebe, artistico, assinatura e negocio NAO tinham alias e
    # caíam em "outro" — o banco do "outro" é feito de nomes de pet (Meg, Thor,
    # Simba, Rex). O cliente do Bebê recebia "Meg" como sugestão de nome de
    # criança. Agora cada um aponta para o seu próprio banco.
    "bebe": "bebe", "baby": "bebe", "crianca": "bebe",
    "artistico": "artistico", "artistic": "artistico", "palco": "artistico",
    "assinatura": "assinatura", "signature": "assinatura",
    "negocio": "negocio", "business": "negocio",
}

_SUF_F = ("a", "ia", "ina", "ela", "ana", "ora", "ita")
_SUF_M = ("o", "el", "on", "us", "io", "ino", "aro")


def _normalizar_tipo(tipo):
    t = (tipo or "").strip().lower()
    if not t:
        return "outro"
    # "ia" e a pesquisa de NOME DE PESSOA: usa o banco de bebe/gente, que e
    # curado. Caindo em "outro" (banco de marca), a sugestao para
    # "Maria Silva Souza" saia "MariaSS" — abreviacao inventada por sufixo.
    if t == "ia":
        return "bebe"
    if t in TIPOS_MARCA:
        return "outro"
    if t in TIPOS_SEMENTE or t in TIPOS_REAIS:
        return t
    return _ALIAS_TIPO.get(t, "outro")


def _mapa_do_sexo(sementes, sexo_alvo):
    mapa = {}
    for n in sementes:
        e = energia_nome(n)[0]
        if not e or e in mapa:
            continue
        sx = sexo_de(n)
        if sx and sx != sexo_alvo:
            continue
        mapa[e] = n
    if len(mapa) < 9:
        suf = _SUF_F if sexo_alvo == "f" else _SUF_M
        for base in sementes:
            for s in suf:
                if len(mapa) >= 9:
                    break
                cand = base + s
                e = energia_nome(cand)[0]
                if e and e not in mapa:
                    mapa[e] = cand
    return mapa


def _construir_banco_sexo():
    banco = {}
    for lang, tipos in SEEDS.items():
        banco[lang] = {}
        for tipo in TIPOS_SEMENTE:
            sementes = tipos.get(tipo) or []
            banco[lang][tipo] = {sx: _mapa_do_sexo(sementes, sx) for sx in ("f", "m")}
        for prod in TIPOS_REAIS:
            origem = _ORIGEM_TIPO[prod]
            banco[lang][prod] = {
                sx: dict(banco[lang][origem][sx]) for sx in ("f", "m")
            }
    return banco


def _mesclar_banco(gerado, manual):
    for lang, tipos in (manual or {}).items():
        alvo_lang = gerado.setdefault(lang, {})
        for tipo, sexos in tipos.items():
            alvo_tipo = alvo_lang.setdefault(tipo, {})
            for sx, mapa in (sexos or {}).items():
                alvo_tipo.setdefault(sx, {}).update(mapa)
    return gerado


_BANCO_SEXO_MANUAL = BANCO_SEXO
BANCO_SEXO = _mesclar_banco(_construir_banco_sexo(), _BANCO_SEXO_MANUAL)

# sobrepoe os bancos proprios de bebe/artistico/assinatura/negocio
for _l, _tipos in BANCOS_PROPRIOS.items():
    _alvo = BANCO_SEXO.setdefault(_l, {})
    for _t, _sx in _tipos.items():
        _alvo.setdefault(_t, {})
        for _s, _mapa in _sx.items():
            _alvo[_t].setdefault(_s, {}).update(_mapa)
