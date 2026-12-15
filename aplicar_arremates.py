# -*- coding: utf-8 -*-
# Aplica 2 arremates por TEXTO EXATO. Cria backup antes. Nao usa numero de linha.
import os, sys, shutil, datetime

ARQ = "main.py"
if not os.path.isfile(ARQ):
    sys.exit("main.py nao encontrado nesta pasta.")
src = open(ARQ, "r", encoding="utf-8").read()
orig = src
rel = []

# ---- E1: remover a _fonte_do_idioma curta ----
CURTA = 'def _fonte_do_idioma(lang):\n    """Devolve (regular, bold) para o idioma, sempre registrado."""\n    return fonte_para(lang)\n'
for fim in ("\n\n", "\n", ""):
    if (CURTA + fim) in src:
        src = src.replace(CURTA + fim, "", 1)
        rel.append("E1 APLICADA: duplicata curta removida.")
        break
else:
    if CURTA in src:
        src = src.replace(CURTA, "", 1)
        rel.append("E1 APLICADA: duplicata curta removida (sem linha em branco).")
    elif 'Devolve (regular, bold) para o idioma' in src:
        rel.append("E1 PENDENTE: a versao curta existe com espacamento diferente. Apague a mao as 3 linhas.")
    else:
        rel.append("E1 JA LIMPO: so existe a versao com cache.")

# ---- E2: fechar a falha aberta de painel_bonus ----
VELHO = ('    esperado = os.getenv("BONUS_PAINEL_TOKEN", "")\n'
         '    if esperado and token != esperado:\n'
         '        raise HTTPException(403, "Token invalido")')
NOVO = ('    esperado = os.getenv("BONUS_PAINEL_TOKEN", "")\n'
        '    if not esperado:\n'
        '        raise HTTPException(404)\n'
        '    if token != esperado:\n'
        '        raise HTTPException(403, "Token invalido")')
n = src.count(VELHO)
if n == 1:
    src = src.replace(VELHO, NOVO, 1)
    rel.append("E2 APLICADA: painel_bonus recusa quando a variavel nao existe.")
elif n == 0:
    rel.append("E2 JA LIMPO: nenhuma ocorrencia. Nada mexido.")
else:
    rel.append("E2 NAO APLICADA: %d ocorrencias. Nada mexido." % n)

if src == orig:
    print("\n".join(rel)); print("\nNenhuma mudanca escrita."); sys.exit(0)

bak = "main.py.bak-" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
shutil.copy2(ARQ, bak)
open(ARQ, "w", encoding="utf-8").write(src)
print("\n".join(rel))
print("\nBackup: %s" % bak)
print("Linhas antes: %d | depois: %d" % (orig.count("\n"), src.count("\n")))
