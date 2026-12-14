#!/usr/bin/env python3
"""
Gera o rascunho de email de pedido de acesso a processos sigilosos (SIGAD) para as
amostras de um auditor na planilha E450.1.A.

Uso:
    python script.py --e450 "E450.xlsm" --auditor "Fulano" --ano 2026 \
        --nome-completo "Fulano de Tal" --matricula 123456 [--email-envio fulano@senado.leg.br]

Saídas (na pasta --saida):
    Pedido de acesso a documentos sigilosos - RAC <ano> - <AUDITOR>.eml  (abre no Outlook como rascunho)
    Pedido de acesso a documentos sigilosos - RAC <ano> - <AUDITOR>.txt

Endereços (destinatário, cópia, email padrão de cada auditor) ficam em config.local.json
(não versionado). Modelo do arquivo: config.exemplo.json.

Dependência: openpyxl
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from email.message import EmailMessage
from pathlib import Path

import openpyxl

AQUI = Path(__file__).resolve().parent
LINHA_CABECALHO = 18
LINHAS = range(19, 80)
ABAS = {"CT": "Risco1", "NS": "Risco6"}   # aba-base de cada tipo de amostra


def norm(t) -> str:
    t = unicodedata.normalize("NFKD", "" if t is None else str(t))
    return " ".join("".join(c for c in t if not unicodedata.combining(c)).lower().split())


def carregar_config() -> dict:
    cfg = json.loads((AQUI / "config.exemplo.json").read_text(encoding="utf-8"))
    local = AQUI / "config.local.json"
    if local.exists():
        loc = json.loads(local.read_text(encoding="utf-8"))
        cfg.update({k: v for k, v in loc.items() if k != "auditores"})
        cfg.setdefault("auditores", {}).update(loc.get("auditores", {}))
    return cfg


def amostras_do_auditor(e450: Path, auditor: str) -> tuple[list[dict], list[str]]:
    wb = openpyxl.load_workbook(e450, data_only=True)
    achadas, nomes = [], set()
    for tipo, aba in ABAS.items():
        if aba not in wb.sheetnames:
            continue
        ws = wb[aba]
        cols = {norm(c.value): c.column for c in ws[LINHA_CABECALHO] if c.value}
        col = lambda prefixo: next((c for n, c in cols.items() if n.startswith(prefixo)), None)
        c_am, c_aud, c_nup = col("amostra"), col("auditor relator"), col("nup")
        c_inst = col("numero da avenca") or col("numero do contrato")
        c_ns = col("nota de sistema")
        for r in LINHAS:
            aud = ws.cell(r, c_aud).value
            if aud:
                nomes.add(str(aud).strip())
            if not aud or norm(auditor) not in norm(aud) or ws.cell(r, c_am).value is None:
                continue
            achadas.append({
                "tipo": tipo,
                "amostra": int(float(ws.cell(r, c_am).value)),
                "instrumento": str(ws.cell(r, c_inst).value or "").strip() if c_inst else "",
                "ns": str(ws.cell(r, c_ns).value or "").strip() if c_ns else "",
                "nup": str(ws.cell(r, c_nup).value or "").strip(),
            })
    return sorted(achadas, key=lambda a: (a["tipo"], a["amostra"])), sorted(nomes)


def montar_texto(cfg: dict, a: argparse.Namespace, nups: list[str], tem_ns: bool) -> tuple[str, str]:
    prazo = a.acesso_ate or f"31/12/{int(a.ano) + 1}"
    unidade = "Notas de Sistema" if tem_ns else "contratos"
    assunto = cfg["assunto"].format(ano=a.ano)
    pessoas = [(a.nome_completo, a.matricula)] + [
        (p["nome"], p["matricula"]) for p in cfg.get("acesso_adicional", [])
        if norm(p["nome"]) != norm(a.nome_completo)]
    lista = [f"{n}, matrícula {m}" for n, m in pessoas]
    if len(lista) == 1:
        servidores = f"ao servidor {lista[0]}"
    else:
        servidores = "aos servidores " + "; ".join(lista[:-1]) + f"; e {lista[-1]}"
    corpo = f"""Prezado {cfg['destinatario_nome']},

Solicito a intermediação junto ao SIGAD Suporte visando a concessão de acesso ao conteúdo dos NUPs citados abaixo, classificados com sigilo, {servidores}.

