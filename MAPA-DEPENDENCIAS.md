# MAPA DE DEPENDÊNCIAS — A1ELOS Global Numerology

Uma linha por área crítica. Nenhuma alteração começa antes de a linha ser lida.
Atualizado em 2026-12-05.

## O que quebra se mudar

### 1. Redução numérica — RISCO ALTO, HOJE AMBÍGUO
Definida em: cissay.py:139  def reduzir(n, preservar_mestres=False)
Também em:   nome_energia.py:60     def reduzir(n)
             numerologia_core.py:21  def reduzir(n: int) -> int
             calc_service.py:5       def reduzir(n, permitir_mestre=True)
             eleitoral.py:11         def reduzir(n)
Autoridade pela decisão de 23/11: cissay.py
Consome: mapa.py, produtos/*, PDF, interface
Quebra: destinos, personalidade, expressão, energia de nome e de endereço
AÇÃO: as quatro paralelas viram chamada a cissay.reduzir

### 2. Texto curto das energias
Definida em: textos_energia.py:123  def curto(numero, lang="pt")
Fonte de dados: dicionário CURTO (9 energias × 14 idiomas)
Consome: pdf_service._pdf_ia_nomes, linha 575
Quebra: a linha de texto de cada nome na tabela dos 7 cards
AÇÃO: receber produto; cascata produto→energia→base do mestre

### 3. Texto longo das energias
Definida em: textos_energia.py:132  def longo(numero, lang="pt")
Origem: referencia/semantica.py::obter_texto_energia
Consome: pdf_service, só quando o nome atinge o alvo
Quebra: o parágrafo do nome vencedor

### 4. Endereços virtuais
Definida em: textos_energia.py:163  def enderecos(...)
Dados: PADROES_ENDERECO (canal 5, domínio 4; nickname ausente)
Consome: pdf_service, condição presa a canal e domínio
Quebra: a seção de endereços e a nota de enquadramento
AÇÃO: acrescentar nickname + liberar a condição

### 5. Despacho do PDF
Definida em: main.py:584  def gerar_pdf(...)  (dispatcher)
e em: gerador_pdf.py:144  def gerar_pdf(...)  (orquestrador)
Consome: todas as 24 rotas de produto
Quebra: tudo — é o caminho da capa vazia
NOTA: mesmo nome em dois arquivos. O dispatcher tem de chamar o orquestrador.

### 6. Títulos dos produtos
Definidos em: dicionarios.py::PRODUTOS
e em: pdf_service.py::PRODUTOS
Consome: o título de capa de cada PDF e os cards
Quebra: o PDF sai com título errado. Dois lugares para o mesmo dado.

### 7. Preços
Autoridade: referencia/precos.py (decisão de 23/11)
Publica: /api/precos
Consome: checkout, cards, scripts
Quebra: cobrança errada
PROIBIDO na raiz por decisão: os cinco arquivos listados em 23/11

### 8. Formulário de coleta
Definido em: static/produtos.js (bloco do fim)
Consome: os 7 cards de IA
NÃO consome: os 3 produtos de cálculo (Express, Completo, Vida/Ano)
Quebra: os 3 produtos ficam com modal vazio
HISTÓRICO: c512ea9 apagou o arquivo; c401fca recriou pelo editor web;
1b8cb0c e 18b369b removeram as funções do formulário antigo

### 9. Normalização de nome
Definida em: cissay.py:97  def normalizar_nome(nome)
Única, e aplica LETRAS_ESPECIAIS — conforme decisão de 23/11.
Quebra: 12 letras especiais em 9 idiomas se alguém duplicar de novo
