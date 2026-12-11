# -*- coding: utf-8 -*-
"""catalogo_stripe.py — monta o catalogo dos 336 produtos (24 x 14) no Stripe.

LÊ AS CAPAS DO REPOSITORIO PUBLICO capas-a1elos: o nome de cada arquivo ja diz
idioma, faixa, moeda e produto. Nao ha nada digitado a mao aqui.

    portugues_-_01-brl_-_mapa_completo.png
    idioma      faixa moeda   produto

USO
  python scripts/catalogo_stripe.py --teste                 simulacao no modo teste
  python scripts/catalogo_stripe.py --teste --executar      cria no modo TESTE
  python scripts/catalogo_stripe.py --live                  simulacao em PRODUCAO
  python scripts/catalogo_stripe.py --live --executar       CRIA em PRODUCAO
  python scripts/catalogo_stripe.py --live --limpar         DESATIVA o que nao for
                                                           do catalogo novo (nao apaga)

SAIDA
  price_ids_live.json / price_ids_teste.json  (backup)
  bloco PRICE_IDS pronto para colar no main.py (impresso na tela e gravado)
"""
import argparse, json, os, re, sys, unicodedata, urllib.parse
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import stripe
except ImportError:
    sys.exit("Falta a biblioteca stripe. Rode: pip install stripe")

try:
    from referencia import precos as P
except ImportError:
    sys.exit("Rode da raiz do repositorio: python scripts/catalogo_stripe.py")

REPO_CAPAS = "https://raw.githubusercontent.com/arvigne-a1elos/capas-a1elos/main"
ARQ_CAPAS = "_capas_index.txt"          # cache da listagem (opcional)
MULT = 100                              # unidades menores por unidade

# ----- nome do arquivo da capa -> chave do produto no main.py -----
SLUG = {
    "mapa_express": "express",
    "qual_vida-ano": "vida",
    "qual_vidaano": "vida",
    "pesquisa_ia_de_nomes": "ia",
    "nome_do_pet": "nome_pet",
    "nickname_digital": "nickname",
    "nome_do_dominio": "nome_dominio",
    "nome_do_canal": "nome_canal",
    "nome_da_equipe": "nome_equipe",
    "nome_do_projeto": "nome_projeto",
    "nome_do_evento": "nome_evento",
    "mapa_completo": "completo",
    "calendario_mensal_energetico": "calendario",
    "validacao_nome_de_urna": "urna",
    "numero_eleitoral": "eleitoral",
    "numero_do_imovel": "imovel",
    "nome_de_ong": "nome_ong",
    "validacao_nome_artistico": "artistico",
    "planejamento_nome_de_bebe": "bebe",
    "validacao_de_assinaturas": "assinatura",
    "nome_para_negocio-produto": "negocio",
    "nome_para_negocioproduto": "negocio",
    "mapa_do_casal": "casal",
    "mapa_familia_premium": "familia",
    "compatibilidade_de_equipes": "compatibilidade_equipes",
    "diagnostico_coletivo": "diagnostico",
}

# ----- nome do idioma no arquivo da capa -> codigo -----
IDIOMA = {
    "portugues": "pt", "ingles": "en", "espanhol": "es", "italiano": "it",
    "frances": "fr", "alemao": "de", "japones": "ja", "chines": "zh",
    "russo": "ru", "hebraico": "he", "arabe": "ar", "indonesio": "id",
    "turco": "tr", "vietnamita": "vi",
}

# moeda da capa -> codigo Stripe. As capas nem sempre usam o ISO: o japones
# escreve "jp¥" e o real pode vir "r$". Normalizamos tirando o simbolo.
MOEDA = {"brl": "brl", "usd": "usd", "eur": "eur", "jpy": "jpy", "cny": "cny",
         "rub": "rub", "nis": "ils", "ils": "ils", "aed": "aed", "idr": "idr",
         "try": "try", "vnd": "vnd", "jp": "jpy", "br": "brl", "us": "usd",
         "rmb": "cny", "shekel": "ils"}


def norm_moeda(bruto):
    """'jp¥' -> 'jpy', 'R$' -> 'brl', 'NIS' -> 'ils'."""
    s = sem_acento(bruto).lower()
    s = re.sub(r"[^a-z]", "", s)          # tira simbolo, cifrao, espaco
    return MOEDA.get(s, s)

# moedas SEM centavos no Stripe (unit_amount ja e o inteiro).
# NAO inclua idr: o Stripe trata a rupia com 2 casas (medido 10/12/2026).
ZERO_CASAS = {"jpy", "vnd"}

NOME_IDIOMA = {"pt": "Português", "en": "Inglês", "es": "Espanhol", "it": "Italiano",
               "fr": "Francês", "de": "Alemão", "ja": "Japonês", "zh": "Chinês",
               "ru": "Russo", "he": "Hebraico", "ar": "Árabe", "id": "Indonésio",
               "tr": "Turco", "vi": "Vietnamita"}


