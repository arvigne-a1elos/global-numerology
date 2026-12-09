#!/usr/bin/env python3
"""Aplica a REGRA DA SEGUNDA FOLHA sem tocar na estrutura existente.

Antonio (09/12): "ao passar para uma segunda linha os textos de cards mudam —
aumenta um pouco, nao muito, o espaco entre as linhas para um melhor
preenchimento da segunda folha".

Ideia: em vez de reescrever cada gerador, instalamos um MULTIPLICADOR global
de entrelinha (`_FATOR_ATUAL`) que `_estilo` e o `est()` dos cards de nome
consultam. Depois, um `build` instrumentado conta as folhas; se passou de uma,
refaz a mesma lista de flowables com o fator ligado.

Como a lista de flowables e construida UMA vez e reutilizada, a segunda
passagem precisa RECONSTRUIR os estilos — e por isso `_estilo` recebe o fator
no momento em que e chamado. A solucao sem reescrever os geradores: reexecutar
a funcao geradora inteira com o fator ligado.

Este script faz apenas tres insercoes pontuais, sem reindentar nada.
"""
import pathlib
import re
import sys

P = pathlib.Path("pdf_service.py")
s = P.read_text()
orig = s

# ---------------------------------------------------------------- 1) o fator
if "_FATOR_ATUAL" not in s:
    alvo = "ENTRELINHA = 1.5\n"
    assert alvo in s, "nao achei ENTRELINHA"
    s = s.replace(alvo, '''ENTRELINHA = 1.5

# REGRA DA SEGUNDA FOLHA (Antonio, 09/12): quando o PDF passa de uma folha, a
# entrelinha cresce um pouco (12%) para a folha extra ficar bem preenchida em
# vez de parecer sobra. `_FATOR_ATUAL` e 1.0 na primeira passagem.
FATOR_2A_FOLHA = 1.12
_FATOR_ATUAL = 1.0
''', 1)

# ------------------------------------------------- 2) _estilo consulta o fator
antigo = "                          leading=leading or tam * ENTRELINHA)"
if "_FATOR_ATUAL" not in s.split("def _num_energia")[0].split("def _estilo")[-1]:
    assert antigo in s
    s = s.replace(antigo,
                  "                          leading=leading or tam * ENTRELINHA * _FATOR_ATUAL)", 1)

# ------------------------- 3) o est() dos cards de nome tambem consulta
antigo2 = "                              leading=tam * 1.38)"
if antigo2 in s:
    s = s.replace(antigo2, "                              leading=tam * 1.38 * _FATOR_ATUAL)", 1)

# --------------------------------- 4) funcao de remontagem, no nivel do modulo
if "_remontar_2a_folha" not in s:
    anchor = "def _num_energia(data, chave):"
    assert anchor in s
    s = s.replace(anchor, '''def _remontar_2a_folha(fn_gerar, condicional=None):
    """Chama `fn_gerar()`; se o PDF sair com 2+ folhas, refaz com mais ar.

    `fn_gerar()` devolve o caminho do PDF ja construido. A remontagem liga
    `_FATOR_ATUAL`, entao os estilos nascem com a entrelinha maior — e
    `condicional()` permite pular a remontagem em produtos cujo layout nao
    deve mudar.
    """
    global _FATOR_ATUAL
    _FATOR_ATUAL = 1.0
    caminho = fn_gerar()
    if not caminho:
        return caminho
    if condicional is not None:
        try:
            if not condicional():
                return caminho
        except Exception:
            pass
    try:
        from pypdf import PdfReader
        if len(PdfReader(caminho).pages) <= 1:
            return caminho
    except Exception:
        return caminho
    try:
        _FATOR_ATUAL = FATOR_2A_FOLHA
        return fn_gerar() or caminho
    except Exception as _e:
        print("[pdf] remontagem da 2a folha falhou (%s)" % _e)
        return caminho
    finally:
        _FATOR_ATUAL = 1.0


def _num_energia(data, chave):''', 1)

if s == orig:
    print("NADA A FAZER (ja aplicado)")
    sys.exit(0)

P.write_text(s)
print("aplicado")
