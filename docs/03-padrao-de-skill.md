# Padrão de skill

Cada skill é uma pasta em `skills/<nome-da-tarefa>/` com:

| Arquivo | Obrigatório | Conteúdo |
|---|---|---|
| `SKILL.md` | sim | Ficha da tarefa: cabeçalho YAML (`name`, `description`) + seções padrão |
| `prompt.md` | se usar IA | Prompt pronto para colar em qualquer modelo de IA |
| `script.py` | se usar Python | Script com entrada e saída por arquivo |
| `exemplos/` | recomendado | Entradas e saídas de exemplo, **sempre anonimizadas** |
| `CHANGELOG.md` | recomendado | Histórico de alterações da skill |

O cabeçalho YAML segue o formato aberto de "Agent Skills" (lido por várias
ferramentas), mas o arquivo é Markdown comum e pode ser usado por qualquer IA
ou pessoa.

Use [`skills/_modelo/SKILL.md`](../skills/_modelo/SKILL.md) como ponto de partida.

## Regras
- Nome da pasta: verbo + objeto, minúsculas, com hífen (ex.: `validar-preenchimento-e450`).
- A skill referencia `base/` em vez de copiar conteúdo comum.
- Toda skill declara de onde vêm os dados (ver [fontes de dados](05-fontes-de-dados.md)).
