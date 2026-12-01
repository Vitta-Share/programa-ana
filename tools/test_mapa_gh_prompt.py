"""O uso `prompt` do Mapa da Global Health (issue #92, PRD #89).

O comando roda como o PedroOS vai rodar (processo, saída em JSON) e lê o prompt
de `ana/prompt/`: o compilado mais as seções `@gated:P6` dos blocos-fonte.
Nada aqui fala com a Global Health.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
COMANDO = RAIZ / "ana" / "api-mv" / "scripts" / "mapa-gh.py"
PROMPT = RAIZ / "ana" / "prompt"


def rodar_prompt(pasta=None, token=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GH_", "PEDROOS_"))}
    if pasta:
        env["GH_MAPA_PROMPT"] = str(pasta)
    if token:
        env["GH_TOKEN_HOMOLOG"] = token
    r = subprocess.run([sys.executable, str(COMANDO), "prompt"], capture_output=True,
                       text=True, env=env, timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout, json.loads(r.stdout)


def titulos_do_compilado(niveis):
    """Os títulos lidos direto do arquivo compilado, fora de bloco de código."""
    achados, cerca = [], False
    for linha in (PROMPT / "prompt-compilado.md").read_text(encoding="utf-8").splitlines():
        if linha.startswith("```"):
            cerca = not cerca
        m = re.match(r"(#+) (.+)", linha)
        if m and not cerca and len(m.group(1)) in niveis:
            achados.append((len(m.group(1)), m.group(2).strip()))
    return achados


def test_prompt_devolve_todos_os_titulos_de_nivel_2_e_3_na_ordem():
    _, saida = rodar_prompt()
    vistos = [(s["nivel"], s["titulo"]) for s in saida["secoes"] if s["nivel"] in (2, 3)]
    assert vistos == titulos_do_compilado((2, 3))
    assert vistos[:2] == [(2, "Informações do Sistema"), (2, "Identidade e Tom de Voz")]
    assert (3, "0. Triagem de Urgência (PRIORIDADE ABSOLUTA)") in vistos
    meta = json.loads((RAIZ / "os" / "dados" / "sop-fluxo.json").read_text(encoding="utf-8"))["meta"]
    assert (saida["versao"], saida["data"]) == (meta["versao_prompt"], meta["prompt_exportado_em"])
