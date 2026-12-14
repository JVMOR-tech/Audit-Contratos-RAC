---
name: pedir-acesso-sigilosos
description: Gera o rascunho de email pedindo acesso, via SIGAD Suporte, aos processos sigilosos das amostras de um auditor na E450.1.A.
---

# Pedir acesso a processos sigilosos

**Status:** em teste  
**Etapa do processo:** 4 (preparação) — ver [mapa do processo](../../docs/01-mapa-do-processo.md)  
**Riscos:** todos  
**Execução:** Python (montagem determinística do texto); um prompt de IA conduz as perguntas — ver [`prompt.md`](prompt.md).  
**Versão:** 0.4

## Objetivo
O pedido de acesso a processos sigilosos é uma **etapa do processo de auditoria** (etapa 4.1 do
[mapa](../../docs/01-mapa-do-processo.md#41-pedido-de-acesso-a-processos-sigilosos)). É sempre dirigido ao
**Gabinete da Auditoria**, que intermedeia o pedido junto ao SIGAD Suporte. A skill monta esse email sem
digitação manual de NUPs.

## Entradas
| Entrada | Fonte | Como obter |
|---|---|---|
| Auditor, nome completo, matrícula | auditor | perguntar |
| Email de envio | `config.local.json` (padrão) | **sempre pedir confirmação ao auditor** |
| Exercício auditado e etapa | usuário | perguntar (etapa padrão: segunda) |
| Planilha E450.1.A | arquivo local | coluna NUP das abas `Risco1` (CT) e `Risco6` (NS) |
| Destinatário, cópia, natureza do sigilo | `config.local.json` | ver `config.exemplo.json` |

## Saídas
- `.eml` com cabeçalho `X-Unsent: 1` (abre no Outlook como rascunho para revisar e enviar);
- `.txt` com o mesmo texto e a correspondência amostra → NUP.

## Regras
- **Destinatário:** sempre o Gabinete da Auditoria (endereço em `config.local.json`).
- **Quem recebe acesso:** o auditor executor **e sempre o coordenador e/ou o chefe imediato** (nomes e
  matrículas em `acesso_adicional` no `config.local.json`).
- **Prazo do acesso:** até 31/12 do exercício seguinte ao auditado (ex.: exercício 2026 → 31/12/2027).
- NUPs listados uma única vez, na ordem das amostras (várias NS podem estar no mesmo processo de pagamento).
- Para NS, o NUP é o do processo do lançamento no SIAFI (processo de pagamento); para CT, o da contratação.
- Natureza padrão: "GRAU DE SIGILO PESSOAL - DADOS DE SAÚDE" (convênios/credenciamentos do SIS).
- **Fecho:** "Respeitosamente," (o Gabinete é hierarquicamente superior ao remetente); configurável em `fecho`.
- **Assinatura por auditor:** em `config.local.json`, cada auditor pode ter `email`, `assinatura` (lista de
  linhas, aceita `<b>`) e `logo` (imagem embutida no email). Sem assinatura configurada, usa nome + COAUDCON + email.
- O email é gerado em **HTML** (com versão em texto) e **não é enviado** pela skill: o auditor revisa e envia.

## Como executar
```bash
pip install openpyxl
cp config.exemplo.json config.local.json   # preencher endereços reais (arquivo não versionado)
python script.py --e450 "E450.xlsm" --auditor "Fulano" --ano 2026 \
  --nome-completo "Fulano de Tal" --matricula 000000 --email-envio fulano@exemplo.leg.br --saida saida/
```
Opções: `--acesso-ate DD/MM/AAAA`, `--etapa primeira`, `--amostras 35,36,49`.

## Limitações e cuidados
- Pede acesso ao **processo inteiro**. Em 2025 o pedido listava NUPs de documentos (PEG/NF, `00100.*`),
  que não constam da E450; se o SIGAD exigir documento a documento, levantar esses NUPs manualmente.
- Endereços e matrícula ficam fora do repositório (`config.local.json` e argumentos).
- Não abre nem lê o conteúdo dos processos.
