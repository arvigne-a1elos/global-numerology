# -*- coding: utf-8 -*-
"""motor.py — MOTOR ÚNICO de cálculo numerológico.

DECISÃO DO ANTONIO (08/12): unificar calc_service.py e numerologia_core.py
em um só. O que este módulo faz é ser a FACHADA dos dois, delegando para a
fonte de verdade (referencia/cissay.py) e mantendo as assinaturas antigas,
para que pdf_service.py e gerador_pdf.py continuem funcionando sem mudança.

REGRA DE REDUÇÃO — a diferença que existia entre os dois motores:
  * `reduzir(n)`         -> reduz SEMPRE até 1-9 (não preserva mestre).
                            É o que a tabela Cissay precisa: a grade dela é
                            1-9, 11, 22; o 11 e o 22 entram como LINHA, mas
                            a redução que a antecede é total.
  * `reduzir_com_mestre(n)` -> para em 11, 22 ou 33 quando o total cair neles.
                            É o que os cards e o texto precisam (6/33).

Antes: calc_service.reduzir PRESERVAVA mestre e numerologia_core.reduzir
também, enquanto cissay.reduzir reduzia — 30 valores divergiam em 1..300.
Agora há um lugar só, com as duas funções separadas e nomeadas.
"""
from referencia.cissay import (reduzir as _reduzir_total,
                               reduzir_dual as _dual,
                               energia_nome, energia_data,
                               compatibilidade, numero_pessoa,
                               MESTRES)


def reduzir(n, preservar_mestres=False):
    """Compatível com as duas assinaturas antigas.

    preservar_mestres=True  -> para em 11/22/33
    preservar_mestres=False -> reduz até 1-9 (padrão da tabela Cissay)
    """
    if preservar_mestres:
        return _dual(n)["numero"]
    return _reduzir_total(n)


def reduzir_com_mestre(n):
    """Reduz parando em 11, 22 ou 33 (o mestre é ponto de parada, não passagem)."""
    return _dual(n)["numero"]


def reduzir_base(n):
    """Reduz até 1-9, descartando o mestre (para a tabela de compatibilidade)."""
    return _reduzir_total(n)


# ===== o que os dois módulos antigos ofereciam =====
def calc_map(*a, **k):
    from produtos.mapa import calc_mapa as _cm
    return _cm(*a, **k)


def _delegar(nome):
    """Importa a função de produtos/ sob demanda (evita ciclo de import)."""
    def _f(*a, **k):
        import produtos.mapa as _m
        return getattr(_m, nome)(*a, **k)
    _f.__name__ = nome
    return _f


calc_mapa = _delegar("calc_mapa")
calc_grid = _delegar("calc_grid")


def calc_ciclos(lp, expr, alma, pers):
    """Ciclos de vida e seus números regentes.

    PRESERVA MESTRE, como o calc_service fazia: estes valores vao para o PDF
    como numero do ciclo, e o cliente lê "11" (não "2"). Se reduzir aqui, o
    relatorio muda de numero — verificado: 201 combinacoes divergiam.
    """
    fe = max(36 - min(lp, 36), 25)
    return {
        "fim_formativo": fe,
        "c1": reduzir_com_mestre(lp + expr),
        "c2": reduzir_com_mestre(expr + alma),
        "c3": reduzir_com_mestre(alma + pers),
    }


def calc_desafios(dia, mes, ano):
    """Os 3 desafios a partir da data."""
    d1 = reduzir_com_mestre(abs(dia - mes))
    d2 = reduzir_com_mestre(abs(mes - reduzir(ano)))
    dp_ = reduzir_com_mestre(abs(d1 - d2))
    return {"menor1": d1, "menor2": d2, "principal": dp_}


def calc_realizacoes(dia, mes, ano):
    """As 4 realizações."""
    return {
        "r1": reduzir_com_mestre(dia + mes),
        "r2": reduzir_com_mestre(dia + ano),
        "r3": reduzir_com_mestre(reduzir_com_mestre(dia + mes) +
                                 reduzir_com_mestre(dia + ano)),
        "r4": reduzir_com_mestre(dia + mes + ano),
    }


def calc_nome(nome):
    """Soma das letras do nome e a energia resultante."""
    return energia_nome(nome)


def caminho_vida(nome_ou_data, data_str=None):
    """Caminho de vida: aceita (data) ou (nome, data) como antes."""
    d = data_str if data_str is not None else nome_ou_data
    return energia_data(d)


def gerar_leitura(*a, **k):
    """Leitura do calendário — delega para o mapa, que é o motor de produtos."""
    try:
        from produtos.calendario import leitura_do_mes as _l
        return _l(*a, **k)
    except Exception:
        return ""


# re-exporta o que é usado direto pelos módulos que importavam os antigos
__all__ = ["reduzir", "reduzir_com_mestre", "reduzir_base", "calc_mapa",
           "calc_grid", "calc_ciclos", "calc_desafios", "calc_realizacoes",
           "calc_nome", "caminho_vida", "gerar_leitura", "energia_nome",
           "energia_data", "compatibilidade", "numero_pessoa", "MESTRES"]
