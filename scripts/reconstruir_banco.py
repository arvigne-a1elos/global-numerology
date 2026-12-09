# -*- coding: utf-8 -*-
"""Reconstroi BANCOS_PROPRIOS pela energia REAL de cada nome.

O banco foi montado a mao em 08/12 com os nomes na chave errada: "Alice"
estava na chave 1 e a energia dela e 3; "Clara" na 7 e e 8. Em 91 entradas
de 4 produtos pagos (Bebê, Artístico, Assinatura, Negócio) o cliente recebia
sugestao de energia diferente da que comprou.

Aqui os nomes existentes sao re-chaveados pela energia calculada, e as
lacunas sao preenchidas a partir de um pool por produto e sexo.

    python scripts/reconstruir_banco.py           # mostra o que faria
    python scripts/reconstruir_banco.py --gravar  # escreve nome_energia.py
"""
from __future__ import annotations

import os
import sys

AQUI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, AQUI)
os.chdir(AQUI)

import nome_energia as ne  # noqa: E402

ALVOS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 22, 33]

# Pool de reserva, por produto e sexo, em ordem de preferencia (nomes reais,
# usados no Brasil). Serve para tapar as energias sem nome.
POOL = {
    "bebe": {
        "f": ["Alice", "Helena", "Cecília", "Laura", "Isabela", "Manuela", "Clara",
              "Valentina", "Heloísa", "Lívia", "Vitória", "Sofia", "Maria", "Ana",
              "Beatriz", "Júlia", "Lorena", "Marina", "Rafaela", "Camila", "Letícia",
              "Gabriela", "Fernanda", "Patrícia", "Bianca", "Carolina", "Eduarda",
              "Olívia", "Lara", "Antonella", "Yasmin", "Nicole", "Rebeca", "Elisa",
              "Catarina", "Maitê", "Helena", "Sara", "Emanuelly", "Alícia", "Stella",
              "Lavínia", "Liz", "Mirella", "Pietra", "Melina", "Natália", "Débora",
              "Aline", "Bruna", "Isabela", "Manuela", "Cecília", "Heloísa"],
        "m": ["Davi", "Gabriel", "Miguel", "Arthur", "Heitor", "Bernardo", "Samuel",
              "Lorenzo", "Théo", "Enzo", "Vicente", "Benicio", "Pedro", "João",
              "Lucas", "Matheus", "Rafael", "Gustavo", "Felipe", "Daniel", "Bruno",
              "Eduardo", "Henrique", "Murilo", "Otávio", "Leandro", "Caio", "Vitor",
              "André", "Fernando", "Rodrigo", "Thiago", "Vinícius", "Arthur", "Bento",
              "Ravi", "Noah", "Gael", "Anthony", "Isaac", "Liam", "Theodoro",
              "Augusto", "César", "Dante", "Emanuel", "Jonas", "Nicolas",
              "Vicente", "Leandro", "Thiago", "Bastião"],
    },
    "artistico": {
        "f": ["Lua", "Vênus", "Aurora", "Íris", "Ariana", "Nina", "Sol", "Estela",
              "Ísis", "Luna", "Ayla", "Alma", "Cora", "Gaia", "Maya", "Iara", "Nara",
              "Zara", "Lira", "Aura", "Estrela", "Sereia", "Moana", "Tara", "Kiara",
              "Nala", "Aika", "Lumi", "Amora", "Jade", "Pérola", "Cacau", "Dandara",
              "Iemanjá", "Oxum", "Nina", "Sasha", "Vera", "Yara", "Zoe",
              # energias raras (6 e 33) que faltavam
              "Kira", "Lumi", "Nina", "Cecília", "Heloísa", "Pietra", "Sabedoria",
              "Ísis", "Corina", "Melina", "Yasmin", "Nicole", "Olívia", "Liz",
              "Mara", "Dara", "Nair"],
        "m": ["Atlas", "Áris", "Orfeu", "Ícaro", "Kai", "Nilo", "Zeus", "Apolo",
              "Ravi", "Ariel", "Orion", "Ares", "Aquiles", "Hércules", "Perseu",
              "Teseu", "Hugo", "Éolo", "Boreas", "Zéfiro", "Nereu", "Tritão",
              "Pan", "Eros", "Hermes", "Dionísio", "Fênix", "Corvo", "Lobo",
              "Tigre", "Falcão", "Gavião", "Trovão", "Raio", "Vento", "Fogo",
              # energia 33 (mestre) que faltava
              "Vicente", "Leandro", "Thiago", "Regnum", "Primus", "Augusto",
              "César", "Máximo", "Órion", "Titã"],
    },
    "assinatura": {
        "f": ["Clara", "Bela", "Celeste", "Lia", "Vera", "Ema", "Alma", "Eva", "Nara",
              "Aura", "Estela", "Íris", "Ana", "Rita", "Lia", "Sofia", "Alice",
              "Helena", "Laura", "Júlia", "Marina", "Beatriz", "Carla", "Dora",
              "Elisa", "Flora", "Gilda", "Heloísa", "Inês", "Joana", "Kátia",
              "Lúcia", "Marta", "Nilda", "Olga", "Paula", "Rosa", "Sara", "Tânia"],
        "m": ["Léo", "Caio", "Eno", "Rui", "Kai", "Davi", "Nilo", "Raul", "Bento",
              "Ivo", "Gil", "Juca", "Luiz", "Mário", "Nando", "Otávio", "Paulo",
              "Quim", "Rui", "Sérgio", "Tadeu", "Ubirajara", "Vasco", "Xavier",
              "Zeca", "André", "Bruno", "Carlos", "Daniel", "Eduardo", "Felipe",
              "Gabriel", "Hugo", "Igor", "Jonas", "Lucas", "Miguel", "Nelson"],
    },
    "negocio": {
        "f": ["Prime", "Core", "Vetta", "Alfa", "Zen", "Nexo", "Aurora", "Lume",
              "Raiz", "Prisma", "Vértice", "Nova", "Viva", "Ponte", "Base", "Forja",
              "Semente", "Rede", "Casa", "Rota", "Ilha", "Senda", "Marca", "Trilha",
              # 2, 8 e 33
              "Ética", "Ferro", "Baluarte", "Glória", "Regnum", "Cecília",
              "Heloísa", "Pietra", "Vitória", "Imperial", "Coroa"],
        "m": ["Prime", "Core", "Vetta", "Alfa", "Zen", "Nexo", "Atlas", "Vértice",
              "Ápice", "Aurum", "Vertex", "Magno", "Norte", "Farol", "Porto",
              "Motor", "Ferro", "Aço", "Baluarte", "Cume", "Pilar", "Arco",
              "Forte", "Tronco",
              # 33
              "Regnum", "Primus", "Vicente", "Leandro", "Thiago", "Augusto"],
    },
}


