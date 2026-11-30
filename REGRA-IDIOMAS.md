# Regra de Idiomas — A1ELOS (fonte de verdade)

## Escopo

Todo texto VISÍVEL AO USUÁRIO nasce, no mesmo movimento, nos 14 idiomas:

pt, en, es, it, fr, de, ja, zh, ru, id, tr, vi, he, ar

Não existe "depois eu traduzo". Não existe "começa em português e a gente
vê o resto". Se o texto não entra em 14, o texto não entra.

## Onde entra

No dicionário de DADOS do módulo responsável, nunca no código de exibição.

- Descrição de energia / número-mestre -> energia_desc.py (DESC, MESTRE)
- Compatibilidade / dualidade        -> dicionarios.py (COMPAT_TXT, DUAL_TXT)
- Rótulos de tipo, sexo, colunas     -> pdf_service.py (IA_TXT, TIPO_NOME, SEXO_NOME)
- Nome de produto                    -> PRODUCT_NAMES

Regra: quem desenha o PDF, o site ou o e-mail NÃO contém texto literal.
Quem desenha chama a função que busca no dicionário pelo idioma.

## Fora do escopo (excecao)

Texto tecnico NAO se traduz — fica em portugues:
mensagem de commit, comentario de codigo, mensagem de log interno.

## Regra de manutencao

Toda escolha de texto e verificada com uma contagem antes do commit:

  python -c "import energia_desc as e; print(sorted(e.DESC.keys()))"

Deve listar os 14. Se listar menos, o texto nao entra.

Nenhuma alteracao de texto pode contradizer este arquivo.
Quem acrescenta texto acrescenta nos 14 primeiro.