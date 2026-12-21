---
name: localizar-nup-notas-fiscais
description: Encontra o NUP SIGAD da nota fiscal de cada amostra de NS (R6–R8) da E450, a partir do processo de pagamento. Use no início da análise das amostras do SIS.
---

# Localizar o NUP das notas fiscais das amostras de NS

**Status:** em teste  
**Etapa do processo:** 4 (preparação): ver [mapa do processo](../../docs/01-mapa-do-processo.md)  
**Riscos:** R6–R8 (amostras de NS)  
**Execução:** misto. O SIGAD não tem API, então a tabela é obtida no navegador, por uma pessoa ou por uma IA com
navegador ([`prompt.md`](prompt.md)). O cruzamento com a E450 é feito em Python ([`script.py`](script.py)), que é
determinístico e não envia dados a ninguém.  
**Versão:** 0.1

## Objetivo
Um dos primeiros passos da auditoria das NS do SIS é achar o **NUP SIGAD de cada documento fiscal** (em regra, a
nota fiscal) da amostra. A E450 traz só o NUP do **processo de pagamento**. O NUP da nota está dentro desse processo.

## Onde está a informação
No processo de pagamento (coluna NUP da aba `Risco6`), aba **"Protocolos juntados"**:

| Fonte | Onde | O que tem |
|---|---|---|
| **1º protocolo juntado**: ofício da SEPASI de autorização de empenho e pagamento | `(ANEXO: 001)`, tabela **"Pagamento a prestadores"** (a partir da página 6, em média) | Uma linha por NF do lote: nota fiscal, emissão, valor bruto, valor pago, **IDENTIFICADOR PAGAMENTO** e recebedor |
| Relatório de pagamento (atesto da SEPASI) | Uma página por prestador ("Recebedor: …") | NF, PEG, valores, **IDENTIFICADOR PAGAMENTO**. Serve para conferir |

O **IDENTIFICADOR PAGAMENTO** (formato `00100.NNNNNN/AAAA-DD`) é o NUP de um **documento** (RELATÓRIO da SEPASI) que
tem a **nota fiscal como anexo 001**. Foi conferido no SIGAD em 17/12/2026: a pesquisa rápida pelo número devolve
"RELATÓRIO …-SEPASI" e "(ANEXO: 001) Nota Fiscal".

## Entradas
| Entrada | Fonte | Como obter |
|---|---|---|
| Amostras de NS: amostra, NS, NUP do processo de pagamento, **Documento Fiscal**, valor | E450.1.A, aba `Risco6` | arquivo local |
| Tabela "Pagamento a prestadores" de cada processo | SIGAD (sem API) | visualizador do SIGAD > menu » > "Download completo" (PDF), ou copiar o texto da tabela para um `.txt` |

## Saídas
CSV (`;`, abre no Excel) com uma linha por documento fiscal: amostra, NS, processo, avença, documento fiscal,
prestador, **NUP da NF** e situação (`encontrado`, `ambíguo`, `não encontrado`, `sem número de documento fiscal`).

## Passos
1. Para cada processo de pagamento das amostras do auditor, abrir o 1º protocolo juntado no SIGAD e baixar o PDF
   (ou copiar a tabela do anexo). Guardar em `dados/` (pasta não versionada).
2. Rodar o script:
   ```bash
   pip install openpyxl pypdf
   python script.py --e450 "E450.xlsm" --auditor "Fulano" \
     --tabela "00200.000010/2026-00=dados/processo-10.pdf" \
     --tabela "00200.000020/2026-00=dados/processo-20.pdf" \
     --saida dados/nups-nf.csv
   ```
   O prefixo `PROCESSO=` liga a tabela ao processo de pagamento. Sem ele, a tabela vale para todas as amostras.
3. Revisar as linhas `ambíguo` e `não encontrado` no SIGAD.

## Critérios e regras
- **Chave de cruzamento:** número do documento fiscal da coluna **"Documento Fiscal"** da E450 (confirmado por JV,
  21/12/2026) = coluna "Nota fiscal" da tabela. A comparação usa só os dígitos, sem zeros à esquerda.
- Quando a coluna traz vários números ("123, 456"), cada um vira uma linha. Datas são ignoradas.
- **"Via de regra NF":** pode haver outros tipos de documento fiscal (fatura, recibo). Vale a mesma regra se o
  documento constar da tabela. Caso contrário, sai como `não encontrado`.
- **Mesmo número em prestadores diferentes:** o script desempata pelo valor da NS quando bate com um dos valores
  da linha. Se não bater, marca `ambíguo` e lista os candidatos para o auditor conferir pela avença/favorecido.
- Quando o mesmo NUP aparece nas duas fontes (anexo e relatório), é contado uma só vez.
- NUP de processo (`00200.*`) ≠ NUP de documento (`00100.*`). O identificador da NF é sempre de documento.

## Exemplos
[`exemplos/`](exemplos/): tabelas **fictícias** nos dois formatos. Para testar:
```bash
python ../gerar-consolidado-pts/exemplos/gerar_e450_ficticia.py /tmp/e450.xlsx
python script.py --e450 /tmp/e450.xlsx --tabela exemplos/tabela-pagamento-ficticia.txt --saida /tmp/nups.csv
```

## Limitações e cuidados
- **Sigilo:** o processo de pagamento inteiro costuma estar classificado como "PESSOAL - DADOS DE SAÚDE". A tabela
  de pagamento traz só dados de pessoas jurídicas, mas o PDF baixado **não entra no repositório** (o `.gitignore`
  bloqueia PDF e CSV) e não deve ser enviado a IAs externas sem autorização. Ver [dados sensíveis](../../docs/04-dados-sensiveis.md).
  Outros documentos do mesmo processo têm CPF de agentes públicos (anexo SICAF "Vínculo com Serviço Público") e
  dados bancários (comprovantes de TED).
- Se o PDF vier como imagem (sem texto), o script avisa. Nesse caso, copiar a tabela para `.txt` ou usar o `prompt.md`.
- A leitura do PDF depende do layout da tabela. Sempre revisar o resultado por amostragem no SIGAD.
- O script não abre o SIGAD nem baixa nada.