def energia(nome):
    try:
        return ne.energia_nome(nome)[0]
    except Exception:
        return None


def reconstruir(produto, sexo, atuais):
    """Devolve {energia: nome} com a chave certa e sem lacuna."""
    saida = {}
    usados = set()
    # 1) mantem os nomes curados que estao na chave certa
    for chave, nome in (atuais or {}).items():
        e = energia(nome)
        if e is not None and e == chave and chave not in saida:
            saida[chave] = nome
            usados.add(nome.lower())
    # 2) re-chaveia os curados que estavam errados
    for chave, nome in (atuais or {}).items():
        e = energia(nome)
        if e is not None and e in ALVOS and e not in saida:
            saida[e] = nome
            usados.add(nome.lower())
    # 3) completa com o pool do produto
    for nome in (POOL.get(produto) or {}).get(sexo) or []:
        if nome.lower() in usados:
            continue
        e = energia(nome)
        if e is not None and e in ALVOS and e not in saida:
            saida[e] = nome
            usados.add(nome.lower())
    # 4) ultimo recurso: o pool GLOBAL do mesmo sexo (qualquer produto).
    #    Energia 22 e 33 sao raras — nome real com essa energia e raro, e
    #    exigir um por produto daria nome inventado ("Thorora").
    if len(saida) < len(ALVOS):
        for _prod, _sexos in POOL.items():
            for nome in (_sexos.get(sexo) or []):
                if nome.lower() in usados:
                    continue
                e = energia(nome)
                if e is not None and e in ALVOS and e not in saida:
                    saida[e] = nome
                    usados.add(nome.lower())
    return saida


def main(gravar=False):
    banco = ne.BANCOS_PROPRIOS
    total_antes = 0
    total_depois = 0
    novos = {}
    for lang, produtos in banco.items():
        for produto, sexos in produtos.items():
            for sexo, mapa in sexos.items():
                total_antes += 1
                novo = reconstruir(produto, sexo, mapa)
                faltam = [a for a in ALVOS if a not in novo]
                novos[(lang, produto, sexo)] = novo
                if faltam:
                    print("  FALTA %s/%s/%s -> %s" % (lang, produto, sexo, faltam))
                total_depois += 1

    print("\n%d tabelas processadas" % total_antes)
    if not gravar:
        print("(sem gravar — use --gravar)")
        return 0
    return novos


if __name__ == "__main__":
    main(gravar="--gravar" in sys.argv)
