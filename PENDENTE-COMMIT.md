# PENDENTE-COMMIT — itens adiados

Nenhum item novo começa sem que este arquivo seja lido.
Formato: data | item | motivo do adiamento | onde está

2026-12-05 | 5 divergências de preço bloqueiam o passo 3 do verificar.py |
  dívida anterior a esta data; exige decisão de preço com Stripe em produção |
  referencia/precos.py + os 4 arquivos listados abaixo

## Detalhe da dívida de preços (checar_precos.py)

- static/produtos.js:118          declara PRODUTO_FAIXA
- static/translations.js:3810     declara PRODUTO_FAIXA
- static/translations.js:3857     declara PRECO_DISPLAY
- scripts/criar_precos_stripe.py:74  declara ZERO_DECIMAL (deve usar CASAS)
- A comparação com /api/precos falhou por timeout (instância dormindo)

Regra do projeto (23/11): só referencia/precos.py declara preço.
checar_precos.py:76 importa CASAS, VALORES e PRECO_DISPLAY de precos.py —
ou seja, PRECO_DISPLAY é nome canônico e sua redefinição em
translations.js é violação real, não falso positivo.
ZERO_DECIMAL duplica CASAS: violação real.
PRODUTO_FAIXA precisa de verificação: pode ser estrutura de faixas,
não valor monetário.

## Achados de 05/12/2026 — rotulos de energia

Quatro tabelas de rotulo coexistem e divergem em 7 das 9 energias:
  ENERGIAS (referencia/, pt) · ENERGIA_TRAD (produtos.js)
  ENERGIA_TITULOS (translations.js) · ENERGIAS_TRAD (translations.js)
So 3 (Brilho) e 8 (Poder) coincidem nas quatro.

A divergencia 6/7 nao e duas escolhas: e uma decisao de 6 nao propagada.
D-01 fixou 6 = Espiritualidade; o codigo manteve 6 = Harmonia e empurrou
Espiritualidade para o 7, que por sua vez aparece como "Analise" numa tabela.

DECISAO 05/12/2026: opcao C (hibrida) — referencia/energias.py como fonte
unica dos rotulos, nos 14 idiomas, com campo curto que hoje iguala o
doutrinario. Trava: curto e contração do mesmo conceito, nunca sinonimo.

Pendente: fazer produtos.js e pdf_service consumirem referencia/energias.py
e apagar as tres tabelas locais. Enquanto isso, a divergencia persiste na tela.

Outros achados do mesmo dia:
- Nota editorial vazada ao cliente em ENERGIA_DESC tr e vi ("5 fala de amor
  romantico"). Existe em 2 dos 14 idiomas; nos outros 12 nao.
- PRECO_DISPLAY declarado com const (translations.js) e lido como
  window.PRECO_DISPLAY (produtos.js) — sem a ponte que ENERGIA_DESC recebeu.
- SERVICOS_TRAD e a quarta tabela de preco hardcoded, em 14 idiomas.
- checar_precos.py acusa "chaves inesperadas" na API: o verificador parece
  velho em relacao a precos.py, nao a API errada. Verificar antes de corrigir.