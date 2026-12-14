#!/usr/bin/env python3
"""
Gera o CONSOLIDADO de papéis de trabalho (PT) individuais de um auditor,
a partir da planilha E450.1.A e do modelo Word de PT.

Uso:
    python script.py --e450 "E450.xlsm" --auditor "João Vitor" --modo previo
    python script.py --e450 "E450.xlsm" --auditor "João Vitor" --modo final

Modos:
    previo  -> cabeçalho preenchido + quadro de testes em branco (checklist)
    final   -> cabeçalho + resultados dos testes da E450 + esqueleto de achados

Saídas (na pasta --saida):
    <AAAA-MM> CONSOLIDADO - PAPEL DE TRABALHO INDIVIDUAL <AUDITOR>.docx
    <mesmo nome> - PENDENCIAS.md

Dependências: openpyxl, python-docx
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

import openpyxl
from docx import Document
from docx.enum.text import WD_BREAK, WD_COLOR_INDEX
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import senado_api  # noqa: E402

AQUI = Path(__file__).resolve().parent
MODELO_PADRAO = AQUI / "modelo" / "modelo-pt-individual.docx"
A_PREENCHER = "[A PREENCHER]"

# ---------------------------------------------------------------------------
# Configuração (editar aqui se a planilha E450 mudar)
# ---------------------------------------------------------------------------
LINHA_CABECALHO = 18          # linha com os nomes das colunas nas abas de risco
PRIMEIRA_LINHA_DADOS = 19
ULTIMA_LINHA_DADOS = 79

GRUPOS = {
    # tipo de amostra -> abas de risco (a primeira é a "aba-base" com os dados da amostra)
    "CT": ["Risco1", "Risco2", "Risco3", "Risco4", "Risco5"],
    "NS": ["Risco6", "Risco7", "Risco8"],
}

# nomes das colunas de identificação (comparação sem acento/caixa, por prefixo)
COL_AMOSTRA = "amostra"
COL_ITEM = "item amostral"
COL_AUDITOR = "auditor relator"
COL_NUP = "nup"
COL_CT = "numero do contrato"
COL_VALOR_CT = "valor global"
COL_NS = "nota de sistema"
COL_AVENCA = "numero da avenca"
COL_DOC_FISCAL = "documento fiscal"
COL_VALOR_NS = "valor de lancamento"
COL_TESTE = "teste de controle"
COL_SUBST = "procedimento substantivo"
COL_OBS = "observacoes complementares"

# Lei 14.133 publicada em 01/04/2021; Lei 8.666 revogada em 30/12/2023.
ANO_INICIO_14133 = 2021
ANO_FIM_8666 = 2023


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def normalizar(txt) -> str:
    txt = "" if txt is None else str(txt)
    txt = unicodedata.normalize("NFKD", txt)
    txt = "".join(c for c in txt if not unicodedata.combining(c))
    return " ".join(txt.lower().split())


def texto(v) -> str:
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return " ".join(str(v).split())


def moeda(v) -> str:
    try:
        n = float(v)
    except (TypeError, ValueError):
        return texto(v)
    s = f"{n:,.2f}"
    return "R$ " + s.replace(",", "X").replace(".", ",").replace("X", ".")


# ---------------------------------------------------------------------------
# Leitura da E450
# ---------------------------------------------------------------------------
@dataclass
class Teste:
    risco: str
    nome: str
    valor: str


@dataclass
class ResultadoRisco:
    risco: str
    titulo: str
    testes: list[Teste] = field(default_factory=list)
    substantivo: str = ""
    observacoes: str = ""


@dataclass
class Amostra:
    tipo: str            # CT ou NS
    numero: int
    item: str
    auditor: str
    dados: dict          # campos de identificação
    riscos: list[ResultadoRisco] = field(default_factory=list)


class LeitorE450:
    def __init__(self, caminho: Path):
        self.wb_val = openpyxl.load_workbook(caminho, data_only=True)
        self.wb_form = openpyxl.load_workbook(caminho, data_only=False)

    def valor(self, aba: str, linha: int, col: int):
        """Valor calculado; se a planilha não tiver cache, resolve '=AbaX!C19'."""
        v = self.wb_val[aba].cell(linha, col).value
        if v is not None:
            return v
        f = self.wb_form[aba].cell(linha, col).value
        if isinstance(f, str):
            m = re.fullmatch(r"=\s*'?([^'!]+)'?!\$?([A-Z]+)\$?(\d+)", f.strip())
            if m:
                ws = self.wb_form[m.group(1)]
                ref = ws[m.group(2) + m.group(3)]
                return self.valor(m.group(1), ref.row, ref.column)
            if f.startswith("="):
                return None
        return f

    def colunas(self, aba: str) -> dict[int, str]:
        ws = self.wb_form[aba]
        return {c.column: texto(c.value) for c in ws[LINHA_CABECALHO] if c.value not in (None, "")}

    @staticmethod
    def achar(cols: dict[int, str], prefixo: str) -> int | None:
        for c, nome in cols.items():
            if normalizar(nome).startswith(prefixo) or prefixo in normalizar(nome)[:40]:
                return c
        return None

    def titulo_risco(self, aba: str) -> str:
        ws = self.wb_form[aba]
        for row in ws.iter_rows(min_row=16, max_row=17):
            for c in row:
                if isinstance(c.value, str) and re.match(r"\s*R\d", c.value):
                    return texto(c.value)
        return aba

    def amostras(self) -> list[Amostra]:
        resultado: list[Amostra] = []
        for tipo, abas_cfg in GRUPOS.items():
            abas = [a for a in abas_cfg if a in self.wb_form.sheetnames]
            faltando = [a for a in abas_cfg if a not in abas]
            if faltando:
                print(f"Aviso: abas ausentes na planilha, ignoradas: {', '.join(faltando)}", file=sys.stderr)
            if not abas:
                continue
            base = abas[0]
            cols = self.colunas(base)
            c_amostra = self.achar(cols, COL_AMOSTRA)
            c_aud = self.achar(cols, COL_AUDITOR)
            ident = {
                "item": self.achar(cols, COL_ITEM),
                "nup": self.achar(cols, COL_NUP),
                "ct": self.achar(cols, COL_CT),
                "valor_ct": self.achar(cols, COL_VALOR_CT),
                "ns": self.achar(cols, COL_NS),
                "avenca": self.achar(cols, COL_AVENCA),
                "doc_fiscal": self.achar(cols, COL_DOC_FISCAL),
                "valor_ns": self.achar(cols, COL_VALOR_NS),
            }
            por_linha: dict[int, Amostra] = {}
            for lin in range(PRIMEIRA_LINHA_DADOS, ULTIMA_LINHA_DADOS + 1):
                num = self.valor(base, lin, c_amostra)
                if num in (None, ""):
                    continue
                try:
                    num = int(float(num))
                except ValueError:
                    continue
                dados = {k: texto(self.valor(base, lin, c)) if c else "" for k, c in ident.items()}
                for k in ("valor_ct", "valor_ns"):
                    if ident[k]:
                        dados[k] = self.valor(base, lin, ident[k])
                am = Amostra(tipo, num, dados.get("item", ""), texto(self.valor(base, lin, c_aud)), dados)
                por_linha[lin] = am
                resultado.append(am)
            # resultados por risco
            for aba in abas:
                cols_r = self.colunas(aba)
                testes = [(c, n) for c, n in cols_r.items() if normalizar(n).startswith(COL_TESTE)]
                c_sub = self.achar(cols_r, COL_SUBST)
                c_obs = self.achar(cols_r, COL_OBS)
                titulo = self.titulo_risco(aba)
                risco = re.match(r"(R\d+)", titulo).group(1) if re.match(r"(R\d+)", titulo) else aba
                for lin, am in por_linha.items():
                    rr = ResultadoRisco(risco, titulo)
                    for c, nome in testes:
                        rr.testes.append(Teste(risco, nome, texto(self.valor(aba, lin, c))))
                    rr.substantivo = texto(self.valor(aba, lin, c_sub)) if c_sub else ""
                    rr.observacoes = str(self.valor(aba, lin, c_obs) or "").strip() if c_obs else ""
                    am.riscos.append(rr)
        return resultado


# ---------------------------------------------------------------------------
# Regras de negócio
# ---------------------------------------------------------------------------
def ano_do_instrumento(numero: str) -> int | None:
    """Aceita 'TCR 46/2020' (número/ano) e 'CT 2026/0004' (ano/número)."""
    m = re.search(r"(\d{1,4})\s*/\s*(\d{1,4})", numero or "")
    if not m:
        return None
    a, b = int(m.group(1)), int(m.group(2))
    if 1990 <= b <= 2100:
        return b
    if 1990 <= a <= 2100:
        return a
    return None


def fundamentacao_por_data(numero: str) -> tuple[str, bool]:
    """Camada 1: deduz a lei pelo ano do instrumento. Retorna (texto, precisa_conferir)."""
    ano = ano_do_instrumento(numero)
    if ano is None:
        return LEI_14133, True
    if ano < ANO_INICIO_14133:
        return LEI_8666, False
    if ano > ANO_FIM_8666:
        return LEI_14133, False
    return LEI_14133, True   # período de transição (2021–2023): presumida, conferir


LEI_14133 = "Lei nº 14.133/2021"
LEI_8666 = "Lei nº 8.666/1993"


def normalizar_fundamentacao(txt: str) -> str | None:
    """Reduz o texto livre da API à forma padrão do PT ('Lei nº 14.133/2021' ou 'Lei nº 8.666/1993')."""
    n = re.sub(r"[^0-9]", "", txt or "")
    if "14133" in n:
        return LEI_14133
    if "8666" in n or "10520" in n:   # pregão da Lei 10.520/2002 era regido subsidiariamente pela 8.666
        return LEI_8666
    return None


def titulos_de_ocorrencias(obs: str) -> tuple[list[str], list[str]]:
    """Separa a coluna de observações em títulos de achados e de observações."""
    achados, observacoes = [], []
    for linha in re.split(r"[\n;]+", obs or ""):
        l = linha.strip(" -•\t")
        if not l:
            continue
        n = normalizar(l)
        if n.startswith("achado"):
            achados.append(l)
        elif n.startswith(("observacao", "obs")):
            observacoes.append(l)
    return achados, observacoes


def nome_arquivo_auditor(nome: str) -> str:
    return re.sub(r"[^A-Za-z0-9 ]", "", normalizar(nome)).upper().strip()


# ---------------------------------------------------------------------------
# Montagem do Word
# ---------------------------------------------------------------------------
class Consolidado:
    def __init__(self, modelo: Path):
        self.doc = Document(str(modelo))
        body = self.doc.element.body
        filhos = [e for e in body.iterchildren() if e.tag != qn("w:sectPr")]
        self.bloco_modelo = [copy.deepcopy(e) for e in filhos]
        for e in filhos:
            body.remove(e)
        self.body = body
        self.sect = body.find(qn("w:sectPr"))

    def _inserir(self, el):
        self.sect.addprevious(el)

    def _par_modelo(self):
        for e in self.bloco_modelo:
            if e.tag == qn("w:p") and "{{CORPO}}" in "".join(t.text or "" for t in e.iter(qn("w:t"))):
                return e
        raise RuntimeError("Modelo sem o marcador {{CORPO}}")

    def paragrafo(self, txt: str = "", negrito=False, destaque=False, quebra_pagina=False):
        p = copy.deepcopy(self._par_modelo())
        for r in p.findall(qn("w:r")):
            p.remove(r)
        self._inserir(p)
        from docx.text.paragraph import Paragraph
        par = Paragraph(p, self.doc._body)
        if quebra_pagina:
            par.add_run().add_break(WD_BREAK.PAGE)
            return par
        partes = re.split(r"(\[A PREENCHER[^\]]*\])", txt)
        for parte in partes:
            if not parte:
                continue
            run = par.add_run(parte)
            run.bold = negrito
            if destaque or parte.startswith("[A PREENCHER"):
                run.font.highlight_color = WD_COLOR_INDEX.YELLOW
        return par

    def tabela_testes(self, linhas: list[tuple[str, str, str]]):
        t = self.doc.add_table(rows=1, cols=3)
        try:
            t.style = self.doc.styles["Table Grid"]
        except KeyError:
            pass
        cab = ("Risco", "Teste / procedimento", "Resultado (NUP / X / NA · OK / X / NA)")
        for i, h in enumerate(cab):
            c = t.rows[0].cells[i]
            c.text = ""
            r = c.paragraphs[0].add_run(h)
            r.bold = True
            r.font.size = Pt(9)
        for risco, nome, val in linhas:
            cells = t.add_row().cells
            for i, v in enumerate((risco, nome, val)):
                cells[i].text = ""
                r = cells[i].paragraphs[0].add_run(v)
                r.font.size = Pt(9)
        t.autofit = False
        larguras = (Cm(1.4), Cm(10.6), Cm(5.0))
        for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), larguras):
            gc.set(qn("w:w"), str(int(w.twips)))
        for row in t.rows:
            for i, w in enumerate(larguras):
                row.cells[i].width = w
        self._inserir(t._tbl)  # move a tabela para antes do sectPr

    @staticmethod
    def _destacar(run_el):
        rpr = run_el.find(qn("w:rPr"))
        if rpr is None:
            rpr = run_el.makeelement(qn("w:rPr"), {})
            run_el.insert(0, rpr)
        hl = rpr.makeelement(qn("w:highlight"), {qn("w:val"): "yellow"})
        rpr.append(hl)

    def novo_pt(self, campos: dict[str, str]):
        for e in self.bloco_modelo:
            if e.tag == qn("w:p") and "{{CORPO}}" in "".join(t.text or "" for t in e.iter(qn("w:t"))):
                continue
            el = copy.deepcopy(e)
            for t in el.iter(qn("w:t")):
                if t.text and "{{" in t.text:
                    t.text = re.sub(r"\{\{([^}]+)\}\}", lambda m: campos.get(m.group(1), A_PREENCHER), t.text)
                    if A_PREENCHER in t.text or "conferir" in t.text:
                        self._destacar(t.getparent())
            # troca o rótulo da linha de valor para NS
            if el.tag == qn("w:tbl") and campos.get("_rotulo_valor"):
                for t in el.iter(qn("w:t")):
                    if t.text and t.text.strip() == "Valor Global da Contratação":
                        t.text = campos["_rotulo_valor"]
            self._inserir(el)

    def salvar(self, caminho: Path):
        self.doc.core_properties.author = "COAUDCON/AUDIT"
        self.doc.save(str(caminho))


# ---------------------------------------------------------------------------
# Programa principal
# ---------------------------------------------------------------------------
def montar(args) -> int:
    leitor = LeitorE450(Path(args.e450))
    todas = leitor.amostras()
    alvo = normalizar(args.auditor)
    minhas = [a for a in todas if alvo and alvo in normalizar(a.auditor)]
    if not minhas:
        nomes = sorted({a.auditor for a in todas if a.auditor and a.auditor != "None"})
        print(f"Nenhuma amostra para '{args.auditor}'. Auditores na planilha: {', '.join(nomes)}", file=sys.stderr)
        return 2
    minhas.sort(key=lambda a: (a.tipo, a.numero))

    hoje = dt.date.today()
    nome_aud = args.nome_completo or minhas[0].auditor
    pend: list[str] = []
    cons = Consolidado(Path(args.modelo))

    for idx, am in enumerate(minhas):
        d = am.dados
        rot = f"Amostra {am.numero} ({am.tipo})"
        if am.tipo == "CT":
            instrumento = d.get("ct", "")
            ident = instrumento
            valor = moeda(d.get("valor_ct"))
            rotulo_valor = "Valor Global da Contratação"
            proc_principal = d.get("nup", "")
            proc_pag = A_PREENCHER if args.modo == "final" else "Não se aplica (R1–R5)"
        else:
            instrumento = d.get("avenca", "")
            ident = f"{instrumento} / {d.get('ns', '')}".strip(" /")
            valor = moeda(d.get("valor_ns"))
            rotulo_valor = "Valor de lançamento linha no SIAFI"
            proc_principal = ""
            proc_pag = d.get("nup", "") or A_PREENCHER

        # Camada 2: API de dados abertos do Senado (objeto, fundamentação, processo principal)
        api = None
        if not args.sem_api:
            try:
                api = senado_api.consultar_contrato(instrumento)
            except Exception as e:  # rede indisponível, API fora do ar etc.
                print(f"Aviso: consulta à API falhou para {instrumento}: {e}", file=sys.stderr)
        objeto = (api or {}).get("objeto") or ""
        if api and api.get("aproximado"):
            pend.append(f"{rot}: E450 indica {instrumento}, mas a API só tem {api['numero_formatado']} "
                        "com esse número – conferir se é o mesmo instrumento.")
        if api and api.get("processo_principal"):
            if not proc_principal:
                proc_principal = api["processo_principal"]
            elif re.sub(r"\D", "", proc_principal)[:15] != re.sub(r"\D", "", api["processo_principal"])[:15]:
                pend.append(f"{rot}: processo principal diverge entre E450 ({proc_principal}) e API "
                            f"({api['processo_principal']}).")
        if not proc_principal:
            pend.append(f"{rot}: informar o processo principal da contratação ({instrumento}).")

        fund_api = normalizar_fundamentacao((api or {}).get("fundamentacao_legal", ""))
        if fund_api:
            fund, conferir = fund_api, False
        else:
            # Camada 1: dedução pela data do instrumento
            fund, conferir = fundamentacao_por_data(instrumento)
        if conferir:
            pend.append(f"{rot}: conferir fundamentação legal de {instrumento or 'instrumento sem número'} → {fund}.")
        if not objeto:
            pend.append(f"{rot}: preencher objeto resumido ({instrumento}).")
        if not args.sem_api and not api:
            pend.append(f"{rot}: contrato {instrumento or '(sem número)'} não localizado na API de dados abertos.")

        # processos acessórios: NUPs citados nos testes (modo final)
        acessorios = []
        if args.modo == "final":
            for rr in am.riscos:
                for t in rr.testes:
                    acessorios += re.findall(r"\d{5}\.\d{6}/\d{4}(?:-\d{2})?", t.valor)
        acessorios = sorted(set(acessorios) - {proc_principal, proc_pag})

        campos = {
            "NOME_ACAO": f"Auditoria Financeira Integrada com Conformidade – {args.ano}",
            "Amostra": str(am.numero),
            "Contrato/Nota de Sistema": ident or A_PREENCHER,
            "Objeto Resumido": objeto or A_PREENCHER,
            "Valor Global da Contratação": valor or A_PREENCHER,
            "Fundamentação Legal": fund,
            "Processo principal analisado": proc_principal or A_PREENCHER,
            "Processo (s) de pagamento analisado (s)": proc_pag,
            "Processo (s) acessório (s) analisado (s)": "; ".join(acessorios) if acessorios else A_PREENCHER,
            "Elaborado por/data": f"{nome_aud}, em {hoje:%d/%m/%Y}.",
            "Revisado por/data": "--",
            "_rotulo_valor": rotulo_valor,
        }
        if idx:
            cons.paragrafo(quebra_pagina=True)
        cons.novo_pt(campos)

        # Quadro de testes
        cons.paragrafo("")
        cons.paragrafo("RESULTADO DOS TESTES (E450.1.A):", negrito=True)
        linhas = []
        for rr in am.riscos:
            for t in rr.testes:
                linhas.append((rr.risco, t.nome, t.valor if args.modo == "final" else ""))
            linhas.append((rr.risco, "Procedimento substantivo", rr.substantivo if args.modo == "final" else ""))
        cons.tabela_testes(linhas)

        # Corpo
        cons.paragrafo("")
        cons.paragrafo("ANÁLISE:", negrito=True)
        achados_todos, obs_todas = [], []
        if args.modo == "final":
            sem_resultado = [rr.risco for rr in am.riscos if not rr.substantivo]
            if sem_resultado:
                pend.append(f"{rot}: E450 sem resultado do procedimento substantivo em {', '.join(sem_resultado)}.")
            for rr in am.riscos:
                ach, obs = titulos_de_ocorrencias(rr.observacoes)
                if rr.substantivo.upper() == "X" and not ach:
                    ach = [rr.observacoes or f"{A_PREENCHER} título do achado em {rr.risco}"]
                achados_todos += [(rr.risco, a) for a in ach]
                obs_todas += obs
                if any(t.valor.upper() == "NA" for t in rr.testes) and not rr.observacoes:
                    pend.append(f"{rot}: {rr.risco} tem teste marcado NA sem justificativa na coluna de observações.")
                if any(t.valor.upper() == "X" for t in rr.testes) and not rr.observacoes:
                    pend.append(f"{rot}: {rr.risco} tem teste marcado X sem ocorrência descrita.")
        if args.modo == "final" and not achados_todos and all(rr.substantivo for rr in am.riscos):
            cons.paragrafo("Não foram constatadas inconformidades relevantes na presente análise.")
        elif args.modo == "final":
            vistos = set()
            n = 0
            for risco, titulo in achados_todos:
                chave = normalizar(re.sub(r"^achado\s*\d+\s*[–-]\s*", "", titulo, flags=re.I))
                if chave in vistos:
                    continue
                vistos.add(chave)
                n += 1
                limpo = re.sub(r"^achado\s*\d+\s*[–-]\s*", "", titulo, flags=re.I)
                cons.paragrafo(f"ACHADO {n} – {limpo} ({risco})", negrito=True)
                for sec in ("1. Condição:", "2. Critério / fundamentação legal:", "3. Causas:",
                            "4. Consequências:", "5. Encaminhamento:"):
                    cons.paragrafo(sec, negrito=True)
                    cons.paragrafo(A_PREENCHER)
                cons.paragrafo("")
        else:
            cons.paragrafo(A_PREENCHER + " Descrever achados (condição, critério, causas, consequências, "
                           "encaminhamento) ou registrar: \"Não foram constatadas inconformidades relevantes "
                           "na presente análise.\"")
        cons.paragrafo("")
        cons.paragrafo("OBSERVAÇÕES:", negrito=True)
        if obs_todas:
            for o in dict.fromkeys(obs_todas):
                cons.paragrafo(o)
        else:
            cons.paragrafo("Não há." if args.modo == "final" and achados_todos is not None else A_PREENCHER)

    saida = Path(args.saida)
    saida.mkdir(parents=True, exist_ok=True)
    base = f"{hoje:%Y-%m} CONSOLIDADO - PAPEL DE TRABALHO INDIVIDUAL {nome_arquivo_auditor(minhas[0].auditor)}"
    if args.modo == "previo":
        base += " (PREVIO)"
    docx_path = saida / f"{base}.docx"
    cons.salvar(docx_path)

    md = [f"# Pendências – {base}", "",
          f"- Auditor: {minhas[0].auditor}",
          f"- Amostras: {', '.join(f'{a.tipo} {a.numero}' for a in minhas)} ({len(minhas)})",
          f"- Modo: {args.modo}", "",
          "Campos marcados [A PREENCHER] estão destacados em amarelo no Word.", ""]
    if not pend:
        md.append("- Nenhuma pendência.")
    agrupado: dict[str, list[str]] = {}
    for p in pend:
        chave, _, msg = p.partition(": ")
        agrupado.setdefault(chave, []).append(msg)
    for chave, msgs in agrupado.items():
        md.append(f"## {chave}")
        md += [f"- [ ] {m}" for m in msgs]
        md.append("")
    (saida / f"{base} - PENDENCIAS.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"Gerado: {docx_path}")
    print(f"Amostras ({len(minhas)}): {', '.join(f'{a.tipo} {a.numero}' for a in minhas)}")
    print(f"Pendências: {len(pend)} (ver arquivo PENDENCIAS.md)")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--e450", required=True, help="Caminho da planilha E450.1.A (.xlsm/.xlsx)")
    ap.add_argument("--auditor", required=True, help="Nome do auditor como aparece em 'Auditor Relator' (parcial aceito)")
    ap.add_argument("--modo", choices=["previo", "final"], default="previo")
    ap.add_argument("--ano", default=str(dt.date.today().year), help="Exercício auditado (ex.: 2026)")
    ap.add_argument("--nome-completo", help="Nome para 'Elaborado por' (padrão: nome da planilha)")
    ap.add_argument("--modelo", default=str(MODELO_PADRAO), help="Modelo Word do PT")
    ap.add_argument("--saida", default=".", help="Pasta de saída")
    ap.add_argument("--sem-api", action="store_true",
                    help="Não consultar a API de dados abertos do Senado (só regra pela data)")
    return montar(ap.parse_args(argv))


if __name__ == "__main__":
    sys.exit(main())
