---
name: preencher-testes-r6-r8
description: Propõe o preenchimento dos testes de controle dos Riscos 6 a 8 da E450 para amostras de credenciamento de saúde (TCR), com o NUP de cada documento e a evidência que o sustenta. Usar depois de localizar o processo de pagamento da amostra.
---

# Preencher testes de controle R6 a R8 (credenciamentos)

**Status:** em teste  
**Etapa do processo:** 5–6  
**Riscos:** R6, R7 e R8  
**Execução:** prompt de IA com navegação assistida – os documentos estão no SIGAD, que não tem API  
**Responsável:** João Vítor  ·  **Versão:** 0.3

## Objetivo
Preencher as colunas de teste de controle das abas Risco6, Risco7 e Risco8 em uma **proposta à parte**,
que o auditor revisa antes de copiar para a E450. A skill não altera a planilha original e não avalia o
procedimento substantivo.

Vale para Termos de Credenciamento (TCR) do SIS. Contratos comuns têm outro rito e não foram mapeados aqui.

## Entradas
| Entrada | Fonte (sistema) | Como obter |
|---|---|---|
| Amostra, NS, TCR, documento fiscal e processo de pagamento | E450 (abas Risco6–Risco8) | planilha |
| NUP de cada nota fiscal | processo de pagamento no SIGAD | tabela de pagamento a prestadores, coluna "Identificador pagamento" |
| Aditivos e apostilamentos do exercício | GESCON, API de dados abertos e Portal da Transparência | tela "Aditivos" do contrato; `/contratacoes/contratos/{id}/aditivos` |
| Atestos, conformidade, ofícios, despachos e atas | SIGAD | visualizador do processo; pesquisa avançada para as atas |

## Saídas
Planilha com as mesmas letras de coluna e números de linha da E450, a evidência de cada NUP (documento,
página, data) e uma lista dos pontos que dependem do auditor.

## Passos
1. Agrupar as amostras por processo de pagamento: um processo costuma atender várias.
2. No processo de pagamento, listar os documentos juntados e localizar os atestos e o despacho de conformidade.
3. Em cada atesto, buscar o número da nota fiscal da amostra e anotar a página.
4. No despacho de conformidade, conferir item a item a lista de verificação.
5. Consultar os aditivos do exercício no GESCON e comparar com a API e o portal. Registrar a data da consulta.
6. Se houver aditivo no exercício, abrir o processo do TCR e localizar os documentos do R8.
7. Localizar a ata do Conselho citada e confirmar, no texto dela, o item que trata do credenciado.
8. Montar a proposta e a lista de pontos para decisão.

## Critérios e regras
Códigos de preenchimento: [`base/convencoes-e450.md`](../../base/convencoes-e450.md).

| Teste | O que registrar | Origem da regra |
|---|---|---|
| R6 TC1 | NUP do atesto **que inclui a nota fiscal da amostra** | decisão do auditor |
| R6 TC2 | NUP do despacho da SEACONF de conformidade dos registros de gestão, com a lista de verificação preenchida | decisão do auditor |
| R7 TC1 | `NA` se o GESCON registrar que o contrato não exige garantia | observado |
| R7 TC2 | NUP da nota fiscal com `*` e a observação "NF de referência juntada em processo SIGAD distinto". Nota sem NUP: `X`, a relatar como achado | decisão do auditor |
| R7 TC3 e TC4 | mesmo NUP do R6 TC1 | decisão do auditor |
| R7 TC5 | `NA` nos credenciamentos | decisão do auditor |
| R8, sem aditivo no exercício | `NA` em TC1–TC5 e a observação "Sem aditivos de <ano> registrados no GESCON. Consulta em <data>" | observado |
| R8 TC1 | NUP do ofício com o atesto da COPLAC/SADCON ou da análise da SADCON | proposta |
| R8 TC2 e TC3 | NUP da conferência da SAFIN e da manifestação da ADVOSF. Não localizados no processo do TCR: `X`, com a justificativa na observação | decisão do auditor |
| R8 TC4 | Prorrogação: NUP da pesquisa de preços ou, no SIS, da justificativa de razoabilidade do preço. Inclusão de procedimento: também pode exigir justificativa do preço. Demais casos: `NA` | decisão do auditor |
| R8 TC5 | NUP da **ata do Conselho de Supervisão do SIS** que deliberou | decisão do auditor |

Regras complementares:
- **Dois atestos listam a mesma nota.** Usar o "Relatório de pagamento", que traz também o NUP da nota. O
  "Relatório BENNER" só entra quando for o único a listar a nota. Escrever na observação qual foi usado e por quê.
- **Objeto do atesto:** conferir qual contrato o texto atesta. Se for um contrato de apoio, e não o credenciamento,
  manter o NUP e destacar para o auditor.
- **Título não prova conteúdo.** Um documento juntado como "ATESTO" pode ser outra coisa. Abrir e conferir.
- **Item sem marcação na lista de verificação** significa "não se aplica", segundo a legenda do despacho.
  Marcação `NÃO`, lista ausente ou lista incompleta vai para decisão do auditor.
- **Documento não encontrado em outro teste do R8:** escrever `NÃO LOCALIZADO`. Não converter em `X` nem em `NA` sem o auditor.
- **Mais de um apostilamento no exercício:** um NUP por linha na célula, com o número do apostilamento.
- **Reajuste até 100% do IPCA:** a ata pode ser uma autorização prévia e geral. O auditor aceita o NUP
  dela. Fora desse limite, procurar a deliberação específica.
- **Inclusão de procedimento sem justificativa do preço:** escrever `NÃO LOCALIZADO` no TC4 e destacar para o
  auditor. Uma proposta que só se declara favorável ao valor negociado não basta como justificativa.
- **Reajuste, correção ou novo preço de evento já contratado** não é inclusão de procedimento.
- **Apostilamento que corrige outro:** conferir se teve aprovação própria.
- **Vigência:** comparar o fim da vigência no GESCON com a data da nota, e não só com a do pagamento.
- **Ofício que diz que a minuta foi aprovada pela ADVOSF** não substitui a manifestação: o TC3 continua `X`.
  Citar o ofício no papel de trabalho.

### Como localizar a ata do Conselho no SIGAD
Pesquisa avançada com espécie "Ata", intervalo de datas da reunião e campo livre "conselho SIS". Parte das atas
não tem o Conselho como interessado; o filtro por interessado sozinho deixa registros de fora. A mesma ata pode
ter mais de um NUP.

## Exemplos
[`exemplos/proposta-ficticia.md`](exemplos/proposta-ficticia.md), com dados inventados.

## Limitações e cuidados
- Testada em uma amostra de credenciamentos do RAC 2026; a proposta ainda depende da revisão do auditor.
- **Dados sensíveis:** não abrir nem copiar anexos que listem beneficiários. Ver [dados sensíveis](../../docs/04-dados-sensiveis.md).
- SIGAD e GESCON são usados só para leitura. Não acionar botões como "Salvar" ou "Retirar protocolo".
- Processo sem acesso: pedir com a skill [`pedir-acesso-sigilosos`](../pedir-acesso-sigilosos/), sem contornar a restrição.
- Registro mascarado na pesquisa do SIGAD impede afirmar que o documento não existe. Escrever "não localizado".
