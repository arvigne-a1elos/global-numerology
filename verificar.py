# -*- coding: utf-8 -*-
"""verificar.py - portao unico antes do commit.

Uso:
    python verificar.py                  # valida o que mudou + projeto inteiro
    python verificar.py main.py app.js   # valida arquivos especificos

Sai com codigo 1 no primeiro problema encontrado.

Etapa 1b (nova): valida a sintaxe de TODO .js versionado.
Motivo: static/produtos.js derrubou o site tres vezes (a ultima em 06/12,
48 minutos fora do ar). A etapa 1 validava apenas .py, e o arquivo que
quebrava a aplicacao nunca era olhado. Validar so o que mudou nao basta:
um commit feito pelo editor web do GitHub nao aparece no git status local.
"""
import os
import re
import subprocess
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
IGNORAR_PASTAS = {"_historico", "tests", "testes", "__pycache__",
                  ".git", "node_modules", "fonts"}

PADRAO_MODULO = re.compile(r"^(def|class)\s+(\w+)")


def arquivos_alterados():
    try:
        r = subprocess.run(["git", "status", "--porcelain"], cwd=RAIZ,
                           capture_output=True, text=True)
    except Exception:
        return []
    lista = []
    for linha in r.stdout.splitlines():
        caminho = linha[3:].strip().strip('"')
        if not caminho.lower().endswith(".py"):
            continue
        if os.path.isfile(os.path.join(RAIZ, caminho)):
            lista.append(caminho)
    return lista


def varrer_py():
    lista = []
    for pasta, subpastas, arquivos in os.walk(RAIZ):
        subpastas[:] = [s for s in subpastas if s not in IGNORAR_PASTAS]
        for a in arquivos:
            if a.endswith(".py"):
                lista.append(os.path.relpath(os.path.join(pasta, a), RAIZ))
    return sorted(lista)


def js_versionados():
    """Todo .js sob controle de versao, fora das pastas ignoradas.

    git ls-files, e nao git status: o commit de 06/12 11:11 veio do editor
    web do GitHub e o git status local estava vazio quando o site caiu.
    """
    try:
        r = subprocess.run(["git", "ls-files", "*.js"], cwd=RAIZ,
                           capture_output=True, text=True)
    except Exception:
        return []
    if r.returncode != 0:
        return []
    lista = []
    for caminho in r.stdout.splitlines():
        caminho = caminho.strip()
        if not caminho:
            continue
        if any(p in caminho.split("/") for p in IGNORAR_PASTAS):
            continue
        if not os.path.isfile(os.path.join(RAIZ, caminho)):
            continue
        # backup antigo versionado: nao quebra o site, mas nao deve existir
        if ".bak_" in caminho:
            continue
        lista.append(caminho)
    return sorted(lista)


def etapa_sintaxe(arquivos):
    print("[1/4] Sintaxe Python")
    falhas = 0
    for a in arquivos:
        r = subprocess.run([sys.executable, "-m", "py_compile", a],
                           cwd=RAIZ, capture_output=True, text=True)
        if r.returncode != 0:
            print("      ERRO em %s" % a)
            print(r.stderr.strip())
            falhas += 1
    if falhas:
        print("      %d arquivo(s) com erro de sintaxe" % falhas)
        return False
    print("      OK - %d arquivo(s)" % len(arquivos))
    return True


def etapa_sintaxe_js():
    print("[2/4] Sintaxe JavaScript")
    arquivos = js_versionados()
    if not arquivos:
        print("      nenhum .js versionado encontrado, etapa ignorada")
        return True
    try:
        subprocess.run(["node", "--version"], capture_output=True, check=True)
    except Exception:
        print("      node ausente: etapa IGNORADA (instale Node para valer)")
        return True
    falhas = 0
    for a in arquivos:
        r = subprocess.run(["node", "--check", a], cwd=RAIZ,
                           capture_output=True, text=True)
        if r.returncode != 0:
            print("      ERRO em %s" % a)
            linha = (r.stderr.strip().split("\n") or [""])[0]
            print("      " + linha[:160])
            falhas += 1
    if falhas:
        print("      %d arquivo(s) .js com erro de sintaxe" % falhas)
        return False
    print("      OK - %d arquivo(s) .js" % len(arquivos))
    return True


def etapa_duplicados():
    print("[3/4] Definicoes duplicadas no nivel do modulo")
    problemas = 0
    for a in varrer_py():
        definidas = {}
        with open(os.path.join(RAIZ, a), "r", encoding="utf-8",
                  errors="replace") as f:
            for numero, linha in enumerate(f, 1):
                m = PADRAO_MODULO.match(linha)
                if not m:
                    continue
                definidas.setdefault(m.group(2), []).append(numero)
        for nome, linhas in definidas.items():
            if len(linhas) > 1:
                problemas += 1
                print("      %s: %s definida %d vezes (linhas %s)"
                      % (a, nome, len(linhas),
                         ", ".join(str(n) for n in linhas)))
    if problemas:
        print("      %d duplicata(s) encontrada(s)" % problemas)
        return False
    print("      OK")
    return True


def etapa_checadores():
    print("[4/4] Checadores do projeto")
    opcionais = ["checar_precos.py", "checar_pdf_service.py",
                 "varre_traducoes.py"]
    rodou = False
    for nome in opcionais:
        if not os.path.isfile(os.path.join(RAIZ, nome)):
            continue
        rodou = True
        r = subprocess.run([sys.executable, nome], cwd=RAIZ,
                           capture_output=True, text=True)
        if r.returncode != 0:
            print("      FALHOU: %s" % nome)
            print((r.stdout or "").strip()[-800:])
            print((r.stderr or "").strip()[-800:])
            return False
        print("      OK - %s" % nome)
    if not rodou:
        print("      nenhum checador encontrado, etapa ignorada")
    return True


def main():
    alvos = sys.argv[1:]
    if not alvos:
        alvos = arquivos_alterados()
    if not alvos:
        print("Nada alterado no git. Vou checar o projeto inteiro.")
        alvos = varrer_py()
    ok = etapa_sintaxe([a for a in alvos if a.endswith(".py")] or varrer_py())
    if ok:
        ok = etapa_sintaxe_js()
    if ok:
        ok = etapa_duplicados()
    if ok:
        ok = etapa_checadores()
    if not ok:
        print("")
        print("BLOQUEADO - corrija antes de commitar.")
        return 1
    print("")
    print("TUDO OK - pode commitar.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

def etapa_sintaxe_js(raiz=None):
    """Etapa 1-b: valida todo .js fora de _historico com node --check."""
    import os, shutil, subprocess
    if raiz is None:
        raiz = os.path.dirname(os.path.abspath(__file__))
    if not shutil.which("node"):
        print("[AVISO] node ausente: sintaxe JS nao verificada")
        return True
    ignorar = {"_historico", "_ESQUELETO", "node_modules", "__pycache__", ".git",
               "artifacts", "data", "tmp"}
    falhas = 0
    for pasta, dirs, nomes in os.walk(raiz):
        dirs[:] = [d for d in dirs if d not in ignorar]
        for n in nomes:
            if not n.lower().endswith(".js"):
                continue
            caminho = os.path.join(pasta, n)
            r = subprocess.run(["node", "--check", caminho],
                               capture_output=True, text=True,
                               encoding="utf-8", errors="replace")
            if r.returncode != 0:
                falhas += 1
                print("[FALHA JS] %s" % os.path.relpath(caminho, raiz))
                print((r.stderr or r.stdout).strip())
    if falhas:
        print("Etapa JS: %d arquivo(s) com erro" % falhas)
        return False
    print("Etapa JS: OK")
    return True
