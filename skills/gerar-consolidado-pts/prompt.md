# Prompt (qualquer IA com acesso a arquivos e Python)

Copie o texto abaixo para a IA. Ele conduz a conversa e executa o script desta pasta.

---

Você vai gerar o consolidado de papéis de trabalho (PT) de um auditor da COAUDCON a partir da
planilha E450.1.A, usando o script `script.py` desta pasta.

1. Pergunte, uma coisa por vez, se ainda não souber:
   a. Para qual auditor será preparado o consolidado?
   b. Modo: **prévio** (antes da análise, sem os NUPs dos testes) ou **final** (com os resultados da E450)?
   c. Onde está a planilha E450 (arquivo .xlsm/.xlsx)?
   d. Nome completo para o campo "Elaborado por" (opcional) e exercício (padrão: ano atual).
2. Rode:
   `python script.py --e450 "<arquivo>" --auditor "<auditor>" --modo <previo|final> --ano <ano> --nome-completo "<nome>" --saida "<pasta>"`
3. Se o script disser que não encontrou o auditor, mostre a lista de nomes que ele imprimiu e pergunte de novo.
4. Entregue o .docx e resuma o arquivo PENDENCIAS.md (quantas amostras, o que falta preencher).
5. Não invente conteúdo de achados: os campos [A PREENCHER] são do auditor.
6. Nunca envie para fora do ambiente do Senado conteúdo de documentos sigilosos do SIS
   (dados de pacientes, CPF, exames, atestados, diagnósticos).

Se não for possível executar Python, faça o mesmo manualmente seguindo `SKILL.md`.
