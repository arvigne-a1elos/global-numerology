# MAPA DE DEPENDÊNCIAS — A1ELOS Global Numerology

Uma linha por área crítica. Nenhuma alteração começa antes de esta linha ser lida.
Atualizado em 2026-12-05. Números de linha confirmados por varredura do código.

## 1. Redução numérica — RISCO ALTO, HOJE AMBÍGUO

- **Definida em:** `cissay.py:139` — `def reduzir(n, preservar_mestres=False)`
- **Também em:** `nome_energia.py:60` — `def reduzir(n)`
- **Também em:** `numerologia_core.py:21` — `def reduzir(n) -> int`
- **Também em:** `calc_service.py:5` — `def reduzir(n, permitir_mestre=True)`
- **Também em:** `eleitoral.py:11` — `def reduzir(n)`
- **Autoridade pela decisão de 23/11:** `cissay.py`
- **Consome:** `mapa.py`, `produtos/*`, PDF, interface
- **Quebra:** destino, personalidade, expressão, energia de nome e de endereço
- **AÇÃO:** as quatro paralelas viram chamada a `cissay.reduzir`
- **NOTA:** três assinaturas diferentes. Só `cissay` preserva mestres por parâmetro.

## 2. Cálculo do mapa

- **Definida em:** `produtos/mapa.py:28` — `def calc_mapa(nome, data_str)`
- **Também em:** `calc_service.py:20` — `def calc_mapa(nome, data_str)`
- **Autoridade:** `mapa.py`
- **Quebra:** os três produtos de cálculo (Express, Completo, Vida/Ano)
- **AÇÃO:** verificar se `calc_service` é usado antes de remover

## 3. Normalização de nome — CONFORME

- **Definida em:** `cissay.py:97` — `def normalizar_nome(nome)`
- **Única**, e aplica `LETRAS_ESPECIAIS` — conforme decisão de 23/11
- **Quebra:** 12 letras especiais em 9 idiomas se alguém duplicar de novo
- **STATUS:** a correção de 23/11 se manteve. Não mexer.

## 4. Texto curto das energias

- **Definida em:** `referencia/textos_energia.py:123` — `def curto(numero, lang="pt")`
- **Dados:** dicionário `CURTO` (9 energias × 14 idiomas)
- **Consome:** `pdf_service.py:575`, dentro de `_pdf_ia_nomes`
- **Quebra:** a linha de texto de cada nome na tabela dos 7 cards
- **DEFEITO ATIVO:** `curto()` chama `_dig` para mestres, e `_dig` devolve o próprio mestre; `CURTO` não tem as chaves 11/22/33, então o retorno é vazio
- **AÇÃO:** receber o produto; cascata produto → energia → base do mestre

## 5. Texto longo das energias

- **Definida em:** `referencia/textos_energia.py:132` — `def longo(numero, lang="pt")`
- **Origem:** `referencia/semantica.py::obter_texto_energia`
- **Consome:** `pdf_service`, só quando o nome atinge o alvo
- **Quebra:** o parágrafo do nome vencedor

## 6. Endereços virtuais

- **Definida em:** `referencia/textos_energia.py:163` — `def enderecos(produto, nome, plataforma="", web=True)`
- **Apoio:** `referencia/textos_energia.py:143` — `def slug(nome)`
- **Dados:** `PADROES_ENDERECO` — canal 5 modelos, domínio 4, **nickname ausente**
- **Consome:** `pdf_service`, com condição presa a canal e domínio
- **Quebra:** a seção de endereços e a nota de enquadramento
- **DEFEITO ATIVO:** `slug()` remove tudo que não é letra ou número, então o `@` desaparece. TikTok e YouTube exigem `@` no modelo, não no nome limpo
- **AÇÃO:** acrescentar nickname nos dados e liberar a condição na impressão

## 7. Texto de enquadramento do endereço — DUPLICADO

- **Definida em:** `referencia/textos_energia.py:100` — `def nota_endereco(lang="pt")`
- **Também em:** `referencia/textos_energia.py:214` — `def nota_endereco(lang="pt")`
- **Vale a segunda.** As duas funcionam, mas a primeira é código morto
- **AÇÃO:** remover a de 100 e o `_idioma`/`PADRAO` se ficarem órfãos

## 8. Redução numérica auxiliar — DOIS `_dig`

- **Definida em:** `nome_energia.py:53` — `def _dig(n)`
- **Também em:** `referencia/textos_energia.py:113` — `def _dig(n)`
- **Quebra:** o texto curto dos cards, se as duas divergirem
- **AÇÃO:** confirmar se preservam 11/22/33 igual. Hoje preservam.

## 9. Despacho do PDF — DOIS NOMES IGUAIS

- **Definida em:** `main.py:584` — `def gerar_pdf(prod, data, ...)` (dispatcher)
- **Também em:** `gerador_pdf.py:144` — `def gerar_pdf(produto, dados, ...)` (orquestrador)
- **Consome:** todas as 24 rotas de produto
- **Quebra:** tudo — é o caminho da capa vazia de 03 e 04/12
- **NOTA:** o dispatcher engole exceção e cai em `_gerar_pdf_local`. É deliberado.

## 10. Template do PDF por produto

- **Definida em:** `pdf_service.py:602` — `def pdf_produto(produto, dados, nome, bd_str, lang, dado="")`
- **Consome:** orquestrador, para todos os produtos
- **Quebra:** a escolha do template de cada card

## 11. Títulos dos produtos — DOIS LUGARES

- **Definidos em:** `dicionarios.py::PRODUTOS`
- **E em:** `pdf_service.py::PRODUTOS`
- **Consome:** o título de capa de cada PDF e os cards
- **Quebra:** o PDF sai com título errado
- **AÇÃO:** escolher uma fonte; a outra passa a ler dela

## 12. Avaliação de nomes

- **Definida em:** `nome_energia.py:365` — `def avaliar_nomes(nomes, tipo, energia_alvo, lang="pt", sexo="", web=False)`
- **Apoio:** `nome_energia.py:53` (`_dig`), `nome_energia.py:60` (`reduzir`)
- **Consome:** `gerador_pdf.py:194` (`dados["ia_nomes"]`)
- **Quebra:** os 7 cards inteiros

## 13. Preços — CONFORME

- **Autoridade:** `referencia/precos.py` (decisão de 23/11)
- **Publica:** `/api/precos`
- **Consome:** checkout, cards, scripts
- **Quebra:** cobrança errada
- **PROIBIDO na raiz:** `main_backup_precos.py`, `main_backup_precos_LOCAL.py`, `price_ids_teste.py`, `apresentacao_textos.py`, `scripts/*_LOCAL.py`
- **AÇÃO:** mover os cinco para `_historico/` — ainda estão na raiz

## 14. Formulário de coleta

- **Definido em:** `static/produtos.js`, bloco do fim
- **Consome:** os 7 cards de IA
- **NÃO consome:** os 3 produtos de cálculo (Express, Completo, Vida/Ano)
- **Quebra:** os 3 produtos ficam com modal vazio e alerta em laço
- **HISTÓRICO:** `c512ea9` apagou o arquivo; `c401fca` recriou pelo editor web; `1b8cb0c` e `18b369b` removeram as funções do formulário antigo; `675ca34` removeu as de preço

## 15. Apresentações

- **Definida em:** `main.py:1015` — `ap.gerar_pdf_slides(lang)`
- **E em:** `main.py:1017` — `ap.gerar_pdf_texto(lang)`
- **Quebra:** só a de slides gera arquivo; a de texto falha antes
