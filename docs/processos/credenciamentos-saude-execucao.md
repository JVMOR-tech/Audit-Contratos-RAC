# Credenciamentos de saúde (SIS) – execução e pagamento (R6–R8)

> Mapeamento em construção, a partir da execução do RAC 2026 (2ª etapa) e do PT consolidado de 2025.
> Itens marcados **(a confirmar)** ainda dependem de validação do auditor.

## Contexto
- Instrumento: **Termo de Credenciamento (TCR)** com clínicas, hospitais e profissionais que atendem
  os beneficiários do Sistema Integrado de Saúde (SIS).
- **Nem todo TCR é de saúde:** dos 367 TCRs publicados (dez/2026), 3 são credenciamentos de companhias
  aéreas para passagens. Identificar credenciamentos do SIS pelo **objeto** (API de dados abertos), não pela sigla.
- Muitos TCRs ainda são regidos pela **Lei 8.666/1993** (assinados até 2022); os novos, pela 14.133/2021.
- Na amostra de NS (R6–R8), um único **processo de pagamento** costuma reunir várias NS e vários
  credenciados (ex.: 14 NS em 9 processos na amostra do RAC 2026).
- A fase de execução e pagamento segue **rito próprio**, diferente dos demais contratos de serviço.

## Rito observado (a confirmar)
1. Atendimento ao beneficiário pelo credenciado.
2. Faturamento pelo credenciado (contas médicas, notas fiscais – em geral "NF e outras" na E450).
3. **Auditoria médica** por empresa contratada: confere procedimentos e aplica **glosas**; o relatório
   funciona como ateste da despesa.
4. Autorização de pagamento / liquidação e registro no SIAFI (NS).
5. Alterações do credenciamento (inclusão de procedimentos, reajustes) por **apostilamento** – objeto do R8.

## Particularidades que afetam os testes
| Tema | Efeito na auditoria |
|---|---|
| **Sigilo sobre processos inteiros** | O Senado tem classificado como sigiloso o processo de pagamento **inteiro**, e não só os documentos com dados pessoais de saúde. Isso exige pedido formal de acesso (skill [`pedir-acesso-sigilosos`](../../skills/pedir-acesso-sigilosos/)) e reduz a transparência de informações que poderiam ser públicas. **Já foi apontado como achado em auditorias anteriores** – reutilizar a redação (pendente: obter o modelo). |
| Dados pessoais de saúde | Não copiar, salvar ou enviar a IAs externas; consultar direto no SIGAD. Ver [dados sensíveis](../04-dados-sensiveis.md). |
| Relatórios de auditoria médica com informação genérica de glosa | Achado recorrente em 2025 (atesto com informações insuficientes – R6/R7). |
| Acréscimo de procedimentos sem pesquisa/justificativa de preços | Observação recorrente em 2025 (R8), em monitoramento; não apontada como achado por ora. |
| Documentos sem assinatura do responsável | Achado em 2025 (IPDCP 15.5). |
| Publicação no Portal da Transparência | Achados em 2025 sobre não disponibilização de contratos e pagamentos. |

## Onde estão as evidências (observado no RAC 2026)
| Evidência | Onde encontrar |
|---|---|
| Autorização de pagamento e NUP das notas | Primeiro ofício do processo de pagamento e seu anexo com a tabela de prestadores |
| Atesto da despesa (R6 TC1, R7 TC3 e TC4) | Dois relatórios no processo de pagamento: "Relatório de pagamento" (com o NUP das notas) e "Relatório BENNER" (sem o NUP) |
| Conformidade (R6 TC2) | Despacho da SEACONF com lista de verificação de 12 itens |
| Garantia (R7 TC1) | Campo "Exige garantia?" do contrato no GESCON; item próprio na lista da SEACONF |
| Apostilamentos (R8) | Botão "Aditivos" do contrato no GESCON, com o NUP do termo; API e portal para comparação |
| Instrução do apostilamento (R8) | Processo do TCR: ofício da área do SIS com atesto da COPLAC/SADCON, despacho da DGER e termo |
| Deliberação (R8 TC5) | Ata do Conselho de Supervisão do SIS, em NUP próprio, em geral fora do processo do TCR |

TCRs antigos só aparecem na API com o filtro de situação `ENCERRADO`, mesmo com pagamentos no exercício.

## Perguntas em aberto
- R7 TC5 (DGBM): `NA` vale para todo credenciamento? Com qual justificativa padrão?
- R8 TC2 e TC3: existe conferência da SAFIN e parecer da ADVOSF por apostilamento, ou só a aprovação da minuta padrão?
- R8 TC4: apostilamento sem prorrogação é sempre `NA`?
