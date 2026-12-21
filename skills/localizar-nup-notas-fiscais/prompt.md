# Prompt: localizar o NUP das notas fiscais no SIGAD (IA com navegador)

> Use com uma IA que controle um navegador **já logado na intranet do Senado**. A IA só lê páginas e baixa o PDF
> indicado. Ela não altera nada no SIGAD. Não use com IAs que enviem o conteúdo a serviços sem autorização do Senado.

---

Você vai me ajudar a localizar o NUP SIGAD das notas fiscais de amostras de auditoria.

**Entrada:** uma lista de amostras com: número da amostra, NUP do processo de pagamento (`00200.*`) e número do
documento fiscal (coluna "Documento Fiscal" da E450).

**Para cada processo de pagamento:**
1. Abra o processo no SIGAD e vá à aba **"Protocolos juntados"**. Não clique em "RETIRAR PROTOCOLO" nem em
   nenhum botão que altere o processo.
2. Abra o visualizador do **1º protocolo juntado** (ofício da SEPASI de autorização de empenho e pagamento).
3. No `(ANEXO: 001)`, localize a tabela **"Pagamento a prestadores"**: colunas Nota fiscal, Emissão, Valor bruto,
   Valor pago, **Identificador pagamento**, Recebedor.
4. Para cada documento fiscal da amostra, ache a linha com o mesmo número e anote o **Identificador pagamento**.
   - Se houver mais de uma linha com o mesmo número, use o valor da NS para desempatar. Se ainda houver dúvida,
     liste todos os candidatos.
   - Se não achar, procure no "Relatório de pagamento" (atesto da SEPASI), página do prestador.
5. Opcional: confira um dos identificadores na pesquisa rápida do SIGAD. Ele deve mostrar um "RELATÓRIO …-SEPASI"
   com "(ANEXO: 001) Nota Fiscal".

**Saída:** tabela com amostra | documento fiscal | prestador | NUP da NF | situação (encontrado / ambíguo /
não encontrado) | observação.

**Cuidados:** não copie CPF, nomes de pacientes, diagnósticos nem dados bancários. Se encontrar dados de saúde
de beneficiários, pare e avise.
