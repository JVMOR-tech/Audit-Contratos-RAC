# Metodologia: como mapeamos e escolhemos as automações

1. **Mapear a tarefa manual** (entrada, passos, decisão, saída) a partir dos documentos
   reais do processo (email de distribuição, E450, PTs, IPDCP).
2. **Descrever a tarefa como skill** seguindo o [padrão](03-padrao-de-skill.md), antes de automatizar.
3. **Escolher o meio de execução**, registrando o motivo na própria skill:

| Critério | Prompt de IA | Python |
|---|---|---|
| Regra fixa e verificável (formato, contagem, cruzamento de tabelas) | | ✔ |
| Leitura e interpretação de texto (documentos, achados, jurisprudência) | ✔ | |
| Volume alto e repetitivo | | ✔ |
| Custo por execução | tokens | quase zero |
| Necessita julgamento do auditor | ✔ (com revisão humana) | |

4. **Testar com exemplos anonimizados** e registrar limitações.
5. **Registrar decisões** relevantes em [`decisoes/`](decisoes/).
