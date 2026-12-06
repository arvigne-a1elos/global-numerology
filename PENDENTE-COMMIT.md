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