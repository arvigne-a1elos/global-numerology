# -*- coding: utf-8 -*-
"""Varredura dos 24 produtos: quantas folhas e quanto cada uma usa.

Mede o PDF real (páginas, linhas de texto) e avisa quando uma folha fica
abaixo do limite de aproveitamento. O critério é o do Antonio (09/12):
"poucas folhas bem preenchidas; muitas folhas mal preenchidas dão aspecto
de vácuo informativo".

    python scripts/varrer_pdf.py            # só mede
    python scripts/varrer_pdf.py --salvar   # copia as amostras para artifacts/
"""
from __future__ import annotations

import os
import shutil
import sys
import tempfile

AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, AQUI)
os.chdir(AQUI)
os.environ.setdefault("DATABASE_URL", "sqlite:///" + os.path.join(tempfile.gettempdir(), "varrer.db"))

# Linhas mínimas para considerar uma folha "bem preenchida".
# O corpo útil de uma A4 com estas margens cabe ~52 linhas de 9pt.
MIN_LINHAS = 30

# Cada produto: o que o front manda. O valor é (nome, dado, detalhe, extras).
# Montados como o site manda de verdade — o formato importa: foi um dado
# malformado que quebrou família e equipe em 08/12.
CASOS = {
    "express":            ("Antonio Roberto Vigne", "Antonio Roberto Vigne", "", {}),
    "completo":           ("Antonio Roberto Vigne", "Antonio Roberto Vigne", "", {}),
    "vida":               ("Antonio Roberto Vigne", "Antonio Roberto Vigne", "", {}),
    "calendario":         ("Antonio Roberto Vigne", "2026-10", "", {}),
    "imovel":             ("Antonio Roberto Vigne", "Rua das Flores 123", "", {}),
    "ia":                 ("Mapa Numerológico", "Maria Silva Souza", "", {"energia": "8"}),
    "nickname":           ("gamer", "Lobo|Nova|Kira", "", {"energia": "8", "tipo": "gamer"}),
    "nome_dominio":       ("loja", "Loja do Tonho|Pao Dourado|Casa Nova", "", {"energia": "8", "tipo": "loja"}),
    "nome_canal":         ("youtube", "Canal do Tonho|Vibe Flow|Pulse", "", {"energia": "8", "tipo": "youtube"}),
    "nome_equipe":        ("empresarial", "Falcões|Nexo|Vetta", "", {"energia": "8", "tipo": "empresarial"}),
    "nome_projeto":       ("social", "Projeto Semear|Aurora|Lume", "", {"energia": "8", "tipo": "social"}),
    "nome_evento":        ("show", "Encontro das Águas|Gala|Lume", "", {"energia": "3", "tipo": "show"}),
    "nome_pet":           ("cao", "Thor|Luna|Bidu", "", {"energia": "5", "tipo": "cao", "sexo": "macho"}),
    "nome_ong":           ("ONG", "Instituto Semear|Semear|IS", "", {"natureza": "ong"}),
    "artistico":          ("Antonio Roberto Vigne", "Tonho Vigne|Vega|Aurora", "", {"energia": "2"}),
    "bebe":               ("Gabriel Vigne", "Gabriel|Luna|Aiko", "", {"energia": "8"}),
    "assinatura":         ("Antonio Roberto Vigne", "A. R. Vigne|Vega|Core", "", {"energia": "8"}),
    "negocio":            ("Padaria", "Pão Dourado|Prime|Vetta", "", {"energia": "8"}),
    "urna":               ("Antonio Roberto Vigne",
                           "Antonio Roberto Vigne|Antonio Vigne|Tonho Vigne|Antonio R. Vigne|A. R. Vigne",
                           "", {"cargo": "vereador",
                                "nome1": "Antonio Roberto Vigne", "nome2": "Antonio Vigne",
                                "nome3": "Tonho Vigne", "nome4": "Antonio R. Vigne",
                                "nome5": "A. R. Vigne"}),
    "eleitoral":          ("Antonio Roberto Vigne", "12345", "",
                           {"cargo": "vereador", "sigla": "12", "numero": "12345",
                            "numero_existente": "12345"}),
    "casal":              ("Antonio Roberto Vigne", "Antonio Roberto Vigne|Valeria Doliwa Wislocki",
                           "1966-08-05;Toninho|1982-12-04;Val", {}),
    "familia":            ("Antonio Roberto Vigne", "Antonio Roberto Vigne|Gabriel Vigne|Valeria Wislocki",
                           "1966-08-05;Toninho|1985-03-12;Gabi|1990-11-23;Val", {}),
    "compatibilidade_equipes": ("Antonio Roberto Vigne", "Antonio Roberto Vigne|Gabriel Vigne|Valeria Wislocki",
                           "1966-08-05;Toninho|1985-03-12;Gabi|1990-11-23;Val", {"energia": "8"}),
    "coletivo":           ("Antonio Roberto Vigne", "Antonio Roberto Vigne", "", {"quantidade": "10"}),
}


