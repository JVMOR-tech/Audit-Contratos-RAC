# Convenções de preenchimento da E450.1.A

| Coluna | Atendido / sem desvio | Não atendido / com desvio | Não aplicável |
|---|---|---|---|
| Testes de controle | NUP do documento no SIGAD | `X` | `NA` |
| Procedimento substantivo | `OK` | `X` | `NA` |

- **Observações complementares do auditor**: título(s) da(s) ocorrência(s) do PT
  individual e justificativa de cada atributo marcado `NA`.
- Aplicabilidade: R2, R3 e R4 só para licitação; R5 só para contratação direta; R1 para ambas.
- R1–R5: processos principais da contratação. R6–R8: processos acessórios (pagamento,
  penalidade, aditivo etc.).
- A linha 81 de cada aba conta os `x` por coluna (taxa de desvio).
- A planilha tem a função VBA `BinomSampleVal(risco, n, k)` para o limite superior de desvio.
- Nas propostas de preenchimento, `NÃO LOCALIZADO` indica documento procurado e não encontrado. Não é código da
  E450: o auditor decide entre `X`, `NA` ou nova busca antes de copiar para a planilha.
- Regras por teste para credenciamentos de saúde (R6–R8): skill [`preencher-testes-r6-r8`](../skills/preencher-testes-r6-r8/).
