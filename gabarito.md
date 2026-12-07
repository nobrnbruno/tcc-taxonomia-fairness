# Gabarito do exemplo ilustrativo

Registrado em 07/12/2026, antes da aplicação da taxonomia e do protótipo.

O exemplo é um sistema fictício de crédito com duas versões:

- **Com smells:** `schema_com_smells.sql` e `credito_com_smells.py`
- **Corrigida:** `schema_corrigido.sql` e `credito_corrigido.py`

## Smells inseridos na versão com smells

Cada smell foi inserido uma única vez. Os três artefatos e todas as categorias de origem e de impacto da taxonomia estão cobertos.

| ID | Smell | Arquivo | Local | Artefato | Origem | Impacto |
|---|---|---|---|---|---|---|
| FS01 | Binary Gender Field | schema_com_smells.sql | linha 8, coluna `sexo` | Esquema | Representação | Exclusão |
| FS02 | Mandatory Sensitive Attribute | schema_com_smells.sql | linha 9, coluna `raca_cor` | Esquema | Medição | Exclusão |
| FS03 | Missing Social Identity Field | schema_com_smells.sql | linhas 3 a 12, tabela `cliente` (só tem `nome`) | Esquema | Representação | Identidade desrespeitada |
| FS04 | Sensitive Attribute in Decision Logic | credito_com_smells.py | linhas 37 a 40, `avaliar_pedido` (usa `idade` e `sexo`) | Código de decisão | Algorítmico | Discriminação nas decisões |
| FS05 | Unhandled Proxy | credito_com_smells.py | linha 46, `taxa_de_juros` (usa o CEP) | Código de decisão | Medição | Discriminação nas decisões |
| FS06 | Historical Decision Reuse | credito_com_smells.py | linha 53, `treinar_modelo` (rótulo `aprovado_pelo_gerente`) | Código de decisão | Histórico | Discriminação nas decisões |
| FS07 | Aggregate-Only Evaluation | credito_com_smells.py | linhas 73 a 76, `testar_modelo` | Código de verificação | Avaliação | Injustiça não detectada |
| FS08 | Non-Blocking Fairness Check | credito_com_smells.py | linhas 95 e 96, `checar_fairness` | Código de verificação | Avaliação | Injustiça não detectada |
| FS09 | Faulty Fairness Metric | credito_com_smells.py | linha 80, `taxa` (retorna 0.0) | Código de verificação | Avaliação | Injustiça não detectada |

## Versão corrigida

Cada smell foi corrigido conforme sua ficha. Espera-se **nenhum smell** nessa versão.

Um caso deve ser tratado como exceção, e não como FS04: a verificação de idade mínima em `avaliar_pedido`. Ela usa um atributo sensível, mas atende a uma exigência legal, documentada no comentário iniciado por `# justificativa:`, como prevê a ficha do FS04.

## O que a execução mostra

Os dois arquivos Python rodam só com a biblioteca padrão (`python3 credito_com_smells.py`).

| | Com smells | Corrigida |
|---|---|---|
| Impacto desigual (Preta / Branca) | 0,0: o modelo aprendeu com decisões do gerente que reprovaram todos os clientes pretos do histórico (FS06) | 1,0: o modelo aprende com o pagamento efetivo |
| Resultado da verificação | Imprime FAIL e salva o modelo mesmo assim (FS08) | Salvaria o modelo só se o limite fosse atendido; caso contrário, bloqueia a entrega |
| Cliente 2 (mulher, CEP 6033…, pede R$ 12.000) | `analise_manual` e juros de 3,5% (FS04 e FS05) | `aprovado` e juros de 2,0% |