def linhas(pagina):
    """Linhas de texto úteis (fora do rodapé e do cabeçalho de marca)."""
    t = pagina.extract_text() or ""
    uteis = []
    for l in t.split("\n"):
        s = l.strip()
        if not s:
            continue
        # rodapé e marca d'água não contam como conteúdo
        if s in ("A1ELOS", "© A1ELOS Assessoria e Consultoria"):
            continue
        if "A1ELOS Assessoria e Consultoria" in s and len(s) < 60:
            continue
        if "Documento sigiloso" in s:
            continue
        uteis.append(s)
    return uteis


def medir(produto, especial=None):
    import main
    from pypdf import PdfReader

    nome, dado, detalhe, extras = CASOS[produto]
    # produto de NOME: dado = nomes unidos por "|", como o site manda
    meta = {
        "tipo": produto, "lang": "pt", "nome": nome, "dado": dado,
        "dado2": "", "dado3": "", "detalhe": detalhe,
        "nascimento": (detalhe.split("|")[0].split(";")[0] if detalhe else "1966-08-05"),
        "birth": "1966-08-05", "energia": "", "sexo": "",
    }
    # "tipo" e o NOME DO PRODUTO no meta; o subtipo (gamer, loja, cao) vai em
    # tipo_pet. Sobrescrever "tipo" aqui fazia o produto cair no mapa comum.
    _sub = extras.pop("tipo", None) if extras else None
    if _sub:
        meta["tipo_pet"] = _sub
    meta.update(extras)

    if especial:
        pf = especial(meta)
    else:
        pf = main.regenerar_pdf_por_meta(meta)

    if not (pf and os.path.exists(pf)):
        return {"produto": produto, "erro": "sem PDF"}

    try:
        r = PdfReader(pf)
        por_folha = [len(linhas(p)) for p in r.pages]
        chars_folha = [len((p.extract_text() or "")) for p in r.pages]
        return {
            "produto": produto,
            "paginas": len(r.pages),
            "linhas": por_folha,
            "chars": chars_folha,
            "kb": os.path.getsize(pf) // 1024,
            "caminho": pf,
        }
    finally:
        pass


def main_varrer(salvar=False, destino=None):
    resultados = []
    for produto in sorted(CASOS):
        try:
            resultados.append(medir(produto))
        except Exception as e:
            resultados.append({"produto": produto, "erro": "%s: %s" % (type(e).__name__, str(e)[:80])})

    print("%-26s %5s %6s  %s" % ("produto", "pág", "KB", "linhas por folha"))
    print("-" * 72)
    ruins = []
    for r in resultados:
        if r.get("erro"):
            print("%-26s  FALHOU  %s" % (r["produto"], r["erro"]))
            ruins.append(r["produto"])
            continue
        # O contador de linhas mede MAL paragrafo longo: o ONG tem 25 linhas
        # no papel e a folha cheia, porque cada linha e um trecho de 200
        # caracteres. Contar caractere e mais honesto que contar linha.
        marcas = []
        for i, n in enumerate(r["linhas"]):
            if n < MIN_LINHAS:
                chars = (r.get("chars") or [0] * 99)[i] if i < len(r.get("chars") or []) else 0
                if chars >= 1500:
                    continue   # folha cheia em texto, mesmo com poucas linhas
                marcas.append("folha %d com %d linhas / %d chars" % (i + 1, n, chars))
        sinal = "  << " + "; ".join(marcas) if marcas else ""
        print("%-26s %5d %6d  %s%s" % (
            r["produto"], r["paginas"], r["kb"],
            " + ".join(str(n) for n in r["linhas"]), sinal))
        if marcas:
            ruins.append(r["produto"])

    print("-" * 72)
    print("produtos medidos: %d | com folha magra: %d" % (len(resultados), len(ruins)))
    if ruins:
        print("a corrigir:", ", ".join(ruins))

    if salvar:
        destino = destino or os.path.join(AQUI, "artifacts", "amostras-24")
        os.makedirs(destino, exist_ok=True)
        for r in resultados:
            if r.get("caminho") and os.path.exists(r["caminho"]):
                shutil.copy(r["caminho"], os.path.join(destino, "A1ELOS_%s_pt.pdf" % r["produto"]))
        print("amostras em", destino)

    # limpa os temporários
    for r in resultados:
        c = r.get("caminho")
        if c and os.path.exists(c):
            try:
                os.remove(c)
            except OSError:
                pass
    return resultados


if __name__ == "__main__":
    main_varrer(salvar="--salvar" in sys.argv)
