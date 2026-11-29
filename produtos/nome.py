# -*- coding: utf-8 -*-
# produtos/nome.py - Análise de energia de nomes (12 produtos)
from referencia.cissay import reduzir_dual, energia_nome


def analisar_nome(nome, energia=None):
    soma = energia_nome(nome)
    dual = reduzir_dual(soma) if soma else {"numero": 0, "base": 0, "mestre": False}

    res = {
        "nome": nome.strip().title(),
        "soma": soma,
        "energia": dual["numero"],
        "energia_base": dual["base"],
        "mestre": dual["mestre"],
    }

    if energia:
        alvo = int(energia)
        res["energia_desejada"] = alvo
        res["match"] = alvo in (dual["numero"], dual["base"])

    return res