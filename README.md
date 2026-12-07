# Fairness smells: exemplo ilustrativo e protótipo de detecção

Material de apoio a um trabalho de conclusão de curso que propõe uma taxonomia de *fairness smells* em código-fonte e em esquemas de bancos de dados.

Um *fairness smell* é um indício, presente em um artefato de software, de que o sistema pode tratar pessoas ou grupos de forma desigual.

## Conteúdo

| Arquivo | Descrição |
|---|---|
| `schema_com_smells.sql` | Esquema do sistema de crédito fictício, com *smells* inseridos |
| `credito_com_smells.py` | Regras de decisão, modelo e verificações, com *smells* inseridos |
| `schema_corrigido.sql` | Esquema com os *smells* corrigidos |
| `credito_corrigido.py` | Código com os *smells* corrigidos |
| `detector.py` | Protótipo que detecta os *smells* nos esquemas e no código |
| `gabarito.md` | Localização e classificação esperada de cada *smell*, registradas antes da análise |

## Como executar

Requer apenas Python 3.8 ou superior. Não há dependências externas.

```
# Executa o sistema nas duas versões
python3 credito_com_smells.py
python3 credito_corrigido.py

# Detecta os smells na versão com smells e compara com o gabarito
python3 detector.py schema_com_smells.sql credito_com_smells.py --gabarito gabarito.md

# Detecta os smells na versão corrigida (resultado esperado: nenhum)
python3 detector.py schema_corrigido.sql credito_corrigido.py
```

## Smells da taxonomia (versão 1.0)

| ID | Smell | Artefato | Origem | Impacto |
|---|---|---|---|---|
| FS01 | Binary Gender Field | Esquema | Representação | Exclusão |
| FS02 | Mandatory Sensitive Attribute | Esquema | Medição | Exclusão |
| FS03 | Missing Social Identity Field | Esquema | Representação | Identidade desrespeitada |
| FS04 | Sensitive Attribute in Decision Logic | Código de decisão | Algorítmico | Discriminação nas decisões |
| FS05 | Unhandled Proxy | Código de decisão | Medição | Discriminação nas decisões |
| FS06 | Historical Decision Reuse | Código de decisão | Histórico | Discriminação nas decisões |
| FS07 | Aggregate-Only Evaluation | Código de verificação | Avaliação | Injustiça não detectada |
| FS08 | Non-Blocking Fairness Check | Código de verificação | Avaliação | Injustiça não detectada |
| FS09 | Faulty Fairness Metric | Código de verificação | Avaliação | Injustiça não detectada |

## Uso de inteligência artificial

Os arquivos deste repositório foram produzidos com assistência de uma ferramenta de IA generativa (Claude, da Anthropic), a partir das fichas de detalhamento da taxonomia.

Todos os arquivos foram revisados e executados pelo autor do trabalho. Os resultados foram comparados com o gabarito, que foi registrado antes da análise.

## Limitações

O sistema é fictício e pequeno, e foi construído apenas para ilustrar a taxonomia. As heurísticas do protótipo dependem dos nomes de colunas e de funções e não acompanham o fluxo de dados entre funções. Por isso, o protótipo não deve ser usado para avaliar sistemas reais sem adaptação.
