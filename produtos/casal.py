# -*- coding: utf-8 -*-
# produtos/casal.py - Mapa do Casal
# MOTOR ÚNICO: referencia/cissay.py (mesma fonte de familia.py e equipe.py)
from referencia.cissay import compatibilidade, numero_pessoa
from referencia.cissay import reduzir as _red, energia_nome as _en, energia_data as _ed
from referencia.cissay import reduzir_dual as _dual
from dicionarios import get_compat


def _mestre_de(nome, nasc):
    """Devolve (numero_final, mestre) da pessoa.

    REGRA DO ANTONIO (08/12): o numero final SEMPRE e a resposta, mas se antes
    dele apareceu um mestre o texto do mestre tambem e explicado. O calculo de
    compatibilidade continua pela tabela Cissay; isto e o TEXTO de apoio.
    """
    # O mestre pode aparecer em QUALQUER ponto antes do final:
    #   - na energia do NOME  (Lucas = 11)
    #   - na energia da DATA  (data que soma 11 ou 22)
    #   - na soma das duas    (se nao reduzir)
    # Se o mestre ficou intacto em algum desses pontos, o texto dele entra
    # junto da explicacao do numero final.
    try:
        en = _en(nome) or 0
        ed = _ed(nasc) or 0
    except Exception:
        return None, None
    if not en and not ed:
        return None, None
    mestres = []
    for valor in (en, ed, en + ed):
        if not valor:
            continue
        d = _dual(valor)
        if d["mestre"] and d["numero"] not in mestres:
            mestres.append(d["numero"])
    final = _dual(en + ed)["numero"] if (en + ed) else None
    return final, (mestres[0] if mestres else None)


def analisar_casal(nome1, nasc1, nome2, nasc2, apelido1="", apelido2="", lang="pt"):
    n1 = numero_pessoa(nome1, nasc1)
    n2 = numero_pessoa(nome2, nasc2)
    if n1 is None or n2 is None:
        return {"erro": "dados insuficientes", "nome1": nome1, "nome2": nome2}

    comp = compatibilidade(n1, n2)
    g = comp["grau"]
    # numero final de cada um e o mestre que houver antes dele
    _fin1, _mst1 = _mestre_de(nome1, nasc1)
    _fin2, _mst2 = _mestre_de(nome2, nasc2)

    # APELIDO E OPCIONAL (Antonio, 08/12): quem nao preenche apelido nao pode
    # ficar sem o que pagou. A compatibilidade pelo NOME (ga_nome, abaixo) e a
    # que vale; a do apelido e um complemento. Antes, sem apelido, o PDF saia
    # com "Compatibilidade: —" e sem explicacao explicita do par.
    _ap1 = (apelido1 or "").strip()
    _ap2 = (apelido2 or "").strip()
    a1 = numero_pessoa(_ap1, nasc1) if _ap1 else None
    a2 = numero_pessoa(_ap2, nasc2) if _ap2 else None
    ca = compatibilidade(a1, a2) if (a1 is not None and a2 is not None) else None
    ga = ca["grau"] if ca else None

    return {
        "nome1": nome1, "nasc1": nasc1, "numero1": n1,
        "energia1": n1, "energia_nome1": n1,
        "nome2": nome2, "nasc2": nasc2, "numero2": n2,
        "energia2": n2, "energia_nome2": n2,
        "compatibilidade": g,
        "numero_final1": _fin1, "mestre1": _mst1,
        "numero_final2": _fin2, "mestre2": _mst2,
        # dualidade e o GRAU 2 da tabela Cissay: o sim e o nao precisam
        # ser explicados (regra do Antonio, 08/12)
        "dualidade": (g == 2),
        "dualidade_apelido": (ga == 2) if ga is not None else False,
        "rotulo": comp["rotulo"], "rotulo_nome": comp["rotulo"],
        "dual": comp.get("dual", False),
        "alerta_dualidade": comp.get("alerta_dualidade"),
        "leitura": get_compat(g, "casal", lang) if g is not None else comp["rotulo"],
        # quando falta apelido, a compatibilidade "de apelido" repete a do
        # nome: o PDF sempre tem numero, rotulo e explicacao para mostrar.
        "apelido1": _ap1, "apelido2": _ap2,
        "compatibilidade_apelido": ga if ga is not None else g,
        "numero1_apelido": a1, "numero2_apelido": a2,
        "rotulo_apelido": (ca["rotulo"] if ca else comp["rotulo"]),
        "dual_apelido": ca.get("dual", False) if ca else False,
        "alerta_dualidade_apelido": ca.get("alerta_dualidade") if ca else None,
    }
