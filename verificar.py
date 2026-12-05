# -*- coding: utf-8 -*-
"""verificar.py - portao unico antes do commit.

Uso:
    python verificar.py
    python verificar.py main.py pdf_service.py

Sai com codigo 1 no primeiro problema encontrado.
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


def etapa_sintaxe(arquivos):
    print("[1/3] Sintaxe")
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


def etapa_duplicados():
    print("[2/3] Definicoes duplicadas no nivel do modulo")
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
    print("[3/3] Checadores do projeto")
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
    ok = etapa_sintaxe(alvos)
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
