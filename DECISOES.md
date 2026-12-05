# DECISÕES — A1ELOS Global Numerology

Registro único das decisões fechadas. Se o código contrariar este arquivo,
o código está errado. Não reabra uma decisão sem registrar a nova data aqui.

Consolidado em 2026-12-05 a partir de:
  DECISOES.md (raiz) e docs/DECISOES.md (que fica como histórico)

## Regras de triagem (09/11/2026)
1. A MAIS EXITOSA VENCE. Em caso de contradição, prevalece a solução mais
   recente e bem-sucedida, que se adapta melhor ao sistema e não o contradiz.
2. O QUE FUNCIONA NÃO SE MUDA. Se está resolvido, não se mexe. Exceção:
   se a solução atual travou algo ou retirou qualidade, analisa-se caso a caso.
3. O MATERIAL É A MEMÓRIA. Sem contexto entre sessões, este arquivo mede o
   avanço real, sem ruído de informação fantasma do passado.
4. FAXINA POR ELIMINAÇÃO. O que não trava nada e não agrega é retirado.

## 2026-12-05 — Texto curto por produto × energia
Pet, Domínio e Projeto: texto próprio para as 9 energias e as 3 mestras.
Evento e Canal: herdam as 9, criam as 3 mestras, ajustam as de pessoa.
Nickname e Equipe: texto genérico da energia, sem linha nova.
Escopo: 48 linhas em português, 672 cadeias em 14 idiomas.
Critério de redação: o texto diz o que o cliente busca ao comprar AQUELE
produto com AQUELA energia. Não descreve a energia; descreve a intenção.
Exceção que confirma: Domínio energia 8 já serve com "Poder e realização".

## 2026-12-05 — Endereços do nickname
Lista fixa de plataformas: Instagram, TikTok, X e YouTube.
Mesmo handle, energia diferente por rede. Instagram e X usam barra simples;
TikTok e YouTube exigem @ no modelo de endereço, não no nome limpo.

## 2026-12-05 — Commit no ponto de fechamento
Todo item fechado termina com commit na mesma resposta em que fecha.
Nenhum item novo começa enquanto o anterior estiver não commitado.
O comando vem completo, sem marcador de lugar.
O fechamento inclui `git status --short` vazio como prova.
Se adiar, o item entra em PENDENTE-COMMIT.md, lido antes de trabalho novo.

## 2026-12-05 — Energia ideal do Pet = 5 (reconfirmada)
5 = amor atrativo e envolvimento emocional. Em animal traduz-se em amor
sentimental, carência e ciúmes. É o vínculo real. Fechada em 04/12,
reconfirmada em 05/12. Não reabre.

## 2026-11-23 — Fonte de verdade de PREÇOS
Hierarquia: Stripe → referencia/precos.py → /api/precos → todo o resto.
Stripe decide quanto é cobrado. precos.py registra; é o único arquivo
autorizado a conter número de preço. /api/precos publica, não decide.
main.py, app.js, produtos.js, translations.js e scripts consomem.
Casas decimais: JPY, VND, IDR = 0 no nosso código. Mapa em
referencia/precos.py::CASAS.
RESSALVA ABERTA: Stripe trata IDR como 2 casas; a tabela diz 0.
Resolver antes de abrir a Indonésia.
Exibição sempre de /api/precos. Proibido formatar preço no navegador.
Conferência: python checar_precos.py antes de cada commit. Exit 1 bloqueia.
Verificado em 23/11/2026 nas 6 faixas em JPY.

## 2026-11-23 — Fonte de verdade de CÁLCULO
Hierarquia: referencia/cissay.py → produtos/mapa.py → produtos.
cissay.py guarda a matriz, LETRAS_BASE, LETRAS_ESPECIAIS, reduzir,
numero_pessoa, normalizar_nome.
normalizar_nome: uma única definição, e ela aplica LETRAS_ESPECIAIS.
(Havia duas; a segunda sobrescrevia a primeira e ignorava 12 letras
especiais — 9 dos 14 idiomas.)
RESSALVA ABERTA: existem hoje 5 definições de `reduzir` no projeto
(cissay, nome_energia, numerologia_core, calc_service, eleitoral), com
três assinaturas diferentes. A hierarquia acima define cissay.py como
autoridade. As outras precisam ser convertidas em chamada a ela.

## 2026-11-23 — PDFs de relação (Casal, Família, Equipes)
Sem capa. Informações da capa vão nas folhas internas.
Blocos contíguos separados por linha ou título. Não abrir página por seção.
Numeração no rodapé: "N de TOTAL".
Fecho ("Documento sigiloso", ©) no rodapé do canvas, nunca como flowable.
Blocos: nome completo → apelido → síntese comparativa.

## 2026-11-23 — Nomes de arquivo proibidos na raiz
main_backup_precos.py, main_backup_precos_LOCAL.py, price_ids_teste.py,
apresentacao_textos.py, scripts/*_LOCAL.py. São cópias mortas que parecem
autoridade. Se precisar guardar, use _historico/ (fora do versionamento).

## 2026-10-24 — Tabela de desconto
10→10% | 50→15% | 100→20% | 200→30% | 500→40% | 1.000→45% | 2.000→50%
(teto automático). Acima de 2.000: negociação até 70%.
Nomenclatura oficial: Porta 1 (Planos Prontos), Porta 2 (Montar Sob Medida),
Porta 3 (Negociação B2B).
24º produto: mesmo motor do Mapa Família, nova capa, mercado B2B.
Energia do 24: aberta; sugere 8 (liderança), 4 (estrutura), 7 (análise).
Rótulo dos participantes: cargo quando identificado, ou Indivíduo 1, 2, 3.
CONTRADIÇÃO ABERTA: "a tabela deve existir IDÊNTICA em main.py, app.js e
produtos.js" conflita com a decisão de 23/11, que proíbe qualquer arquivo
além de precos.py de conter valor. Pela Regra 1, vale 23/11.
As tabelas de desconto continuam nos três arquivos; os PREÇOS, não.

## 2026-10-10 — Desconto automático e negociação
CONFIG_DESCONTO como fonte única; zona automática até 2.000, acima sob consulta.
Rota /api/negociacao para captar lead acima de 2.000 unidades.
Formulário de negociação com textos fixos em português (tradução pendente).

## 2026-10-09 — Nomes e energia de produtos
coletivo_empresarial renomeado para compatibilidade_equipes.
coletivo mantido como Bônus Coletivo (dois produtos distintos, sem colisão).
ENERGIA_IDEAL: compatibilidade_equipes = 8; coletivo fora do fluxo de energias.
toggleForm redefinido para abrir em modal.

## 2026-10-19 — Relatório e calendário
QR e download apontam para /api/relatorio/{session_id} (sobrevive a restart).
Calendário: _calPegaVisivel corrige a leitura do formulário clonado.

## 2026-10-12 — Idiomas
Fontes RTL ar/he resolvidas. apresentacao_textos com 14 idiomas × 107 chaves.

## 2026-09-11 e 2026-11-09 — Governança
Pasta docs/ separada da referencia/ para governança.
Planilha .xlsx é a fonte principal; GitHub guarda os relatórios .docx.
Disco pode ser separado antes dos 5 P1 (são conteúdo da nave, não do esqueleto).
5 pendências retiradas por triagem (P-15, P-26, P-42, P-52 e limpeza de referencia).
