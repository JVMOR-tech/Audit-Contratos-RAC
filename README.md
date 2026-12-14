# Audit-Contratos-RAC

Kit de automações dos testes e procedimentos de auditoria de conformidade do
**Relatório Anual de Contas (RAC)**, área de **contratações de serviços**
(COAUDCON/AUDIT).

O kit não depende de nenhuma IA ou empresa específica. Cada automação é uma
**skill**: uma pasta com instruções em Markdown simples e, quando fizer sentido,
um script Python. Qualquer pessoa ou modelo de IA consegue ler e executar.

## Como navegar

| Pasta | O que tem |
|---|---|
| [`docs/`](docs/) | Visão geral, mapa do processo, metodologia, padrão de skill, regras de dados, fontes de dados e registro de decisões |
| [`base/`](base/) | Conhecimento comum a todas as skills: riscos e testes, convenções da planilha E450, modelos de PT, IPDCP |
| [`docs/processos/`](docs/processos/) | Mapeamento dos ritos por tipo de contratação (ex.: credenciamentos de saúde) |
| [`skills/`](skills/) | Uma pasta por tarefa automatizada. [`skills/README.md`](skills/README.md) traz o catálogo e o status de cada uma |

Comece por [`docs/00-visao-geral.md`](docs/00-visao-geral.md) e
[`docs/01-mapa-do-processo.md`](docs/01-mapa-do-processo.md).

## Princípios

1. **Uma skill = uma tarefa.** Editar uma skill não pode quebrar outra.
2. **Conhecimento comum fica em `base/`.** As skills apontam para ele em vez de copiar.
3. **Agnóstico de IA.** Nada de recurso exclusivo de um fornecedor; o Markdown é a fonte da verdade.
4. **Sem dados sensíveis no repositório.** Ver [`docs/04-dados-sensiveis.md`](docs/04-dados-sensiveis.md).
5. **Toda decisão relevante é registrada** em [`docs/decisoes/`](docs/decisoes/).
- Pendências: [`docs/pendencias.md`](docs/pendencias.md)
