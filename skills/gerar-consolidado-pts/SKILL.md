---
name: gerar-consolidado-pts
description: Gera o consolidado de papéis de trabalho individuais (Word) de um auditor a partir da planilha E450.1.A, em modo prévio (estrutura para preencher) ou final (com os resultados dos testes).
---

# Gerar consolidado de PTs por auditor

**Status:** em teste  
**Etapa do processo:** 7 (PT individual) e 8 (entrega) — ver [mapa do processo](../../docs/01-mapa-do-processo.md)  
**Riscos:** todos (R1–R5 por contrato, R6–R8 por nota de sistema)  
**Execução:** Python (regras fixas de leitura e montagem de documento; custo zero por execução). Um prompt de IA conduz a conversa e roda o script — ver [`prompt.md`](prompt.md).  
**Versão:** 0.1

## Objetivo
Evitar montar à mão um PT por amostra. A skill lê a E450, filtra as amostras do
auditor escolhido e gera **um único Word** com um PT por amostra, no modelo oficial
da COAUDCON, mais uma lista de pendências.

## Entradas
| Entrada | Fonte | Como obter |
|---|---|---|
| Nome do auditor | usuário | perguntar; aceita nome parcial ("joao" encontra "João Vitor") |
| Planilha E450.1.A (.xlsm/.xlsx) | distribuição do coordenador | arquivo local (não versionar) |
| Modo: `previo` ou `final` | usuário | prévio = antes da análise; final = após preencher a E450 |
| Exercício (ano) | usuário | padrão: ano corrente |
| Nome completo para "Elaborado por" | usuário | opcional |

As amostras do auditor vêm da coluna **Auditor Relator** da E450 (fonte oficial),
nas abas `Risco1` (contratos) e `Risco6` (notas de sistema).

## Saídas
- `AAAA-MM CONSOLIDADO - PAPEL DE TRABALHO INDIVIDUAL <AUDITOR>[ (PREVIO)].docx`
- `... - PENDENCIAS.md`: checklist por amostra do que falta preencher ou conferir.

Campos não preenchidos aparecem como **[A PREENCHER]**, destacados em amarelo.

## Passos
1. Perguntar o auditor, o modo e o caminho da E450.
2. Ler as abas de risco; identificar colunas pelo **nome do cabeçalho** (linha 18), não pela letra.
3. Para cada amostra do auditor (ordenadas por tipo e número):
   - **Cabeçalho:** amostra, CT ou avença/NS, valor, NUP, fundamentação legal, ação/ano, elaborado por/data.
   - **Quadro de testes:** todos os testes de controle e o procedimento substantivo de cada risco
     do grupo. Prévio: coluna de resultado em branco. Final: NUP / X / NA e OK / X / NA da E450.
   - **Análise (final):** sem achados e com todos os substantivos preenchidos → "Não foram constatadas
     inconformidades relevantes na presente análise."; com "Achado…" na coluna de observações ou
     substantivo "X" → esqueleto de ACHADO (condição, critério, causas, consequências, encaminhamento).
   - **Observações (final):** linhas iniciadas por "Observação"/"OBS" na coluna de observações.
   - **Processos acessórios (final):** NUPs citados nos testes, sem repetir os processos principal e de pagamento.
4. Gerar o Word a partir de [`modelo/modelo-pt-individual.docx`](modelo/) e a lista de pendências.

## Critérios e regras
- Convenções de preenchimento: [`base/convencoes-e450.md`](../../base/convencoes-e450.md).
- **Fundamentação legal (camada 1, pela data do instrumento):** ano ≤ 2020 → Lei 8.666/1993;
  ano ≥ 2024 → Lei 14.133/2021; 2021–2023 → "conferir" (período em que as duas leis conviviam).
  Sem número → "14.133/2021 (presumida – conferir)". Camadas futuras: dados abertos e Portal da
  Transparência do Senado.
- **Pendências** registradas: objeto resumido; processo principal (amostras NS); fundamentação a conferir;
  teste `NA` sem justificativa; teste `X` sem ocorrência; risco sem resultado do substantivo.

## Como executar
```bash
pip install -r requirements.txt
python script.py --e450 "caminho/E450.xlsm" --auditor "João Vitor" --modo previo --ano 2026 \
  --nome-completo "Nome Completo" --saida "pasta/de/saida"
```
Teste sem dados reais:
```bash
python exemplos/gerar_e450_ficticia.py /tmp/e450-ficticia.xlsx
python script.py --e450 /tmp/e450-ficticia.xlsx --auditor teste --modo final --saida /tmp
```

## Configuração
Se a E450 mudar (linhas, abas, nomes de colunas), ajuste só o bloco **Configuração** no topo de
`script.py` (`LINHA_CABECALHO`, `GRUPOS`, prefixos `COL_*`).

## Limitações e cuidados
- Não preenche objeto resumido nem processo principal das NS (ainda sem fonte automatizada).
- A planilha precisa ter sido salva no Excel para ter os valores calculados; se não tiver, o script
  resolve referências simples do tipo `=Risco1!C19`.
- Títulos de achados são lidos da coluna de observações: escreva cada um em uma linha começando com
  "Achado" e cada observação começando com "Observação".
- **Dados sensíveis:** a E450 e os PTs gerados ficam fora do repositório (bloqueados pelo `.gitignore`).
  Não colar conteúdo de documentos sigilosos do SIS em prompts de IA externa.
