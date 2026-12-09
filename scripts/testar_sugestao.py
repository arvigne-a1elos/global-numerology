# -*- coding: utf-8 -*-
"""Teste PONTA A PONTA da sugestao de nome nos 12 produtos.

Gera o PDF de verdade pelo caminho do pagamento e confere, no texto impresso,
que a linha "Sugestão da IA" traz um nome cuja energia e EXATAMENTE a pedida.
Foi assim que apareceu o defeito do _dig (11 -> 2): a tabela dizia 11 e o nome
era de energia 2.

    python scripts/testar_sugestao.py
"""
from __future__ import annotations

import os
import re
import sys

AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, AQUI)
os.chdir(AQUI)
os.environ.setdefault("DATABASE_URL", "sqlite:////tmp/testar_sugestao.db")

ALVOS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 22, 33]

# produto: (subtipo que o front manda, sexo, nomes de entrada)
CASOS = {
    "nome_pet":    ("cao", "macho", "Thor"),
    "nickname":    ("gamer", "m", "Lobo"),
    "nome_dominio": ("loja", "f", "Loja do Tonho"),
    "nome_canal":  ("youtube", "m", "Canal do Tonho"),
    "nome_equipe": ("empresarial", "m", "Falcões"),
    "nome_projeto": ("social", "f", "Projeto Semear"),
    "nome_evento": ("show", "f", "Encontro das Águas"),
    "bebe":        ("bebe", "f", "Gabriel"),
    "artistico":   ("artistico", "f", "Tonho Vigne"),
    "assinatura":  ("assinatura", "m", "A. R. Vigne"),
    "negocio":     ("negocio", "m", "Pão Dourado"),
}


def energia_do_nome(nome):
    import nome_energia as ne
    return ne.energia_nome(nome)[0]


def extrair_sugestao(texto):
    """Le a linha da tabela que traz a sugestao e o nome da coluna 2."""
    for linha in texto.split("\n"):
        if "Sugest" in linha or "Sugestão da IA" in linha:
            # formato: "4 Duque 5 Macho Sugestão da IA"
            m = re.match(r"^\s*(?:IA\s*)?(\d+)\s+(.+?)\s+(\d+)\s+", linha)
            if m:
                return m.group(2).strip(), int(m.group(3))
    return None, None


def main():
    import main as app
    from pypdf import PdfReader

    falhas = []
    total = 0
    for produto, (subtipo, sexo, entrada) in CASOS.items():
        for alvo in ALVOS:
            total += 1
            meta = {
                "tipo": produto, "lang": "pt", "nome": subtipo,
                "dado": entrada, "dado2": "", "dado3": "", "detalhe": "",
                "nascimento": "1966-08-05", "birth": "1966-08-05",
                "energia": str(alvo), "sexo": sexo, "tipo_pet": subtipo,
            }
            try:
                pf = app.regenerar_pdf_por_meta(meta)
            except Exception as e:
                falhas.append((produto, alvo, "estourou: %s" % str(e)[:40]))
                continue
            if not pf or not os.path.exists(pf):
                falhas.append((produto, alvo, "sem PDF"))
                continue
            texto = "\n".join((p.extract_text() or "") for p in PdfReader(pf).pages)
            nome, en = extrair_sugestao(texto)
            os.remove(pf)
            # Se o nome digitado JA bate com a energia, nao ha sugestao a dar
            # — e o comportamento certo, nao falta. Cuidado: 11 tambem conta
            # como 2 (mestre e a base reduzida), entao compara os dois.
            import nome_energia as _ne
            _e, _soma = _ne.energia_nome(entrada)
            _bate = int(alvo) in (_e, _ne._dig(_e))
            if _bate:
                # Desde 09/12 a sugestao vem SEMPRE (o card promete
                # "Sugestoes"), entao ter sugestao aqui e o comportamento
                # certo — o que nao pode e a sugestao repetir o nome digitado.
                if nome and nome.strip().lower() == entrada.strip().lower():
                    falhas.append((produto, alvo,
                                   "sugeriu o proprio nome (%s)" % nome))
                continue
            if not nome:
                falhas.append((produto, alvo, "sem sugestao no PDF"))
                continue
            real = energia_do_nome(nome)
            if int(alvo) != real:
                falhas.append((produto, alvo, "%s tem energia %s" % (nome, real)))

    print("produtos testados: %d | combinacoes: %d | falhas: %d"
          % (len(CASOS), total, len(falhas)))
    for f in falhas:
        print("   %-14s alvo %-3s -> %s" % f)
    print("VEREDITO:", "TODAS AS SUGESTOES BATEM" if not falhas else "A CORRIGIR")
    return len(falhas)


if __name__ == "__main__":
    sys.exit(0 if main() == 0 else 1)
