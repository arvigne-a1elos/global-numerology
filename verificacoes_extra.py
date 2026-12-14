# -*- coding: utf-8 -*-
"""
verificacoes_extra.py
Checagens que o verificar.py nao faz:
  E1 - sintaxe JavaScript (node --check)
  E2 - JSON valido
  E3 - arquivos que nao devem estar em static/
  E4 - constantes criticas duplicadas
  E5 - rotas GET que mudam estado (revisao manual)
  E6 - token com falha aberta (revisao manual)

Nao altera nenhum arquivo. Codigo de saida 1 se houver falha.
Uso: python verificacoes_extra.py
"""
import json
import os
import re
import shutil
import subprocess
import sys

IGNORAR = {"_historico", "_ESQUELETO", "node_modules", "__pycache__",
           ".git", "artifacts", "data", "tmp"}

CONSTANTES = ["MESTRE_BASE", "PRODUTO_CURTO", "CURTO", "PET_TRAD",
              "PRECO_DISPLAY", "PRODUTO_FAIXA", "VALORES", "CASAS",
              "PADROES_ENDERECO", "NOTA_ENDERECO"]


def rel(raiz, caminho):
    return os.path.relpath(caminho, raiz)


def arquivos(raiz, extensao):
    for pasta, dirs, nomes in os.walk(raiz):
        dirs[:] = [d for d in dirs if d not in IGNORAR]
        for n in nomes:
            if n.lower().endswith(extensao):
                yield os.path.join(pasta, n)


def ler(caminho):
    try:
        with open(caminho, "r", encoding="utf-8", errors="replace") as f:
            return f.read()
    except Exception:
        return ""


# ---------- E1: sintaxe JavaScript ----------
def e1_sintaxe_js(raiz):
    print("\n=== E1  Sintaxe JavaScript ===")
    if not shutil.which("node"):
        print("[PULADO] node nao encontrado no PATH.")
        print("         Instale o Node.js e rode de novo. Sem isso a etapa nao existe.")
        return False
    total, falhas = 0, []
    for f in arquivos(raiz, ".js"):
        total += 1
        r = subprocess.run(["node", "--check", f],
                           capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        if r.returncode != 0:
            saida = (r.stderr or r.stdout).strip().splitlines()
            motivo = saida[0] if saida else "erro sem mensagem"
            falhas.append((rel(raiz, f), motivo))
    print("arquivos .js verificados: %d" % total)
    if falhas:
        for nome, motivo in falhas:
            print("  [FALHA] %s" % nome)
            print("          %s" % motivo)
        return False
    print("  todos com sintaxe valida")
    return True


# ---------- E2: JSON ----------
def e2_json(raiz):
    print("\n=== E2  JSON valido ===")
    total, falhas = 0, []
    for f in arquivos(raiz, ".json"):
        total += 1
        try:
            json.loads(ler(f))
        except Exception as e:
            falhas.append((rel(raiz, f), str(e)))
    print("arquivos .json verificados: %d" % total)
    if falhas:
        for nome, motivo in falhas:
            print("  [FALHA] %s -> %s" % (nome, motivo))
        return False
    print("  todos validos")
    return True


# ---------- E3: static/ limpo ----------
def e3_static(raiz):
    print("\n=== E3  Arquivos indevidos em static/ ===")
    pasta = os.path.join(raiz, "static")
    if not os.path.isdir(pasta):
        print("[PULADO] pasta static/ nao encontrada")
        return True
    proibidos = (".bak", ".py", ".pyc", ".env", ".sqlite", ".db", ".log")
    achados = []
    for n in sorted(os.listdir(pasta)):
        if n.lower().endswith(proibidos):
            achados.append(n)
    if achados:
        for n in achados:
            print("  [FALHA] static/%s esta publico" % n)
        return False
    print("  nenhum arquivo sensivel em static/")
    return True


# ---------- E4: constantes duplicadas ----------
def e4_duplicadas(raiz):
    print("\n=== E4  Constantes criticas duplicadas ===")
    mapa = {}
    for f in arquivos(raiz, ".py"):
        texto = ler(f)
        for linha_n, linha in enumerate(texto.splitlines(), 1):
            for c in CONSTANTES:
                if re.match(r"^\s*%s\s*=" % re.escape(c), linha):
                    mapa.setdefault(c, []).append("%s:%d" % (rel(raiz, f), linha_n))
    achou = False
    for c, locais in sorted(mapa.items()):
        if len(locais) > 1:
            achou = True
            print("  [ATENCAO] %s definida %d vezes:" % (c, len(locais)))
            for l in locais:
                print("            %s" % l)
    if not achou:
        print("  nenhuma constante critica duplicada")
    return True


# ---------- E5: rotas GET que mudam estado ----------
def e5_rotas(raiz):
    print("\n=== E5  Rotas GET que podem mudar estado (revisar) ===")
    main = os.path.join(raiz, "main.py")
    if not os.path.isfile(main):
        print("[PULADO] main.py nao encontrado")
        return True
    gatilhos = ("bonus", "admin", "gerar", "ativar", "enviar", "sugestao", "negociacao")
    achou = False
    for n, linha in enumerate(ler(main).splitlines(), 1):
        m = re.search(r'@app\.get\("([^"]+)"', linha)
        if not m:
            continue
        rota = m.group(1).lower()
        if any(g in rota for g in gatilhos):
            achou = True
            print("  [REVISAR] main.py:%d  @app.get(\"%s\")" % (n, m.group(1)))
    if not achou:
        print("  nenhuma rota GET com nome de acao")
    else:
        print("  Confira se cada uma exige token antes de agir.")
    return True


# ---------- E6: token com falha aberta ----------
def e6_token(raiz):
    print("\n=== E6  Token com falha aberta (revisar) ===")
    padrao = re.compile(r"if\s+(\w+)\s+and\s+token\s*!=\s*\1\b")
    achou = False
    for f in arquivos(raiz, ".py"):
        for n, linha in enumerate(ler(f).splitlines(), 1):
            if padrao.search(linha):
                achou = True
                print("  [FALHA ABERTA] %s:%d" % (rel(raiz, f), n))
                print("                 %s" % linha.strip())
    if not achou:
        print("  nenhum padrao de falha aberta")
    else:
        print("  Se a variavel de ambiente nao existir, a rota libera.")
        print("  Troque por: if not esperado or token != esperado: recusar")
    return not achou


def main():
    raiz = os.path.abspath(os.path.dirname(__file__))
    print("Raiz verificada: %s" % raiz)
    resultados = [
        ("E1 sintaxe JS", e1_sintaxe_js(raiz)),
        ("E2 JSON", e2_json(raiz)),
        ("E3 static/", e3_static(raiz)),
        ("E4 duplicadas", e4_duplicadas(raiz)),
        ("E5 rotas GET", e5_rotas(raiz)),
        ("E6 token", e6_token(raiz)),
    ]
    print("\n=== RESUMO ===")
    falhou = False
    for nome, ok in resultados:
        print("  %-16s %s" % (nome, "OK" if ok else "FALHA"))
        if not ok:
            falhou = True
    print("\n%s" % ("BLOQUEADO" if falhou else "LIBERADO"))
    return 1 if falhou else 0


if __name__ == "__main__":
    sys.exit(main())
