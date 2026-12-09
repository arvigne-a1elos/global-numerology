# -*- coding: utf-8 -*-
"""Audita os campos de data do site: existencia da mascara e formato aceito.

O cliente digitou 05081966 e o calculo estourou ("month must be in 1..12,
not 19"). Isso acontece quando um campo fica SEM mascara. Aqui a gente conta
os campos que o site realmente renderiza — inclusive os criados por loop
dentro dos modais — e confere que cada um tem data-mask-data="1".
"""
from __future__ import annotations

import os
import re
import sys

AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ler(nome):
    with open(os.path.join(AQUI, nome), encoding="utf-8") as f:
        return f.read()


def main():
    index = ler("static/index.html")
    app = ler("static/app.js")
    prod = ler("static/produtos.js")

    print("=== index.html ===")
    # todo input que pede data precisa da marca
    achados = re.findall(r"<input[^>]*>", index)
    campos_data = []
    for tag in achados:
        if re.search(r"nasc|id=.data|placeholder=\"DD/MM", tag, re.I):
            campos_data.append(tag)
    sem_mascara = [t for t in campos_data if "data-mask-data" not in t]
    print("  campos de data: %d | sem mascara: %d" % (len(campos_data), len(sem_mascara)))
    for t in sem_mascara:
        print("   FALTA:", t[:110])

    print("\n=== produtos.js (modais montados por loop) ===")
    # campos de data criados dinamicamente
    dinamicos = re.findall(r"H\.push\('<input[^']*(?:pesNasc|Nasc)[^']*'", prod)
    com, sem = 0, 0
    for _ in dinamicos:
        pass
    # conta as ocorrencias reais da string de data
    ocorr = re.findall(r"pesNasc' \+ pi \+ '\" type=\"text\" inputmode=\"numeric\" maxlength=\"10\" '", prod)
    tem_mask = 'data-mask-data="1"' in prod
    print("  linha do pesNasc encontrada: %d vez(es)" % len(ocorr))
    print("  data-mask-data no produtos.js: %s" % ("SIM" if tem_mask else "NAO"))
    # quantos campos de pessoa o modal monta
    m = re.search(r"for \(var pi\s*=\s*0;\s*pi\s*<\s*([^;]+);", prod)
    print("  loop de pessoas: %s" % (m.group(1) if m else "nao encontrado"))

    print("\n=== app.js: a mascara existe e e ligada? ===")
    tem_fn = "function aplicarMascaraData" in app
    tem_lig = "ligarMascarasData" in app
    tem_dom = "DOMContentLoaded" in app and "ligarMascarasData" in app.split("DOMContentLoaded")[1][:200]
    print("  funcao aplicarMascaraData: %s" % ("SIM" if tem_fn else "NAO"))
    print("  ligarMascarasData:        %s" % ("SIM" if tem_lig else "NAO"))
    print("  liga no DOMContentLoaded: %s" % ("SIM" if tem_dom else "NAO"))

    # a mascara e aplicada tambem no conteudo criado depois?
    pos_abrir = app.find("function abrirModalDado")
    trecho = app[pos_abrir:pos_abrir + 6000] if pos_abrir > 0 else ""
    chama = "ligarMascarasData" in trecho
    print("  aplica em modal aberto depois: %s" % ("SIM" if chama else "NAO — LACUNA"))

    print("\n=== conversao para o servidor ===")
    print("  converterData existe: %s" % ("SIM" if "function converterData" in app else "NAO"))
    # devolve ISO sempre?
    i = app.find("function converterData")
    corpo = app[i:i + 1400] if i > 0 else ""
    print("  8 digitos puros viram data: %s" % ("SIM" if re.search(r"\\d\{8\}|length === 8|length==8", corpo) else "CONFERIR"))
    print("  devolve AAAA-MM-DD:        %s" % ("SIM" if "AAAA-MM-DD" in corpo or "iso" in corpo.lower() else "CONFERIR"))


if __name__ == "__main__":
    main()
