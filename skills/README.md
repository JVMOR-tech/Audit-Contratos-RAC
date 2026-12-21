# Catálogo de skills

Backlog inicial, montado a partir do processo atual. Ordem e escopo a validar.

| Skill (tarefa) | Etapa | Riscos | Execução provável | Status |
|---|---|---|---|---|
| [`gerar-consolidado-pts`](gerar-consolidado-pts/) – gera o Word com um PT por amostra do auditor (modos prévio e final) | 7–8 | todos | Python + prompt | **em teste (v0.1)** |
| `validar-preenchimento-e450` (próxima) – checa códigos NUP/X/NA e OK/X/NA, formato de NUP, aplicabilidade por modalidade e justificativa de NA | 5–6, 8 | todos | Python | planejada |
| `gerar-cabecalho-pt-individual` – cria o PT de cada amostra a partir das linhas da E450 | 7 | todos | Python | planejada |
| `classificar-achado-ipdcp` – sugere o código IPDCP de uma ocorrência | 6–7 | todos | prompt | planejada |
| `redigir-achado` – estrutura condição, critério, causa, consequência e encaminhamento | 7 | todos | prompt | planejada |
| [`pedir-acesso-sigilosos`](pedir-acesso-sigilosos/) – gera o rascunho de email pedindo acesso aos processos sigilosos das amostras | 4 | todos | Python + prompt | **em teste (v0.1)** |
| [`localizar-nup-notas-fiscais`](localizar-nup-notas-fiscais/) – acha o NUP SIGAD da nota fiscal de cada NS a partir do processo de pagamento | 4 | R6–R8 | navegador + Python | **em teste (v0.1)** |
| `identificar-aditivos-r8` – lista aditivos/apostilamentos do exercício para o contrato da NS | 4 | R8 | Python (GESCON) | planejada |
| `calcular-taxa-desvio` – conta desvios e calcula limite superior (binomial) por atributo | 9 | todos | Python | planejada |

Para criar uma skill nova, copie [`_modelo/`](_modelo/) e siga o
[padrão](../docs/03-padrao-de-skill.md).
