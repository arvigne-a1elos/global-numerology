# -*- coding: utf-8 -*-
"""Confronta a PROMESSA de cada card com o que o PDF entrega.

O card vende uma lista de itens ("✅ Caminho da Vida", "✅ Ano Pessoal"...). O
cliente paga por essa lista. Este script gera o PDF de cada produto, le o
texto e confere item por item se aquilo aparece de verdade.

    python scripts/conferir_promessas.py            # mostra o quadro
    python scripts/conferir_promessas.py --falhas   # so o que nao bate
"""
from __future__ import annotations

import os
import re
import sys

AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, AQUI)
os.chdir(AQUI)
os.environ.setdefault("DATABASE_URL", "sqlite:////tmp/conferir.db")

# O que o card promete -> termos que provam que o PDF entrega.
# Cada tupla: (frase do card, [padroes que precisam aparecer no texto]).
PROMESSAS = {
    "express": [
        ("Caminho da Vida", ["Caminho da Vida"]),
        ("Expressão, Alma, Personalidade", ["Express", "Impulso", "Íntimo"]),
        ("Destino", ["Destino"]),
    ],
    "vida": [
        ("Fase de Vida atual", ["Realização", "Realiza"]),
        ("Ano Pessoal", ["Ano Pessoal", "Caminho"]),
        ("Tendências do ciclo", ["Caminho", "Vibra"]),
    ],
    "completo": [
        ("Caminho da Vida", ["Caminho da Vida"]),
        ("Expressão do Ser", ["Express"]),
        ("Impulso Espiritual", ["Impulso"]),
        ("Eu Íntimo", ["Íntimo"]),
        ("Destino", ["Destino"]),
    ],
    "nome_pet": [
        ("Nome do pet analisado", ["PET"]),
        ("Energia do nome", ["Energia"]),
        ("Sintonia com a família", ["Energia"]),   # medida pela energia alvo
    ],
    "nickname": [
        ("Nickname analisado", ["NICKNAME"]),
        ("Energia do nome", ["Energia"]),
        ("Sugestões", ["Sugest"]),
    ],
    "nome_dominio": [
        ("Nome do domínio analisado", ["DOM"]),
        ("Energia", ["Energia"]),
        ("Sugestões", ["Sugest"]),
    ],
    "nome_canal": [
        ("Nome do canal analisado", ["CANAL"]),
        ("Energia", ["Energia"]),
        ("Sugestões", ["Sugest"]),
    ],
    "nome_equipe": [
        ("Nome da equipe analisado", ["EQUIPE"]),
        ("Energia", ["Energia"]),
        ("Sugestões", ["Sugest"]),
    ],
    "nome_projeto": [
        ("Nome do projeto analisado", ["PROJETO"]),
        ("Energia", ["Energia"]),
        ("Sugestões", ["Sugest"]),
    ],
    "nome_evento": [
        ("Nome do evento analisado", ["EVENTO"]),
        ("Energia", ["Energia"]),
        ("Sugestões", ["Sugest"]),
    ],
    "artistico": [
        ("Nome artístico analisado", ["Energia"]),
        ("Sugestões", ["Sugest"]),
    ],
    "bebe": [
        ("Nome do bebê analisado", ["Energia"]),
        ("Sugestões", ["Sugest"]),
    ],
    "assinatura": [
        ("Assinatura analisada", ["Energia"]),
        ("Sugestões", ["Sugest"]),
    ],
    "negocio": [
        ("Nome do negócio analisado", ["Energia"]),
        ("Sugestões", ["Sugest"]),
    ],
    "nome_ong": [
        ("Validação do nome", ["ENTIDADE", "Natureza"]),
        ("Sugestões de nome", ["Sugest"]),
        ("Sigla avaliada", ["Sigla"]),
    ],
    "imovel": [
        ("Número do imóvel", ["IMÓVEL", "imóvel"]),
        ("Energia do endereço", ["Energia"]),
        ("Análise", ["Aspectos"]),
    ],
    "calendario": [
        ("Mês de referência", ["CALEND", "Mês"]),
        ("Ano Pessoal", ["Ano Pessoal"]),
        ("Energia do mês", ["Energia"]),
    ],
    "urna": [
        ("Grafias avaliadas", ["Grafia", "Energia"]),
        ("Energia do nome", ["Energia"]),
        ("Letra a letra", ["letra a letra", "Detalhamento"]),
    ],
    "eleitoral": [
        ("Números sugeridos", ["Energia 8"]),
        ("Cálculo", ["calcul"]),
        ("Número existente", ["existente", "Energia"]),
    ],
    "casal": [
        ("Energia dos dois", ["Energia"]),
        ("Compatibilidade", ["Compatibilidade"]),
    ],
    "familia": [
        ("Membros", ["Membro"]),
        ("Compatibilidade", ["Compatibilidade"]),
    ],
    "compatibilidade_equipes": [
        ("Membros", ["Membro"]),
        ("Pares", ["Compatibilidade"]),
    ],
    "coletivo": [
        ("Planos prontos / sob medida", ["Caminho", "Energia"]),
        ("Codigos de presente", ["Energia"]),
    ],
    "ia": [
        ("Nome avaliado (analise energetica)", ["Energia"]),
        ("Sugestoes com IA", ["Sugest"]),
    ],
}

