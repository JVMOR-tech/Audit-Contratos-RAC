"""
Consulta à API de Dados Abertos Administrativos do Senado Federal (contratos).

Documentação (Swagger): https://adm.senado.gov.br/adm-dadosabertos/swagger-ui/index.html
Endpoint usado:        GET /api/v1/contratacoes/contratos?numeroContains=<AAAANNNN>

Campos aproveitados do ContratoDto: numero_formatado, objeto, fundamentacao_legal,
processo_principal, data_assinatura, licitacao.modalidade.

Só usa a biblioteca padrão do Python.
"""
from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://adm.senado.gov.br/adm-dadosabertos/api/v1/contratacoes"
TIMEOUT = 30

# Como o instrumento aparece na E450 -> sigla da subespécie na API
SIGLAS = {
    "TCR": "TCR",
    "CT": "CT",
    "CONTRATO": "CT",
    "ARP": "RP",
    "ATA": "RP",
}

_cache: dict[str, list] = {}


def interpretar_instrumento(texto: str) -> tuple[str | None, int, int] | None:
    """'TCR 46/2020' -> ('TCR', 46, 2020); 'CT 2026/0004' -> ('CT', 4, 2026)."""
    if not texto:
        return None
    m = re.match(r"\s*([A-Za-zÀ-ú]+)\.?\s*(?:N[ºo°.]*\s*)?(\d{1,4})\s*/\s*(\d{1,4})", texto)
    if not m:
        return None
    tipo = SIGLAS.get(m.group(1).upper())
    a, b = int(m.group(2)), int(m.group(3))
    if 1990 <= b <= 2100:
        num, ano = a, b
    elif 1990 <= a <= 2100:
        ano, num = a, b
    else:
        return None
    return tipo, num, ano


def formatar_nup(digitos: str | None) -> str:
    """'200005708202052' -> '00200.005708/2020-52'. Mantém o original se não reconhecer."""
    if not digitos:
        return ""
    d = re.sub(r"\D", "", str(digitos))
    if len(d) == 15 and d.startswith("200"):
        d = "00" + d
    if len(d) == 17:
        return f"{d[0:5]}.{d[5:11]}/{d[11:15]}-{d[15:17]}"
    if len(d) == 15 and d.startswith("00200"):
        return f"{d[0:5]}.{d[5:11]}/{d[11:15]}"
    return str(digitos)


def _get(params: dict) -> list:
    url = f"{BASE}/contratos?{urllib.parse.urlencode(params)}"
    if url not in _cache:
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                _cache[url] = json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code != 404:          # a API responde 404 quando não há resultado
                raise
            _cache[url] = []
    return _cache[url]


def consultar_contrato(instrumento: str) -> dict | None:
    """Retorna o contrato da API que corresponde ao instrumento da E450, ou None."""
    info = interpretar_instrumento(instrumento)
    if not info:
        return None
    tipo, num, ano = info
    numero = f"{ano}{num:04d}"
    todos = [c for c in _get({"numeroContains": numero}) if str(c.get("numero")) == numero]
    sigla = lambda c: (re.search(r"-([A-Z]+)/", c.get("numero_formatado") or "") or [None, None])[1]
    candidatos = [c for c in todos if sigla(c) == tipo] if tipo else todos
    aproximado = False
    if not candidatos:
        # a E450 às vezes chama de "CONTRATO" um termo de credenciamento (TCR) ou vice-versa
        candidatos = [c for c in todos if sigla(c) in ("CT", "TCR")]
        aproximado = True
    if len(candidatos) != 1:
        return None
    c = candidatos[0]
    return {
        "aproximado": aproximado,
        "numero_formatado": c.get("numero_formatado"),
        "objeto": " ".join((c.get("objeto") or "").split()),
        "fundamentacao_legal": " ".join((c.get("fundamentacao_legal") or "").split()),
        "processo_principal": formatar_nup(c.get("processo_principal")),
        "data_assinatura": c.get("data_assinatura"),
        "modalidade": (c.get("licitacao") or {}).get("modalidade"),
        "id": c.get("id"),
    }
