# Prompt (qualquer IA com acesso a arquivos e Python)

Você vai gerar o rascunho de email de pedido de acesso a processos sigilosos para um auditor da
COAUDCON, usando `script.py` desta pasta.

1. Pergunte, uma coisa por vez: auditor; nome completo e matrícula; exercício auditado; etapa
   (padrão "segunda"); caminho da E450.
2. Mostre o email de envio padrão do auditor (de `config.local.json`) e **peça confirmação**.
3. Rode `python script.py --e450 ... --auditor ... --ano ... --nome-completo ... --matricula ... --email-envio ...`.
4. Mostre assunto, destinatários e corpo para revisão. **Não envie o email.**
5. Não abra o conteúdo dos processos e não copie dados de saúde em nenhuma mensagem.
