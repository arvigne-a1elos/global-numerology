# 01/12/2026 - RELATORIO DO DIA 

RELATÓRIO DO DIA — 01 de dezembro de 2026

O que foi entregue e está provado

Entrega	Prova
Botão do PDF por URL real	main.py 721, 728, 730, 1225 — resolve a "falha na verificação de vírus" do Edge
Funil único sobre toggleForm	console produtos.js:1907, sem ReferenceError
Neutralizador dos 7 formulários estáticos	console neutralizados: 7
Delegação global energia/tipo/sexo	console produtos.js:1997
Captura do estado no clique	console energia = 7, tipo = gato, sexo = macho
PDF gerado nos dois caminhos	A1ELOS_Nome do Pet.pdf e A1ELOS_nome_pet_pt.pdf
Sintaxe do produtos.js	node --check → OK

O que foi identificado e corrigido

• ReferenceError: produto is not defined no funil (linha 1888 do build antigo) — resolvido no build com funil em 1907.
• Ambiente de teste errado: parte dos testes rodou em global-numerology.onrender.com com código desatualizado. Foi a causa de vários ciclos perdidos hoje.
• Servidor local fora do ar (ERR_CONNECTION_REFUSED, porta 8000 vazia) durante os testes em 127.0.0.1.

O que está aberto

#	Item	Sintoma preciso
1	Energia no PDF	marcou 7, PDF mostra "Energia alvo: 5"
2	Sexo no PDF	marcou Macho, PDF mostra "Fêmea" em todas as linhas
3	Tipo no visual	console diz gato, nenhum botão aparece marcado
4	Dois números destacados	5 em verde e 7 em dourado ao mesmo tempo
5	Build local ≠ build Render	1951 linhas (local) vs 1997 (produção)

Diagnóstico do dia

O sistema tem seis camadas entre o clique e o PDF. As quatro primeiras estão funcionando: funil, neutralizador, delegação e captura de estado. A quebra está entre a quinta (montagem da URL) e a sexta (metadados no Stripe → PDF). O fato de tipo atravessar e energia/sexo não atravessarem os mesmos três parâmetros na mesma função é o que permite isolar a falha a duas causas, e o teste DIAG decide entre elas.

O que precisa ser protegido até o fim do projeto

• REGRA-DUALIDADE.md e REGRA-IDIOMAS.md — versionados
• RESULTADOS.md — versionado
• Este relatório — a ser versionado agora
• O main.py com o botão do PDF por URL — não reverter

LISTA DE TRABALHO — atualizada em 01/12

#	Item	Estado
1	PRODUTO_UI + abrirColeta	✅ provado
2	Funil sobre toggleForm	✅ 1907, sem erro
3	Neutralizador (7 estáticos)	✅ neutralizados: 7
4	Delegação energia/tipo/sexo	✅ 1997, console confirma
5	Estado _coleta no clique	✅ 7 · gato · macho
6	Botão do PDF por URL	✅ main.py 721/728/730/1225
7	Tipo chega ao PDF	✅ Tipo: Gato
8	Energia chega ao PDF	❌ sai 5 — teste DIAG
9	Sexo chega ao PDF	❌ sai Fêmea — teste DIAG
10	Distinguir H1 (URL) de H2 (main.py)	⏳ DIAG + findstr
11	CSS: só um número marcado	⏳ 5 e 7 destacados juntos
12	CSS: tipo visível como marcado	⏳ Gato sem marcação
13	Igualar build local e Render	⏳ commit único dos 3 arquivos
14	Os 7 cards ponta a ponta	🔒 após 8–13
15	PDFs nos 14 idiomas (CJK/RTL)	🔒 após 14
16	24 produtos no pdf_produto	🔒 após 15
17	Checkout, webhook, entrega, Radar	🔒 após 16
18	Malha de navegação completa	🔒 após 17

CRONOGRAMA DE LANÇAMENTO — revisado em 01/12

Etapa	Período	Entrega	Critério de saída
E1	02/12	Energia e sexo no PDF · CSS consolidado · build único	URL com energia=7&tipo=gato&sexo=macho e PDF com "Energia alvo: 7 · Macho"
E2	03/12	Deploy consolidado + os 7 cards validados em produção	7 cards gerando PDF correto
E3	04–06/12	PDFs nos 14 idiomas	Árabe, hebraico, japonês e chinês renderizando glifos
E4	07–10/12	24 produtos no pdf_produto	Nenhum texto solto fora do dicionário do idioma
E5	11–15/12	Checkout, webhook, entrega, Stripe Radar	Compra real de ponta a ponta
E6	16–19/12	Malha de navegação (o supermercado)	Todos os caminhos chegando ao destino certo
Reserva	20–30/12	Correções	—

Desvio registrado: o E1 não fechou em 01/12. Ele escorregou um dia — não por regressão, mas porque a verificação de energia e sexo exige o teste que ainda não foi feito. Nada do que foi entregue hoje se perde.
