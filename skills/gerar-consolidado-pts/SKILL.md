---
name: gerar-consolidado-pts
description: Gera o consolidado de papéis de trabalho individuais (Word) de um auditor a partir da planilha E450.1.A, em modo prévio (estrutura para preencher) ou final (com os resultados dos testes).
---

# Gerar consolidado de PTs por auditor

**Status:** em teste  
**Etapa do processo:** 7 (PT individual) e 8 (entrega) — ver [mapa do processo](../../docs/01-mapa-do-processo.md)  
**Riscos:** todos (R1–R5 por contrato, R6–R8 por nota de sistema)  
**Execução:** Python (regras fixas de leitura e montagem de documento; custo zero por execução). Um prompt de IA conduz a conversa e roda o script — ver [`prompt.md`](prompt.md).  
**Versão:** 0.3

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
- **Objeto, fundamentação legal e processo principal (camada 2):** consultados na
  [API de Dados Abertos Administrativos do Senado](https://adm.senado.gov.br/adm-dadosabertos/swagger-ui/index.html)
  (`/contratacoes/contratos`, campos `objeto`, `fundamentacao_legal`, `processo_principal`), pelo número
  do instrumento da E450 (ex.: "TCR 46/2020" → número `20200046`, subespécie `TCR`). Código em
  [`senado_api.py`](senado_api.py). Se a E450 usar outra subespécie (ex.: "CONTRATO" para um TCR), aceita o
  único CT/TCR com o mesmo número e registra pendência para conferir.
- **Fundamentação legal (camada 1, fallback pela data):** se a API não achar o contrato ou não tiver o campo:
  ano ≤ 2020 → Lei 8.666/1993; ano ≥ 2024 → Lei 14.133/2021; 2021–2023 → "conferir".
  Sem número → "14.133/2021 (presumida – conferir)".
- **Formato do campo:** sempre a forma padrão `Lei nº 14.133/2021` ou `Lei nº 8.666/1993` (texto da API é
  normalizado; Lei 10.520/2002 é tratada como 8.666).
- Processo principal de amostras CT: o da E450 prevalece; divergência com a API vira pendência.
- **Pendências** registradas: objeto resumido; processo principal (amostras NS); fundamentação a conferir;
  teste `NA` sem justificativa; teste `X` sem ocorrência; risco sem resultado do substantivo.

## Como executar
```bash
pip install -r requirements.txt
python script.py --e450 "caminho/E450.xlsm" --auditor "João Vitor" --modo previo --ano 2026 \
  --nome-completo "Nome Completo" --saida "pasta/de/saida"   # acrescente --sem-api para não consultar a API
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
- O objeto vem completo da API (não resumido). Contratos ausentes da API ficam com [A PREENCHER].
- Precisa de acesso à internet (`adm.senado.gov.br`); sem rede, use `--sem-api`.
- A planilha precisa ter sido salva no Excel para ter os valores calculados; se não tiver, o script
  resolve referências simples do tipo `=Risco1!C19`.
- Títulos de achados são lidos da coluna de observações: escreva cada um em uma linha começando com
  "Achado" e cada observação começando com "Observação".
- **Dados sensíveis:** a E450 e os PTs gerados ficam fora do repositório (bloqueados pelo `.gitignore`).
  Não colar conteúdo de documentos sigilosos do SIS em prompts de IA externa.
