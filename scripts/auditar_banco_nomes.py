# -*- coding: utf-8 -*-
"""Audita TODO banco de nomes: a chave de energia tem de bater com o nome.

Um nome guardado na chave errada faz o cliente receber sugestao de energia
diferente da que pagou. Foi o que apareceu em 09/12: "Bela" estava na chave 2
e a energia real dela e 11.

    python scripts/auditar_banco_nomes.py
"""
from __future__ import annotations

import os
import sys

AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, AQUI)
os.chdir(AQUI)

import nome_energia as ne  # noqa: E402

ALVOS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 22, 33]


def energia(nome):
    try:
        return ne.energia_nome(nome)[0]
    except Exception:
        return None


def auditar_banco_sexo(lang="pt"):
    ruins = []
    banco = ne.BANCO_SEXO.get(lang) or {}
    for tipo, sexos in banco.items():
        for sx, mapa in (sexos or {}).items():
            for chave, nome in (mapa or {}).items():
                real = energia(nome)
                if real is not None and real != chave:
                    ruins.append((lang, tipo, sx, chave, nome, real))
    return ruins


def auditar_proprios(lang="pt"):
    ruins = []
    banco = ne.BANCOS_PROPRIOS.get(lang) or {}
    for tipo, sexos in banco.items():
        for sx, mapa in (sexos or {}).items():
            for chave, nome in (mapa or {}).items():
                real = energia(nome)
                if real is not None and real != chave:
                    ruins.append((lang, tipo, sx, chave, nome, real))
    return ruins


def lacunas(lang="pt"):
    """Toda combinacao tipo x sexo precisa de nome para cada alvo."""
    faltando = []
    for tipo, sexos in (ne.BANCO_SEXO.get(lang) or {}).items():
        for sx, mapa in (sexos or {}).items():
            for a in ALVOS:
                if not (mapa or {}).get(a):
                    faltando.append((lang, tipo, sx, a))
    return faltando


def main():
    print("=== energia ERRADA na chave (BANCO_SEXO) ===")
    ruins = auditar_banco_sexo()
    for r in ruins:
        print("  %s/%s/%s chave=%-3s %-12s energia real=%s" % (r[1], r[2], r[0], r[3], r[4], r[5]))
    print("  total: %d" % len(ruins))

    print("\n=== energia ERRADA na chave (BANCOS_PROPRIOS) ===")
    p2 = auditar_proprios()
    for r in p2:
        print("  %s/%s/%s chave=%-3s %-12s energia real=%s" % (r[1], r[2], r[0], r[3], r[4], r[5]))
    print("  total: %d" % len(p2))

    print("\n=== lacunas (chave sem nome) ===")
    lf = lacunas()
    print("  total: %d" % len(lf))
    for x in lf[:20]:
        print("  ", x)

    total = len(ruins) + len(p2)
    print("\nVEREDITO: %s" % ("LIMPO" if total == 0 and not lf else "A CORRIGIR"))
    return total


if __name__ == "__main__":
    sys.exit(0 if main() == 0 else 1)