def url_capa(arquivo):
    """URL publica da capa, com o nome percent-encoded (o '¥' do japones)."""
    return "%s/%s" % (REPO_CAPAS, urllib.parse.quote(arquivo))


def sem_acento(t):
    return "".join(c for c in unicodedata.normalize("NFD", str(t))
                   if unicodedata.category(c) != "Mn")


def ler_capas(caminho_local=""):
    """Devolve [(lang, faixa, moeda, produto, arquivo)] a partir dos nomes."""
    if caminho_local:
        arquivos = [f for f in os.listdir(caminho_local) if f.lower().endswith(".png")]
    else:
        import urllib.request
        url = "https://api.github.com/repos/arvigne-a1elos/capas-a1elos/contents/"
        req = urllib.request.Request(url, headers={"User-Agent": "a1elos-catalogo"})
        dados = json.load(urllib.request.urlopen(req, timeout=60))
        arquivos = [d["name"] for d in dados if d["name"].lower().endswith(".png")]

    # A moeda no nome do arquivo NAO e sempre ISO: o japones usa "jp¥"
    # (24 capas). Antes o padrao exigia 3 letras e essas 24 caiam fora.
    padrao = re.compile(r"^([a-z]+)_-_(\d{2})-(.+?)_-_(.+)\.png$", re.I)
    itens, fora = [], []
    for nome in arquivos:
        m = padrao.match(nome)
        if not m:
            fora.append(nome); continue
        idi, faixa, moe, slug = m.group(1).lower(), int(m.group(2)), m.group(3).lower(), m.group(4).lower()
        lang = IDIOMA.get(idi)
        prod = SLUG.get(slug)
        moeda = norm_moeda(moe)
        if not (lang and prod and moeda):
            fora.append(nome); continue
        itens.append((lang, faixa, moeda, prod, nome))
    return itens, fora


def valor(prod, lang, faixa):
    """Valor em unidades menores, lido da tabela unica do projeto."""
    if prod and prod in P.PRODUTO_FAIXA:
        return P.VALORES[lang][P.PRODUTO_FAIXA[prod]]
    return P.VALORES[lang][faixa]


def nome_produto(lang, faixa, moeda, prod, arquivo):
    """Nome do produto no Stripe, no padrao 'Idioma - NN-MOEDA - Produto'."""
    from main import PRODUTOS
    rotulo = (PRODUTOS.get(lang) or PRODUTOS["pt"]).get(prod) or prod
    return "%s - %02d-%s - %s" % (NOME_IDIOMA.get(lang, lang), faixa, moeda.upper(), rotulo)


