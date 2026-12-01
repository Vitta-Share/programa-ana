#!/usr/bin/env python3
"""Gera o JSON da página do Entendimento da Global Health (issue #95, PRD #89).

Uso:
  python3 entendimento/gerar.py                       # roda o `mapa` do mapa-gh.py e grava
  python3 entendimento/gerar.py --entrada mapa.json   # lê uma saída do `mapa` já gravada
  python3 entendimento/gerar.py --dry-run             # monta e confere, sem gravar

Grava entendimento/dados/entendimento.json e o mesmo conteúdo em entendimento.js
(window.ENTENDIMENTO), que a página carrega por <script>, sem chamada de rede.
Só leitura: o `mapa` lê o catálogo, o Historico e os cards; nenhuma chamada à Global Health.
"""
import argparse
import json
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


def ler_mapa(entrada):
    if entrada:
        return json.loads(Path(entrada).read_text(encoding="utf-8"))
    proc = subprocess.run([sys.executable, str(MAPA_GH), "mapa"], capture_output=True, text=True, timeout=120)
    if proc.returncode != 0:
        raise RuntimeError("o mapa do mapa-gh.py falhou: " + (proc.stdout + proc.stderr).strip()[:400])
    return json.loads(proc.stdout)


def montar(mapa):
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
    }


def gravar(doc, saida):
    serializado = json.dumps(doc, ensure_ascii=False, indent=1)
    saida.mkdir(parents=True, exist_ok=True)
    (saida / "entendimento.json").write_text(serializado + "\n", encoding="utf-8")
    (saida / "entendimento.js").write_text("window.ENTENDIMENTO = " + serializado + ";\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="Gera o JSON da página do Entendimento da Global Health.")
    ap.add_argument("--entrada", help="saída do `mapa` já gravada (sem ela, roda o mapa-gh.py mapa)")
    ap.add_argument("--saida", default=str(SAIDA), help="pasta dos dados (padrão: entendimento/dados)")
    ap.add_argument("--dry-run", action="store_true", help="monta e confere, sem gravar")
    args = ap.parse_args()
    try:
        doc = montar(ler_mapa(args.entrada))
    except (RuntimeError, KeyError, ValueError) as e:
        print("ERRO: %s. Nada foi gravado." % e, file=sys.stderr)
        return 2
    print("entendimento: execução %s, %d cadeias, %d capacidades, %d estudos, %d a cadastrar" % (
        doc["execucao"].get("data"), len(doc["cadeias"]), len(doc["capacidades"]), len(doc["estudos"]),
        len(doc["falta_cadastrar"])))
    if args.dry_run:
        print("dry-run: nada gravado.")
        return 0
    gravar(doc, Path(args.saida))
    return 0


if __name__ == "__main__":
    sys.exit(main())
