# Fontes de dados

| Sistema | Uso | API | Exportação | Status |
|---|---|---|---|---|
| SIAFI | NS, valores, processo do lançamento | a verificar | a verificar | pendente |
| SIGAD | Processos e documentos (NUP) | não há | a verificar | consulta manual |
| GESCON / Dados Abertos Administrativos | Contratos (objeto, fundamentação legal, processo principal, modalidade), aditivos, empenhos, pagamentos, garantias | **sim** – [Swagger](https://adm.senado.gov.br/adm-dadosabertos/swagger-ui/index.html) | CSV por endpoint | em uso (`gerar-consolidado-pts`); alguns contratos não aparecem |
| Portal da Transparência | Publicação de contratos e pagamentos | via API acima | [contratos.csv](https://www.senado.leg.br/transparencia/LAI/licitacoes/contratos.csv) (sem fundamentação legal) | referência |

Cada skill informa, na seção **Entradas**, qual fonte usa e se é API, exportação ou manual.

## Observações sobre a API de Dados Abertos Administrativos
- Catálogo: https://www12.senado.leg.br/dados-abertos/conjuntos?portal=Administrativo&grupo=contratacoes
- `GET /api/v1/contratacoes/contratos?numeroContains=AAAANNNN` (ex.: TCR 46/2020 → `20200046`).
  Responde **404 quando não há resultado**.
- `fundamentacao_legal` é texto livre e às vezes vazio; `processo_principal` vem só com dígitos e em mais de um formato.
- Endpoints úteis para próximas skills: `/contratos/{id}/aditivos` (R8), `/{tipo}/{id}/pagamentos`,
  `/{tipo}/{id}/garantias` (R7), `/notas_empenho`.
