# -*- coding: utf-8 -*-
"""Remove as duas definicoes duplicadas com seguranca.

1. referencia/textos_energia.py -> remove a PRIMEIRA nota_endereco (a de 100)
2. pdf_service.py -> remove a SEGUNDA _rel_separador (a de 1698, sem docstring)
"""
import io
import os

RAIZ = os.path.dirname(os.path.abspath(__file__))


def ler(caminho):
    with io.open(os.path.join(RAIZ, caminho), "r", encoding="utf-8") as f:
        return f.readlines()


def gravar(caminho, linhas):
    with io.open(os.path.join(RAIZ, caminho), "w", encoding="utf-8",
                 newline="") as f:
        f.writelines(linhas)


def fim_do_bloco(L, inicio):
    """Retorna o indice da primeira linha que nao pertence ao bloco."""
    j = inicio + 1
    while j < len(L):
        s = L[j]
        if s.strip() == "":
            j += 1
            continue
        if not s.startswith(" ") and not s.startswith("\t"):
            break
        j += 1
    while j < len(L) and L[j].strip() == "":
        j += 1
    return j


# ---- 1. textos_energia.py: primeira nota_endereco
arq = os.path.join("referencia", "textos_energia.py")
L = ler(arq)
ocorr = [i for i, ln in enumerate(L) if ln.startswith("def nota_endereco(")]
print("textos_energia.py: nota_endereco nas linhas", [i + 1 for i in ocorr])
if len(ocorr) == 2:
    ini = ocorr[0]
    fim = fim_do_bloco(L, ini)
    print("  removendo linhas %d a %d" % (ini + 1, fim))
    del L[ini:fim]
    gravar(arq, L)
    print("  ok - %d linhas restantes" % len(L))
else:
    print("  nada feito (esperava 2 ocorrencias)")

# ---- 2. pdf_service.py: segunda _rel_separador
arq2 = "pdf_service.py"
L2 = ler(arq2)
ocorr2 = [i for i, ln in enumerate(L2) if ln.startswith("def _rel_separador(")]
print("pdf_service.py: _rel_separador nas linhas", [i + 1 for i in ocorr2])
if len(ocorr2) == 2:
    ini = ocorr2[1]
    fim = fim_do_bloco(L2, ini)
    print("  removendo linhas %d a %d" % (ini + 1, fim))
    del L2[ini:fim]
    gravar(arq2, L2)
    print("  ok - %d linhas restantes" % len(L2))
else:
    print("  nada feito (esperava 2 ocorrencias)")

print("")
print("Confira com: python verificar.py")
