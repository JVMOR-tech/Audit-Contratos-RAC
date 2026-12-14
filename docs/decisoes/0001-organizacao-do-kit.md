# 0001 – Organização do kit

**Data:** 2026-12-14

## Contexto
Queremos automatizar testes do RAC sem depender de um fornecedor de IA, com
documentação que permita a qualquer pessoa entender e editar o kit.

## Decisão
- Repositório GitHub privado.
- Uma skill por **tarefa** (granularidade fina).
- Conhecimento comum em `base/`; skills apontam para ele.
- Execução por prompt de IA ou Python, escolhida caso a caso por eficiência, tempo e custo.
- Escopo: equipe toda, riscos R1 a R8. Construção do zero.

## Consequências
Mais pastas, mas cada teste pode ser alterado isoladamente.
