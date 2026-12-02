import main

CASOS = {
 "express":     {"nome":"Antonio Vigne","birth":"1970-05-20","lang":"pt"},
 "vida":        {"nome":"Antonio Vigne","birth":"1970-05-20","lang":"pt"},
 "completo":    {"nome":"Antonio Vigne","birth":"1970-05-20","lang":"pt"},
 "ia":          {"nome":"Antonio Vigne","birth":"1970-05-20","lang":"pt","dado":"Mel","energia":"5"},
 "urna":        {"nome":"Antonio Vigne","birth":"1970-05-20","lang":"pt","dado":"Antonio Vigne Vereador"},
 "eleitoral":   {"nome":"Antonio Vigne","birth":"1970-05-20","lang":"pt","dado":"12345"},
 "imovel":      {"nome":"Antonio Vigne","birth":"1970-05-20","lang":"pt","dado":"Rua das Flores 100"},
 "calendario":  {"nome":"Antonio Vigne","birth":"1970-05-20","lang":"pt","dado":"2026-12"},
 "artistico":   {"nome":"Antonio Vigne","birth":"1970-05-20","lang":"pt","dado":"Vigne"},
 "bebe":        {"nome":"Antonio Vigne","birth":"1970-05-20","lang":"pt","dado":"Luna"},
 "assinatura":  {"nome":"Antonio Vigne","birth":"1970-05-20","lang":"pt","dado":"Antonio Vigne"},
 "negocio":     {"nome":"Antonio Vigne","birth":"1970-05-20","lang":"pt","dado":"A1ELOS"},
 "casal":       {"nome":"Antonio","birth":"1970-05-20","lang":"pt","dado":"Antonio|Maria","detalhe":"1970-05-20|1975-03-10"},
 "familia":     {"nome":"Antonio","birth":"1970-05-20","lang":"pt","dado":"Antonio|Maria|Joao","detalhe":"1970-05-20|1975-03-10|2005-01-01"},
 "compatibilidade_equipes": {"nome":"Antonio","birth":"1970-05-20","lang":"pt","dado":"Antonio|Maria|Joao","detalhe":"1970-05-20|1975-03-10|2005-01-01","energia":"8"},
 "coletivo":    {"nome":"Antonio","birth":"1970-05-20","lang":"pt"},
 "nome_pet":    {"nome":"Mel","birth":"2000-01-01","lang":"pt","dado":"Mel","dado2":"Frida","dado3":"Memel","energia":"5"},
 "nickname":    {"nome":"Vigne","birth":"2000-01-01","lang":"pt","dado":"Vigne","energia":"8"},
 "nome_dominio":{"nome":"a1elos","birth":"2000-01-01","lang":"pt","dado":"a1elos","energia":"8"},
 "nome_canal":  {"nome":"A1ELOS","birth":"2000-01-01","lang":"pt","dado":"A1ELOS","energia":"8"},
 "nome_equipe": {"nome":"A1ELOS","birth":"2000-01-01","lang":"pt","dado":"A1ELOS","energia":"8"},
 "nome_ong":    {"nome":"Instituto","birth":"2000-01-01","lang":"pt","dado":"Instituto","energia":"6"},
 "nome_projeto":{"nome":"Projeto","birth":"2000-01-01","lang":"pt","dado":"Projeto","energia":"8"},
 "nome_evento": {"nome":"Encontro","birth":"2000-01-01","lang":"pt","dado":"Encontro","energia":"3"},
}

for prod, meta in CASOS.items():
    meta["tipo"] = prod
    try:
        r = main.regenerar_pdf_por_meta(meta)
        print(f"{prod:26} {'PDF OK' if r else 'SEM PDF'}")
    except Exception as e:
        print(f"{prod:26} ERRO: {e}")