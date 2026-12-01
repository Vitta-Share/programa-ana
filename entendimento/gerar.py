#!/usr/bin/env python3
"""Gera o JSON da página do Entendimento da Global Health (issue #95, PRD #89).

Uso:
  python3 entendimento/gerar.py                       # roda o `mapa` do mapa-gh.py e grava
  python3 entendimento/gerar.py --entrada mapa.json   # lê uma saída do `mapa` já gravada
  python3 entendimento/gerar.py --prompt prompt.json  # lê uma saída do `prompt` já gravada (issue #96)
  python3 entendimento/gerar.py --dry-run             # monta e confere, sem gravar

Grava entendimento/dados/entendimento.json e o mesmo conteúdo em entendimento.js
(window.ENTENDIMENTO), que a página carrega por <script>, sem chamada de rede.
Só leitura: o `mapa` lê o catálogo, o Historico e os cards, e o `prompt` lê ana/prompt/;
nenhuma chamada à Global Health.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MAPA_GH = RAIZ / "ana" / "api-mv" / "scripts" / "mapa-gh.py"
SAIDA = Path(__file__).resolve().parent / "dados"

# O que a ficha do nó mostra. Fica de fora o que é do PedroOS: links (endereços),
# nomes devolvidos pela API, card e nota.
CAMPOS_DA_FICHA = ("id", "caminho", "chamada", "tipo", "promessa", "essencial", "depende_de",
                   "origem_soul", "falha", "pedido")
CAMPOS_DO_ESTADO = ("estado", "status", "resumo", "faltou", "data")


# A trava da página, na mesma regra do retrato/gerar.py: varre tudo o que vai ser gravado e
# recusa se achar um item da lista. Diferença de propósito: o Entendimento explica a API, então a
# palavra "token", o "HTTP 417" e o portal público apidocs.globalhealth.mv são conteúdo; o que se
# recusa é o valor do token, o endereço de ambiente e a credencial. O id do paciente-sonda e os
# códigos de tarefa, que o Retrato recusa por ser a moldura do diretor, não são segredo aqui.
PROIBIDOS = [
    ("CPF", re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b")),
    ("CPF do paciente-sonda", re.compile(r"663\.?011\.?027-?70")),
    ("nome do paciente-sonda", re.compile(r"TESTE\s+INTEGRACAO", re.I)),
    ("token (Bearer)", re.compile(r"\bBearer\s+\S")),
    ("token (JWT)", re.compile(r"\beyJ[\w-]{8,}\.[\w-]{8,}")),
    ("token (valor atribuído)", re.compile(r"\btoken\s*[:=]\s*[\"']?[\w.-]{12,}", re.I)),
    ("token (nome da variável)", re.compile(r"\b(?:GH_TOKEN\w*|AGENTS_API_TOKEN)\b")),
    ("URL de ambiente (http)", re.compile(r"\bhttps?://", re.I)),
    ("URL de ambiente (Global Health)", re.compile(r"\b(?!apidocs\.)[\w-]+(?:\.[\w-]+)*\.globalhealth\.mv\b", re.I)),
    ("URL de ambiente (sslip.io)", re.compile(r"sslip\.io", re.I)),
    ("URL de ambiente (hospitalsaomatheus.cloud)", re.compile(r"hospitalsaomatheus\.cloud", re.I)),
    ("credencial (senha)", re.compile(r"\b(?:senha|password|passwd)\s*[:=]", re.I)),
    ("credencial (cofre)", re.compile(r"vault:", re.I)),
    ("credencial (nome da variável)", re.compile(r"\bGH_PAINEL_(?:LOGIN|SENHA)\b")),
]


def segredos_do_ambiente():
    """O valor do token de homologação, do ambiente ou do .env da raiz: nunca pode ir para a página."""
    valores = [os.environ.get("GH_TOKEN_HOMOLOG")]
    env = RAIZ / ".env"
    if env.is_file():
        for linha in env.read_text(encoding="utf-8").splitlines():
            chave, _, valor = linha.partition("=")
            if chave.strip() == "GH_TOKEN_HOMOLOG":
                valores.append(valor.strip().strip("\"'"))
    return [v for v in valores if v and len(v) >= 8]


def varrer(doc):
    """Lista (rótulo, caminho no JSON) de cada item proibido. Não devolve o trecho: pode ser segredo."""
    regras = PROIBIDOS + [("token (valor do .env)", re.compile(re.escape(v))) for v in segredos_do_ambiente()]
    achados = []

    def andar(obj, caminho):
        if isinstance(obj, dict):
            for k, v in obj.items():
                andar(k, caminho + "/" + str(k) + "(chave)")
                andar(v, caminho + "/" + str(k))
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                andar(v, "%s[%d]" % (caminho, i))
        elif isinstance(obj, str):
            achados.extend((rotulo, caminho) for rotulo, rx in regras if rx.search(obj))

    andar(doc, "")
    return achados


def ler_uso(uso, entrada):
    """A saída de um uso do mapa-gh.py (`mapa` ou `prompt`): de um arquivo já gravado ou rodando o uso."""
    if entrada:
        return json.loads(Path(entrada).read_text(encoding="utf-8"))
    proc = subprocess.run([sys.executable, str(MAPA_GH), uso], capture_output=True, text=True, timeout=120)
    if proc.returncode != 0:
        raise RuntimeError("o %s do mapa-gh.py falhou: %s" % (uso, (proc.stdout + proc.stderr).strip()[:400]))
    return json.loads(proc.stdout)


def montar_prompt(prompt):
    """A aba Prompt: a versão carimbada e cada seção na ordem do compilado."""
    return {
        "versao": prompt.get("versao"),
        "data": prompt.get("data"),
        "secoes": [{k: s[k] for k in ("nivel", "titulo", "ancora", "desligada")} for s in prompt["secoes"]],
    }


def montar(mapa, prompt):
    caminhos = {c["id"]: c["nome"] for c in mapa["caminhos"]}
    capacidades = {}
    for caminho in mapa["caminhos"]:
        for c in caminho["capacidades"]:
            ultimo = c.get("ultimo_estado") or {}
            capacidades[c["id"]] = {
                **{k: c.get(k) for k in CAMPOS_DA_FICHA},
                "caminho_nome": caminhos[caminho["id"]],
                "cor": ultimo.get("cor", "cinza"),
                "ultimo_estado": {k: ultimo.get(k) for k in CAMPOS_DO_ESTADO},
            }
    ultima = mapa["historico"][-1] if mapa.get("historico") else {}
    return {
        "versao_contrato": mapa.get("versao_contrato"),
        "ambiente": mapa.get("ambiente"),
        "execucao": {k: ultima.get(k) for k in ("id", "data", "quem")},
        "cadeias": [{k: c[k] for k in ("id", "nome", "historia", "capacidades")} for c in mapa["cadeias"]],
        "capacidades": capacidades,
        "estudos": [{k: e[k] for k in ("fonte", "titulo", "texto")} for e in mapa.get("estudos", [])],
        "falta_cadastrar": [{k: f.get(k) for k in ("capacidade", "o_que", "onde")}
                            for f in mapa.get("falta_cadastrar", [])],
        "prompt": montar_prompt(prompt),
    }


def gravar(doc, saida):
    serializado = json.dumps(doc, ensure_ascii=False, indent=1)
    saida.mkdir(parents=True, exist_ok=True)
    (saida / "entendimento.json").write_text(serializado + "\n", encoding="utf-8")
    (saida / "entendimento.js").write_text("window.ENTENDIMENTO = " + serializado + ";\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="Gera o JSON da página do Entendimento da Global Health.")
    ap.add_argument("--entrada", help="saída do `mapa` já gravada (sem ela, roda o mapa-gh.py mapa)")
    ap.add_argument("--prompt", help="saída do `prompt` já gravada (sem ela, roda o mapa-gh.py prompt)")
    ap.add_argument("--saida", default=str(SAIDA), help="pasta dos dados (padrão: entendimento/dados)")
    ap.add_argument("--dry-run", action="store_true", help="monta e confere, sem gravar")
    args = ap.parse_args()
    try:
        doc = montar(ler_uso("mapa", args.entrada), ler_uso("prompt", args.prompt))
    except (RuntimeError, KeyError, ValueError) as e:
        print("ERRO: %s. Nada foi gravado." % e, file=sys.stderr)
        return 2
    print("entendimento: execução %s, %d cadeias, %d capacidades, %d estudos, %d a cadastrar" % (
        doc["execucao"].get("data"), len(doc["cadeias"]), len(doc["capacidades"]), len(doc["estudos"]),
        len(doc["falta_cadastrar"])))
    achados = varrer(doc)
    if achados:
        print("ERRO: %d item(ns) da lista de proibidos na página. Nada foi gravado." % len(achados), file=sys.stderr)
        for rotulo, caminho in achados[:40]:
            print("  [%s] em %s" % (rotulo, caminho), file=sys.stderr)
        return 3
    if args.dry_run:
        print("dry-run: nada gravado.")
        return 0
    gravar(doc, Path(args.saida))
    return 0


if __name__ == "__main__":
    sys.exit(main())
