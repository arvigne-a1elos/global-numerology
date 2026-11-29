# -*- coding: utf-8 -*-
# produtos/mapa.py - Núcleo numerológico compartilhado
# FONTE ÚNICA: referencia/cissay.py
import dateutil.parser as dp

from referencia.cissay import (
    LETRAS_BASE,
    reduzir,
    reduzir_dual,
    energia_nome,
    energia_data,
    numero_pessoa,
    normalizar_nome,
)

# Reexporta explicitamente para o main.py
__all__ = [
    "reduzir", "reduzir_dual", "calc_mapa", "calc_grid",
    "analisar_express", "analisar_completo", "analisar_vida",
]

# Alias de compatibilidade com o resto do projeto
_LETRAS = LETRAS_BASE

VOGAIS = "AEIOU"


def calc_mapa(nome, data_str):
    bd = dp.parse(data_str).date()
    nu = normalizar_nome(nome)

    lp_dual = reduzir_dual(bd.day + bd.month + bd.year)

    total = vogais = consoantes = 0
    for ch in nu:
        val = _LETRAS.get(ch, 0)
        total += val
        if ch in VOGAIS:
            vogais += val
        else:
            consoantes += val

    assert vogais + consoantes == total, "partição de letras quebrada"

    expr_dual = reduzir_dual(total)
    alma_dual = reduzir_dual(vogais)
    pers_dual = reduzir_dual(consoantes)
    num_dual = reduzir_dual(lp_dual["numero"] + expr_dual["numero"])

    return {
        "life_path": lp_dual["numero"],
        "life_path_base": lp_dual["base"],
        "life_path_mestre": lp_dual["numero"] if lp_dual["mestre"] else None,
        "expression": expr_dual["numero"],
        "expression_base": expr_dual["base"],
        "expression_mestre": expr_dual["numero"] if expr_dual["mestre"] else None,
        "personality": pers_dual["numero"],
        "personality_base": pers_dual["base"],
        "personality_mestre": pers_dual["numero"] if pers_dual["mestre"] else None,
        "soul_urge": alma_dual["numero"],
        "soul_urge_base": alma_dual["base"],
        "soul_urge_mestre": alma_dual["numero"] if alma_dual["mestre"] else None,
        "realizacao": pers_dual["numero"],
        "realizacao_base": pers_dual["base"],
        "realizacao_mestre": pers_dual["numero"] if pers_dual["mestre"] else None,
        "destiny": num_dual["numero"],
        "destiny_base": num_dual["base"],
        "destiny_mestre": num_dual["numero"] if num_dual["mestre"] else None,
    }


def calc_grid(nome):
    g = {i: 0 for i in range(1, 10)}
    for ch in normalizar_nome(nome):
        v = _LETRAS.get(ch, 0)
        if 1 <= v <= 9:
            g[v] += 1
    return g


def analisar_express(nome, data_str):
    return {"mapa": calc_mapa(nome, data_str), "tipo": "express"}


def analisar_completo(nome, data_str):
    return {"mapa": calc_mapa(nome, data_str), "grid": calc_grid(nome), "tipo": "completo"}


def analisar_vida(nome, data_str):
    return {"mapa": calc_mapa(nome, data_str), "tipo": "vida"}
