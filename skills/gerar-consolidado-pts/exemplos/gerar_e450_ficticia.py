#!/usr/bin/env python3
"""Gera uma E450 FICTÍCIA (mesma estrutura da real) para testar a skill sem dados reais.

Uso: python gerar_e450_ficticia.py saida.xlsx
"""
import sys
import openpyxl

ID_CT = ["Amostra", "Item amostral", "Número do Contrato - CT", "Valor Global do Contrato",
         "NUP (Número Único de Processo - SIGAD)", "Auditor Relator"]
ID_NS = ["Amostra", "Item amostral", "Nota de Sistema - NS", "Número da Avença", "Documento Fiscal",
         "Valor de lançamento linha no SIAFI", "NUP (Número Único de Processo - SIGAD)", "Auditor Relator"]
FIM = ["Procedimento Substantivo - Análise documental - Parâmetros principais - Inventário e Ementário da COAUDCON",
       "Observações complementares do auditor relativas ao processo. As ocorrências são detalhadas em papel de trabalho apartado."]
RISCOS = {
    "Risco1": ("R1 - Elaborar ETP, TR e/ou PB de modo deficiente", ID_CT, 2),
    "Risco2": ("R2 - Pesquisa de preços deficiente", ID_CT, 2),
    "Risco6": ("R6 - Realizar despesa em valor incorreto", ID_NS, 2),
    "Risco7": ("R7 - Gerenciar ou fiscalizar de modo deficiente", ID_NS, 2),
}
CTS = [(1, 10, "CT 2025/0001", 1000.0, "00200.000001/2025", "Auditora Exemplo"),
       (2, 20, "CT 2022/0002", 2500.5, "00200.000002/2025", "Auditor Teste")]
NSS = [(1, 100, "020001000012026NS000001", "CONTRATO 10/2020", "123", 350.75, "00200.000010/2026", "Auditora Exemplo"),
       (2, 200, "020001000012026NS000002", "TCR 5/2024", "456", 99.9, "00200.000020/2026", "Auditor Teste")]

wb = openpyxl.Workbook()
wb.remove(wb.active)
for aba, (titulo, ident, n_testes) in RISCOS.items():
    ws = wb.create_sheet(aba)
    c0 = 3 + len(ident)
    ws.cell(17, c0, titulo)
    for i, h in enumerate(ident):
        ws.cell(18, 3 + i, h)
    for j in range(n_testes):
        ws.cell(18, c0 + j, f"Teste de Controle {j + 1} - Atributo fictício {j + 1}.")
    ws.cell(18, c0 + n_testes, FIM[0])
    ws.cell(18, c0 + n_testes + 1, FIM[1])
    linhas = CTS if ident is ID_CT else NSS
    for k, dados in enumerate(linhas):
        r = 19 + k
        for i, v in enumerate(dados):
            ws.cell(r, 3 + i, v)
        ws.cell(r, c0, "00100.000100/2026-01")
        ws.cell(r, c0 + 1, "NA" if k == 0 else "X")
        ws.cell(r, c0 + n_testes, "OK" if k == 0 else "X")
        ws.cell(r, c0 + n_testes + 1,
                "Teste 2 não aplicável: objeto sem planilha." if k == 0
                else "Achado 1 – Pagamento realizado em atraso (IPDCP 12.9)\nObservação: documento sem data.")
wb.save(sys.argv[1] if len(sys.argv) > 1 else "e450-ficticia.xlsx")
