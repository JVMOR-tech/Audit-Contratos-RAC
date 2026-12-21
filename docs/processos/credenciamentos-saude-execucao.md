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

## Composição do processo de pagamento (observada em 17/12/2026)
Um processo de pagamento do SIS (`00200.*`, classificação SF.65.04.03, acesso "PESSOAL - DADOS DE SAÚDE")
reúne, por anexação, nesta ordem:

| # | Documento | Origem | Conteúdo relevante |
|---|---|---|---|
| 1 | Ofício de autorização de empenho e pagamento (com anexo) | SEPASI | Anexo "Pagamento a prestadores": **NF → IDENTIFICADOR PAGAMENTO (NUP da NF)**, valores, glosa |
| 2 | Relatório de pagamento (atesto) | SEPASI | Por prestador: NF, PEG, valor informado/glosado, identificador |
| 3 | Relatório BENNER (atestes) | SEPASI | Por prestador: PEG, NF, valor, servidor que liberou |
| 4 | Certidões | SEPASI | SICAF e regularidade; anexo "Vínculo com Serviço Público" tem **CPF de agentes públicos** |
| 5 | Nota de empenho | SAFIN | Lista de NE por prestador/TCR |
| 6 | Documentos hábeis (SIAFI) | SAFIN | NP por favorecido, TCR, NF, empenho |
| 7 | Despacho de conformidade de registros de gestão | SEACONF | Checklist (R6 TC2) |
| 8 | Comprovantes de pagamento (TED) | SEPASI | **Dados bancários** |

- O **NUP da nota fiscal** (`00100.*`) é o "IDENTIFICADOR PAGAMENTO": um RELATÓRIO da SEPASI com a NF como
  anexo 001. Ver a skill [`localizar-nup-notas-fiscais`](../../skills/localizar-nup-notas-fiscais/).
- Na amostra observada, nenhum dos 8 documentos trazia dados de saúde de beneficiários, embora o processo
  inteiro esteja classificado como "dados de saúde" (reforça o achado de sigilo excessivo).

## Particularidades que afetam os testes
| Tema | Efeito na auditoria |
|---|---|
| **Sigilo sobre processos inteiros** | O Senado tem classificado como sigiloso o processo de pagamento **inteiro**, e não só os documentos com dados pessoais de saúde. Isso exige pedido formal de acesso (skill [`pedir-acesso-sigilosos`](../../skills/pedir-acesso-sigilosos/)) e reduz a transparência de informações que poderiam ser públicas. **Já foi apontado como achado em auditorias anteriores** – reutilizar a redação (pendente: obter o modelo). |
| Dados pessoais de saúde | Não copiar, salvar ou enviar a IAs externas; consultar direto no SIGAD. Ver [dados sensíveis](../04-dados-sensiveis.md). |
| Relatórios de auditoria médica com informação genérica de glosa | Achado recorrente em 2025 (atesto com informações insuficientes – R6/R7). |
| Acréscimo de procedimentos sem pesquisa/justificativa de preços | Observação recorrente em 2025 (R8), em monitoramento; não apontada como achado por ora. |
| Documentos sem assinatura do responsável | Achado em 2025 (IPDCP 15.5). |
| Publicação no Portal da Transparência | Achados em 2025 sobre não disponibilização de contratos e pagamentos. |

## Perguntas em aberto
- A composição acima vale para todos os processos de pagamento do SIS? **(a confirmar em outras amostras)**
- Onde estão o ateste do fiscal (R6 TC1) e a conformidade da CONTAB/SAFIN (R6 TC2) nesse rito?
- R7 TC1 (garantia) e TC5 (DGBM) costumam ser NA para credenciamentos? Com qual justificativa padrão?
- R8: como localizar os apostilamentos do exercício (GESCON / API de aditivos)?
