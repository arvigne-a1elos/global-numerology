Duas notas de método

O RESULTADOS.md não é comando — é arquivo. Use notepad RESULTADOS.md, cole lá, salve.

E vale a regra que salvou o boot hoje: um teste antes de cada commit. O git show … > arquivo funcionou porque o commit anterior existia. Se o parêntese tivesse sido commitado junto com uma alteração maior, não haveria para onde voltar.

## 29/11/2026 — Regra da Dualidade concluída

**Fonte de verdade:** `REGRA-DUALIDADE.md` (commit f8d420f)

### Motor do par (11/2, 22/4, 33/6)
- [x] `referencia/cissay.py` — `reduzir` preserva 11/22/33; `reduzir_dual` devolve numero + base + mestre (0b618b4)
- [x] `produtos/nome.py` — 7 nomes com par. Prova: Frida soma 29 -> 11 (base 2); Jose soma 13 -> 4
- [x] `produtos/mapa.py` — 6 campos com par. Prova: soul_urge 22 (base 4); expression 7 ≠ personality 3
- [x] `nome_energia.py` — `avaliar_nomes` com laço, entradas e par; escolhido = primeiro nome (9a75c89)
- [x] `main.py` — passa dado3, energia, tipo_pet e sexo ao gerador (1770412)

### Explicação do 2 da Tabela Cissay
- [x] Texto "Acordo e Desacordo" em 14 idiomas, 3 contextos (casal, familia, equipe) — `dicionarios.py` 4152-4201
- [x] `get_dual` com `if grau != 2: return ""` — só dispara no grau 2
- [x] Integrado ao PDF em 8 pontos (`pdf_service.py` 773, 781, 824, 828, 1558, 1600, 1894)

### Explicação dos mestres
- [x] `MESTRE` em 14 idiomas: 11, 22, 33 — energia_desc.py (117dd1b5)
- [x] `descrever` aplica a Regra: 11 -> 11 e 2; 22 -> 22 e 4; 33 -> 33 e 6; 1-9 inalterados
- [x] Prova: `descrever(11,'pt')` termina em "Cooperacao e afeto"; `descrever(5,'pt')` = "Liberdade e curiosidade"
- [x] PDF de nomes explica o par de cada nome com mestre (commit desta etapa)

### Commits no GitHub
0b618b4 · a09fbd6 · feef162 · b97172d · 1770412 · 67e70ab · 9a75c89 · f8d420f · 117dd1b5

- [x] REGRA-IDIOMAS como fonte de verdade — todo texto visível nasce nos 14 (da909d2)
- [x] Conformidade verificada: DESC 14, MESTRE 14, CASAL/FAMILIA/EQUIPE 14, IA_TXT/TIPO_NOME/SEXO_NOME 14