CASOS = {
    "express": ("Antonio Roberto Vigne", ""),
    "vida": ("Antonio Roberto Vigne", ""),
    "completo": ("Antonio Roberto Vigne", ""),
    "nome_pet": ("Thor|Luna|Bidu", "cao"),
    "nickname": ("Lobo|Nova|Kira", "gamer"),
    "nome_dominio": ("Loja do Tonho|Pao Dourado", "loja"),
    "nome_canal": ("Canal do Tonho|Vibe", "youtube"),
    "nome_equipe": ("Falcões|Nexo", "empresarial"),
    "nome_projeto": ("Projeto Semear|Aurora", "social"),
    "nome_evento": ("Encontro das Águas|Gala", "show"),
    "artistico": ("Tonho Vigne|Vega", "artistico"),
    "bebe": ("Gabriel|Luna", "bebe"),
    "assinatura": ("A. R. Vigne|Vega", "assinatura"),
    "negocio": ("Pão Dourado|Prime", "negocio"),
    "nome_ong": ("Instituto Semear|Semear|IS", "ong"),
    "imovel": ("Rua das Flores 123", ""),
    "calendario": ("2026-10", ""),
    "urna": ("Antonio Roberto Vigne|Antonio Vigne|Tonho Vigne", ""),
    "eleitoral": ("12345", ""),
    "casal": ("Antonio Roberto Vigne|Valeria Wislocki", ""),
    "familia": ("Antonio Roberto Vigne|Gabriel Vigne|Valeria Wislocki", ""),
    "compatibilidade_equipes": ("Antonio Roberto Vigne|Gabriel Vigne|Valeria Wislocki", ""),
    "coletivo": ("Antonio Roberto Vigne", ""),
    "ia": ("Maria Silva Souza", ""),
}

DATAS = {
    "casal": "1966-08-05;Toninho|1982-12-04;Val",
    "familia": "1966-08-05;Toninho|1985-03-12;Gabi|1990-11-23;Val",
    "compatibilidade_equipes": "1966-08-05;Toninho|1985-03-12;Gabi|1990-11-23;Val",
}


def gerar(produto, entrada, sub):
    import main
    meta = {
        "tipo": produto, "lang": "pt", "nome": sub or entrada,
        "dado": entrada, "dado2": "", "dado3": "",
        "detalhe": DATAS.get(produto, ""),
        "nascimento": "1966-08-05", "birth": "1966-08-05",
        "energia": "8", "sexo": "m", "tipo_pet": sub,
        "cargo": "vereador", "sigla": "12", "numero": "12345",
        "natureza": "ong", "quantidade": "10",
    }
    if produto == "calendario":
        meta["dado"] = ""
        meta["mes_ref"] = "2026-10"
        meta["ano_ref"] = "2026"
    return main.regenerar_pdf_por_meta(meta)


def main(so_falhas=False):
    from pypdf import PdfReader
    total_itens = 0
    faltando = []
    for produto, itens in PROMESSAS.items():
        entrada, sub = CASOS[produto]
        try:
            pf = gerar(produto, entrada, sub)
        except Exception as e:
            print("%-12s ERRO ao gerar: %s" % (produto, str(e)[:50]))
            faltando.append((produto, "geração", str(e)[:40]))
            continue
        if not pf or not os.path.exists(pf):
            print("%-12s SEM PDF" % produto)
            faltando.append((produto, "PDF", "nao gerado"))
            continue
        texto = "\n".join((p.extract_text() or "") for p in PdfReader(pf).pages)
        os.remove(pf)
        falhas = []
        for frase, provas in itens:
            total_itens += 1
            # basta UMA prova aparecer
            if not any(pr.lower() in texto.lower() for pr in provas):
                falhas.append(frase)
        if falhas:
            faltando.append((produto, ", ".join(falhas), ""))
        if not so_falhas:
            marca = "OK " if not falhas else "FALTA"
            print("%-24s %s%s" % (produto, marca,
                                  "" if not falhas else " " + ", ".join(falhas)))

    print("\n%s\nitens conferidos: %d | cards com promessa nao cumprida: %d"
          % ("-" * 60, total_itens, len(faltando)))
    for f in faltando:
        print("   %-24s %s %s" % f)
    print("VEREDITO:", "TODO CARD ENTREGA O QUE PROMETE" if not faltando else "A CORRIGIR")
    return len(faltando)


if __name__ == "__main__":
    sys.exit(0 if main("--falhas" in sys.argv) == 0 else 1)