def conectar(modo):
    var = "STRIPE_SECRET_KEY" if modo == "live" else "STRIPE_SECRET_KEY_TEST"
    chave = os.environ.get(var, "").strip()
    if not chave:
        sys.exit("Falta a variavel de ambiente %s" % var)
    prefixo = "rk_live_" if modo == "live" else "rk_test_"
    if not chave.startswith((prefixo, prefixo.replace("rk_", "sk_"))):
        sys.exit("Chave incompativel com o modo %s (esperado comecar com %s)." % (modo, prefixo))
    stripe.api_key = chave
    return chave


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--teste", action="store_true", help="modo TESTE")
    ap.add_argument("--live", action="store_true", help="modo PRODUCAO")
    ap.add_argument("--executar", action="store_true", help="cria de verdade")
    ap.add_argument("--limpar", action="store_true", help="desativa o que nao for do catalogo novo")
    ap.add_argument("--capas", default="", help="pasta local com as capas (opcional)")
    args = ap.parse_args()

    if args.teste == args.live:
        sys.exit("Escolha --teste OU --live.")

    modo = "live" if args.live else "teste"
    print("=" * 74)
    print("MODO:", "PRODUCAO (dinheiro de verdade)" if modo == "live" else "TESTE")
    print("ACAO:", "CRIAR" if args.executar else "SIMULACAO (nada sera criado)")
    print("=" * 74)

    # A simulacao NAO exige chave: assim o catalogo pode ser conferido inteiro
    # antes de existir credencial de producao.
    if args.executar:
        conectar(modo)
    else:
        os.environ.setdefault("STRIPE_SECRET_KEY",
                              os.environ.get("STRIPE_SECRET_KEY_TEST", "sk_test_simulacao"))

    itens, fora = ler_capas(args.capas)
    print("\ncapas lidas: %d | ignoradas: %d" % (len(itens), len(fora)))
    if fora[:5]:
        print("  exemplos ignorados:", fora[:5])

    vistos, catalogo = set(), []
    for lang, faixa, moeda, prod, arq in itens:
        chave = (lang, prod)
        if chave in vistos:
            print("  AVISO duplicada: %s %s (%s)" % (lang, prod, arq)); continue
        vistos.add(chave)
        catalogo.append({"lang": lang, "faixa": faixa, "moeda": moeda,
                         "produto": prod, "arquivo": arq,
                         "valor": valor(prod, lang, faixa),
                         "nome": nome_produto(lang, faixa, moeda, prod, arq)})

    print("produtos unicos: %d (esperado 336)" % len(catalogo))
    faltam = [(l, p) for l in P.IDIOMAS for p in P.PRODUTO_FAIXA
              if (l, p) not in vistos and p != "coletivo"]
    if faltam:
        print("  FALTANDO %d combinacoes; exemplos: %s" % (len(faltam), faltam[:8]))

    print("\n--- amostra ---")
    for c in catalogo[:3] + catalogo[100:102] + catalogo[-2:]:
        casas = 0 if c["moeda"] in ZERO_CASAS else 2
        exib = c["valor"] / (10 ** casas)
        print("  %-3s %-22s %10.2f %s" % (c["lang"], c["nome"][:22], exib, c["moeda"].upper()))

    if not args.executar:
        print("\nSIMULACAO. Para criar de verdade, repita com --executar")
        return

    # ---------- CRIA ----------
    print("\nCriando no Stripe...")
    resultado, erros = {}, []
    for i, c in enumerate(catalogo, 1):
        try:
            prod = stripe.Product.create(
                name=c["nome"],
                # O nome da capa japonesa tem "¥" (japones_-_00-jp¥_-_...).
                # Sem quote() o Stripe recusa a imagem e o produto nasce SEM
                # capa: aconteceu com os 24 do japones na primeira rodada.
                images=[url_capa(c["arquivo"])],
                metadata={"lang": c["lang"], "produto": c["produto"],
                          "faixa": str(c["faixa"]), "moeda": c["moeda"]},
            )
            # Price.create EXIGE product (ou product_data). Sem isso a API
            # recusa: "You must specify either product or product_data".
            preco = stripe.Price.create(
                currency=c["moeda"], unit_amount=c["valor"], product=prod.id,
                nickname="%s-%s" % (c["lang"], c["produto"]),
                metadata={"lang": c["lang"], "produto": c["produto"]},
            )
        except stripe._error.InvalidRequestError as e:
            # imagem recusada: cria sem imagem, o preco e o que importa
            if "image" in str(e).lower() or "url" in str(e).lower():
                prod = stripe.Product.create(name=c["nome"])
                preco = stripe.Price.create(currency=c["moeda"], unit_amount=c["valor"],
                                            product=prod.id,
                                            nickname="%s-%s" % (c["lang"], c["produto"]))
            else:
                erros.append((c["nome"], str(e)[:80])); continue
        except Exception as e:
            erros.append((c["nome"], str(e)[:80])); continue

        resultado.setdefault(c["lang"], {})[c["produto"]] = preco.id
        if i % 40 == 0:
            print("  %d/%d" % (i, len(catalogo)))

    print("criados: %d | erros: %d" % (sum(len(v) for v in resultado.values()), len(erros)))
    for e in erros[:10]:
        print("   ERRO:", e)

    sufixo = "live" if modo == "live" else "teste"
    with open("price_ids_%s.json" % sufixo, "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=2)

    bloco = ["PRICE_IDS = {"]
    for lang in P.IDIOMAS:
        if lang not in resultado:
            continue
        pares = ", ".join('"%s": "%s"' % (p, resultado[lang][p])
                          for p in sorted(resultado[lang]))
        bloco.append('    "%s": {%s},' % (lang, pares))
    bloco.append("}")
    texto = "\n".join(bloco)
    with open("PRICE_IDS_%s.txt" % sufixo, "w", encoding="utf-8") as f:
        f.write("# Gerado em %s\n%s\n" % (datetime.now().strftime("%d/%m/%Y %H:%M"), texto))
    print("\nBloco para o main.py gravado em PRICE_IDS_%s.txt" % sufixo)

    # ---------- LIMPA ----------
    if args.limpar:
        print("\nDesativando o que NAO for do catalogo novo (nada e apagado)...")
        novos = {v for d in resultado.values() for v in d.values()}
        novos_prod = set()
        for pid in novos:
            try:
                novos_prod.add(stripe.Price.retrieve(pid)["product"])
            except Exception:
                pass
        desativados = 0
        for p in stripe.Product.list(limit=100, active=True).auto_paging_iter():
            if p.id in novos_prod:
                continue
            try:
                stripe.Product.modify(p.id, active=False); desativados += 1
            except Exception:
                pass
        for pr in stripe.Price.list(limit=100, active=True).auto_paging_iter():
            if pr.id in novos:
                continue
            try:
                stripe.Price.modify(pr.id, active=False)
            except Exception:
                pass
        print("  produtos antigos desativados: %d" % desativados)


if __name__ == "__main__":
    main()
