#!/usr/bin/env python3
"""
Localiza o NUP SIGAD de cada nota fiscal das amostras de NS (R6–R8) da E450.1.A, a partir da
tabela "Pagamento a prestadores" do processo de pagamento.

Onde está a tabela: no processo de pagamento (coluna NUP da E450), 1º protocolo juntado
(ofício da SEPASI de autorização de empenho e pagamento), "(ANEXO: 001)", coluna
"IDENTIFICADOR PAGAMENTO". O mesmo identificador aparece no "Relatório de pagamento"
(atesto), uma página por prestador; esse formato também é aceito.

Uso:
    python script.py --e450 "E450.xlsm" --auditor "Fulano" \
        --tabela "00200.000010/2026-00=dados/oficio-anexo.pdf" \
        --tabela "00200.000020/2026-00=dados/relatorio.txt" \
        --saida dados/nups-nf.csv

    --tabela aceita PDF com texto (exportado do visualizador do SIGAD) ou .txt com o texto
    copiado da tabela. O prefixo "PROCESSO=" é opcional: sem ele, a tabela vale para
    qualquer processo (útil quando há um único processo).

Saída: CSV (separador ";", abre no Excel) com amostra, NS, processo de pagamento, documento
fiscal, prestador, NUP da nota e situação (encontrado / ambíguo / não encontrado).

Dependências: openpyxl; pypdf (só para ler PDF)
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

import openpyxl

LINHA_CABECALHO = 18
LINHAS = range(19, 80)
ABA_NS = "Risco6"                     # aba-base das amostras de NS
RE_NUP_DOC = re.compile(r"\b\d{5}\.\d{6}/\d{4}-\d{2}\b")
RE_DATA = re.compile(r"\b\d{2}/\d{2}/\d{4}\b")
RE_VALOR = re.compile(r"\d{1,3}(?:\.\d{3})*,\d{2}")


def norm(t) -> str:
    t = unicodedata.normalize("NFKD", "" if t is None else str(t))
    return " ".join("".join(c for c in t if not unicodedata.combining(c)).lower().split())


def num_doc(t: str) -> str:
    """Normaliza o número de um documento fiscal para comparação (só dígitos, sem zeros à esquerda)."""
    d = re.sub(r"\D", "", t)
    return d.lstrip("0") or d


def valor(t: str) -> float | None:
    try:
        return float(t.replace(".", "").replace(",", "."))
    except (AttributeError, ValueError):
        return None


@dataclass
class LinhaPagamento:
    nf: str
    nup: str
    prestador: str
    valores: list[float] = field(default_factory=list)
    processo: str = ""            # processo de pagamento a que a tabela pertence ("" = qualquer)
    origem: str = ""


# ---------------------------------------------------------------- leitura das tabelas
def texto_de(arquivo: Path) -> str:
    if arquivo.suffix.lower() == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError:
            sys.exit("Instale o pypdf para ler PDF: pip install pypdf")
        texto = "\n".join(p.extract_text() or "" for p in PdfReader(str(arquivo)).pages)
        if not texto.strip():
            sys.exit(f"{arquivo}: PDF sem texto (imagem). Copie a tabela para um .txt ou use o prompt.md.")
        return texto
    return arquivo.read_text(encoding="utf-8", errors="replace")


def ler_tabela(texto: str, processo: str, origem: str) -> list[LinhaPagamento]:
    """Extrai (NF, NUP, prestador, valores) de cada linha que contém um identificador de documento.

    Formato 1 (anexo do ofício):  NF  emissão  R$ bruto  R$ pago  IDENTIFICADOR  RECEBEDOR
    Formato 2 (relatório de pagamento): linha "Recebedor: X" seguida de linhas
                                        NF  PEG  data  R$ informado  R$ glosado  data  ...  IDENTIFICADOR
    """
    linhas, recebedor = [], ""
    for bruta in texto.splitlines():
        l = " ".join(bruta.split())
        m_rec = re.search(r"recebedor:\s*(.+?)(?:\s+data de pagamento.*)?$", l, re.I)
        if m_rec:
            recebedor = m_rec.group(1).strip()
            continue
        m = RE_NUP_DOC.search(l)
        if not m:
            continue
        antes, depois = l[: m.start()].strip(), l[m.end():].strip()
        tokens = antes.split()
        if not tokens or not re.search(r"\d", tokens[0]):
            continue
        prestador = depois if re.search(r"[A-Za-zÀ-ú]{3}", depois) and not re.fullmatch(r"[A-Z]+", depois or "x") else ""
        linhas.append(LinhaPagamento(
            nf=tokens[0], nup=m.group(0), prestador=prestador or recebedor,
            valores=[v for v in (valor(x) for x in RE_VALOR.findall(antes)) if v is not None],
            processo=processo, origem=origem))
    return linhas


# ---------------------------------------------------------------- E450
def amostras_ns(e450: Path, auditor: str | None) -> list[dict]:
    wb = openpyxl.load_workbook(e450, data_only=True)
    if ABA_NS not in wb.sheetnames:
        sys.exit(f"Aba {ABA_NS} não encontrada na E450.")
    ws = wb[ABA_NS]
    cols = {norm(c.value): c.column for c in ws[LINHA_CABECALHO] if c.value}
    col = lambda p: next((c for n, c in cols.items() if n.startswith(p)), None)
    c = {k: col(p) for k, p in {
        "amostra": "amostra", "auditor": "auditor relator", "nup": "nup", "ns": "nota de sistema",
        "avenca": "numero da avenca", "doc": "documento fiscal", "valor": "valor de lancamento"}.items()}
    if not c["doc"]:
        sys.exit('Coluna "Documento Fiscal" não encontrada na aba Risco6.')
    v = lambda r, k: ws.cell(r, c[k]).value if c[k] else None
    saida = []
    for r in LINHAS:
        if v(r, "amostra") is None:
            continue
        if auditor and norm(auditor) not in norm(v(r, "auditor")):
            continue
        saida.append({
            "amostra": int(float(v(r, "amostra"))), "ns": str(v(r, "ns") or "").strip(),
            "processo": str(v(r, "nup") or "").strip(), "avenca": str(v(r, "avenca") or "").strip(),
            "doc_fiscal": str(v(r, "doc") or "").strip(),
            "valor": v(r, "valor") if isinstance(v(r, "valor"), (int, float)) else valor(str(v(r, "valor") or "")),
        })
    return saida


def numeros_do_documento(doc: str) -> list[str]:
    """'NF 123 e outras' -> ['123']; '123, 456' -> ['123', '456']. Ignora datas e anos soltos."""
    doc = RE_DATA.sub(" ", doc)
    doc = re.sub(r"(?<=\d)\.(?=\d{3}\b)", "", doc)      # 1.234 -> 1234
    return re.findall(r"\d+", doc)


def mesmo_processo(a: str, b: str) -> bool:
    if not a or not b:
        return True
    return re.sub(r"\D", "", a)[:15] == re.sub(r"\D", "", b)[:15]


# ---------------------------------------------------------------- cruzamento
def cruzar(amostras: list[dict], tabela: list[LinhaPagamento]) -> list[dict]:
    resultado = []
    for a in amostras:
        numeros = numeros_do_documento(a["doc_fiscal"])
        if not numeros:
            resultado.append({**a, "nf": "", "prestador": "", "nup_nf": "",
                              "situacao": "sem número de documento fiscal na E450", "obs": ""})
            continue
        for n in numeros:
            cand = [t for t in tabela if num_doc(t.nf) == num_doc(n) and mesmo_processo(t.processo, a["processo"])]
            # o mesmo NUP pode aparecer em duas tabelas (anexo do ofício e relatório): deduplicar
            unicos = {t.nup: t for t in cand}
            cand = list(unicos.values())
            obs = ""
            if len(cand) > 1 and a.get("valor"):
                pelo_valor = [t for t in cand if any(abs(x - a["valor"]) < 0.01 for x in t.valores)]
                if len(pelo_valor) == 1:
                    cand, obs = pelo_valor, "desempatado pelo valor da NS"
            if len(cand) == 1:
                t = cand[0]
                resultado.append({**a, "nf": n, "prestador": t.prestador, "nup_nf": t.nup,
                                  "situacao": "encontrado", "obs": obs})
            elif cand:
                resultado.append({**a, "nf": n, "prestador": " | ".join(t.prestador for t in cand),
                                  "nup_nf": " | ".join(t.nup for t in cand),
                                  "situacao": "ambíguo (mesmo nº de NF em mais de um prestador)",
                                  "obs": "conferir o prestador pela avença/favorecido da NS"})
            else:
                resultado.append({**a, "nf": n, "prestador": "", "nup_nf": "",
                                  "situacao": "não encontrado", "obs": "conferir a tabela do processo"})
    return resultado


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--e450", required=True)
    ap.add_argument("--auditor", help="Filtrar pelo 'Auditor Relator' (parcial aceito)")
    ap.add_argument("--tabela", action="append", required=True, metavar="[PROCESSO=]ARQUIVO")
    ap.add_argument("--amostras", help="Restringir a estas amostras (ex.: 35,36,49)")
    ap.add_argument("--saida", default="nups-notas-fiscais.csv")
    a = ap.parse_args(argv)

    tabela: list[LinhaPagamento] = []
    for item in a.tabela:
        processo, _, arq = item.rpartition("=")
        linhas = ler_tabela(texto_de(Path(arq)), processo.strip(), Path(arq).name)
        print(f"{Path(arq).name}: {len(linhas)} linhas com identificador")
        tabela += linhas

    amostras = amostras_ns(Path(a.e450), a.auditor)
    if a.amostras:
        quero = {int(x) for x in a.amostras.split(",")}
        amostras = [x for x in amostras if x["amostra"] in quero]
    if not amostras:
        print("Nenhuma amostra de NS encontrada com esses filtros.", file=sys.stderr)
        return 1

    res = cruzar(amostras, tabela)
    campos = ["amostra", "ns", "processo", "avenca", "doc_fiscal", "nf", "prestador", "nup_nf", "situacao", "obs"]
    with open(a.saida, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=campos, delimiter=";", extrasaction="ignore")
        w.writeheader()
        w.writerows(res)
    for r in res:
        print(f"Amostra {r['amostra']:>3}  NF {r['nf'] or '-':>8}  {r['nup_nf'] or '-':<24}  {r['situacao']}")
    print(f"\nSalvo em {a.saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