O acesso deve ser concedido apenas até {prazo}, sem necessidade de tramitação dos documentos à AUDIT.

A solicitação se justifica em razão de tais documentos se referirem a {unidade} sorteadas dentro da amostra da {a.etapa} etapa de execução da Auditoria Financeira e de Conformidade nas Demonstrações Contábeis e Financeiras do Senado Federal, exercício {a.ano}.

Para a execução do trabalho, a auditoria necessita de acesso a registros, informações e documentos, conforme ciência e concordância da Diretoria-Geral.

Processos/Documentos sigilosos (pedido de acesso integral):
{chr(10).join(nups)}

Informo que a natureza dos sigilos é: {cfg['natureza_sigilo']}.

Atenciosamente,

{a.nome_completo}
Senado Federal | AUDIT | COAUDCON
Contato: {a.email_envio}
"""
    return assunto, corpo


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--e450", required=True)
    ap.add_argument("--auditor", required=True, help="Nome como em 'Auditor Relator' (parcial aceito)")
    ap.add_argument("--ano", required=True, help="Exercício auditado")
    ap.add_argument("--nome-completo", required=True)
    ap.add_argument("--matricula", required=True)
    ap.add_argument("--email-envio", help="Email do auditor (padrão: config.local.json; confirmar com o auditor)")
    ap.add_argument("--acesso-ate", help="Data-limite do acesso (padrão: 31/12 do exercício seguinte)")
    ap.add_argument("--etapa", default="segunda", help="Etapa da execução (ex.: primeira, segunda)")
    ap.add_argument("--amostras", help="Restringir a estas amostras (ex.: 35,36,49)")
    ap.add_argument("--saida", default=".")
    a = ap.parse_args(argv)

    cfg = carregar_config()
    amostras, nomes = amostras_do_auditor(Path(a.e450), a.auditor)
    if a.amostras:
        filtro = {int(x) for x in re.findall(r"\d+", a.amostras)}
        amostras = [x for x in amostras if x["amostra"] in filtro]
    if not amostras:
        print(f"Nenhuma amostra para '{a.auditor}'. Auditores na planilha: {', '.join(nomes)}", file=sys.stderr)
        return 2

    if not a.email_envio:
        chave = next((k for k in cfg.get("auditores", {}) if norm(k) in norm(a.auditor) or norm(a.auditor) in norm(k)), None)
        a.email_envio = cfg["auditores"][chave] if chave else ""
        if a.email_envio:
            print(f"ATENÇÃO: usando email padrão {a.email_envio}. Confirme com o auditor.")
        else:
            print("ERRO: informe --email-envio (nenhum email padrão para este auditor).", file=sys.stderr)
            return 2

    nups, sem_nup = [], []
    for x in amostras:
        if x["nup"]:
            if x["nup"] not in nups:
                nups.append(x["nup"])
        else:
            sem_nup.append(f"{x['tipo']} {x['amostra']}")
    assunto, corpo = montar_texto(cfg, a, nups, any(x["tipo"] == "NS" for x in amostras))

    msg = EmailMessage()
    msg["Subject"] = assunto
    msg["From"] = a.email_envio
    msg["To"] = cfg["destinatario_email"]
    if cfg.get("copia"):
        msg["Cc"] = ", ".join(cfg["copia"])
    msg["X-Unsent"] = "1"   # Outlook abre como rascunho editável
    msg.set_content(corpo)

    saida = Path(a.saida)
    saida.mkdir(parents=True, exist_ok=True)
    base = f"Pedido de acesso a documentos sigilosos - RAC {a.ano} - {norm(a.auditor).upper()}"
    (saida / f"{base}.eml").write_bytes(bytes(msg))
    mapa = "\n".join(f"  {x['tipo']} {x['amostra']} ({x['instrumento']}) -> {x['nup'] or 'SEM NUP'}" for x in amostras)
    (saida / f"{base}.txt").write_text(
        f"De: {msg['From']}\nPara: {msg['To']}\nCc: {msg.get('Cc', '')}\nAssunto: {assunto}\n\n{corpo}\n"
        f"---\nAmostras -> NUP:\n{mapa}\n", encoding="utf-8")
    print(f"Gerado: {saida / (base + '.eml')}")
    print(f"{len(amostras)} amostras, {len(nups)} NUPs distintos." + (f" Sem NUP: {', '.join(sem_nup)}" if sem_nup else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
