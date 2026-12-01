"""Retrato da Ana com o prompt de hoje e refeito a cada mudança de prompt (issue #45).

O Retrato (retrato/dados/retrato.json) é lido pelo manual do app do hospital pela
main. Ele precisa mostrar o prompt que está na fonte (ana/prompt/) e o modelo do
agente, e um PR que muda o prompt sem regerar o Retrato é pego no CI pela marca
da fonte, sem precisar do token da plataforma.
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
GERAR = RAIZ / "retrato" / "gerar.py"

_spec = importlib.util.spec_from_file_location("gerar_retrato", GERAR)
gerar = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gerar)


def _copia_da_fonte(destino: Path) -> Path:
    """Uma cópia mínima do repositório com tudo o que a marca da fonte lê."""
    for rel in gerar.FONTES_DA_MARCA:
        alvo = destino / rel
        alvo.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(RAIZ / rel, alvo)
    (destino / "retrato" / "dados").mkdir(parents=True, exist_ok=True)
    shutil.copy2(RAIZ / "retrato" / "dados" / "retrato.json", destino / "retrato" / "dados" / "retrato.json")
    return destino


def _retrato():
    return json.loads((RAIZ / "retrato" / "dados" / "retrato.json").read_text(encoding="utf-8"))


def _prompt():
    return (RAIZ / "ana" / "prompt" / "prompt-compilado.md").read_text(encoding="utf-8")


# ------------------------------------------------------------ o prompt e o modelo de hoje


def test_retrato_cita_so_trechos_que_existem_no_prompt_de_hoje():
    regras = _retrato()["esferas"]["regras"]
    prompt = _prompt()
    fora = [(item["id"], t["texto"][:60])
            for item in regras["nos"] + regras["secoes"]
            for t in item["trechos"] if t["texto"] not in prompt]
    assert fora == []
    assert regras["caracteres"] == len(prompt)


def test_retrato_diz_a_versao_do_prompt_e_o_modelo_do_agente():
    doc = _retrato()
    assert doc["prompt_versao"].startswith("v7.")
    assert doc["modelo"] and doc["modelo"] != "gpt-5-mini"
    # a página mostra o modelo ao lado da versão das regras
    js = (RAIZ / "retrato" / "assets" / "retrato.js").read_text(encoding="utf-8")
    assert "DOC.modelo" in js


def test_retrato_so_cita_ferramentas_que_o_prompt_de_hoje_chama():
    regras = _retrato()["esferas"]["regras"]
    prompt = _prompt()
    citadas = {f for item in regras["nos"] + regras["secoes"] for f in item["ferramentas"]}
    assert sorted(f for f in citadas if "`%s`" % f not in prompt and f not in prompt) == []


# ------------------------------------------------------------ proibidos e caminhos


def test_retrato_gravado_passa_na_lista_de_proibidos():
    texto = (RAIZ / "retrato" / "dados" / "retrato.json").read_text(encoding="utf-8")
    assert gerar.varrer_proibidos(texto) == []
    assert gerar.varrer_proibidos(texto + " CPF 123.456.789-09")


def test_caminhos_que_o_manual_do_hospital_le_continuam_os_mesmos():
    assert (RAIZ / "retrato" / "index.html").is_file()
    assert (RAIZ / "retrato" / "assets").is_dir()
    assert (RAIZ / "retrato" / "dados" / "retrato.json").is_file()
    html = (RAIZ / "retrato" / "index.html").read_text(encoding="utf-8")
    assert "assets/retrato.js" in html
    js = (RAIZ / "retrato" / "assets" / "retrato.js").read_text(encoding="utf-8")
    assert '"dados/retrato.json"' in js
    assert set(_retrato()["esferas"]) == {"faz", "regras", "busca", "global_health"}


# ------------------------------------------------------------ conferência no CI


def test_retrato_da_main_confere_com_a_fonte():
    assert gerar.conferir(RAIZ) == []


def test_pr_que_muda_o_prompt_sem_regerar_o_retrato_e_pego(tmp_path):
    raiz = _copia_da_fonte(tmp_path)
    assert gerar.conferir(raiz) == []
    prompt = raiz / "ana" / "prompt" / "bloco-particular.md"
    prompt.write_text(prompt.read_text(encoding="utf-8") + "\nUma regra nova.\n", encoding="utf-8")
    problemas = gerar.conferir(raiz)
    assert problemas and "ana/prompt/bloco-particular.md" in problemas[0]


def test_pr_que_muda_os_dados_curados_sem_regerar_o_retrato_e_pego(tmp_path):
    raiz = _copia_da_fonte(tmp_path)
    sop = raiz / "os" / "dados" / "sop-fluxo.json"
    sop.write_text(sop.read_text(encoding="utf-8").replace('"Mapa do SOP da Ana"', '"Mapa do SOP"'), encoding="utf-8")
    assert gerar.conferir(raiz)


def test_conferir_pela_linha_de_comando_sai_com_erro_quando_desatualizado(tmp_path):
    raiz = _copia_da_fonte(tmp_path)
    shutil.copy2(GERAR, raiz / "retrato" / "gerar.py")
    ok = subprocess.run([sys.executable, str(raiz / "retrato" / "gerar.py"), "--conferir"],
                        capture_output=True, text=True)
    assert ok.returncode == 0, ok.stdout + ok.stderr
    compilado = raiz / "ana" / "prompt" / "prompt-compilado.md"
    compilado.write_text(compilado.read_text(encoding="utf-8") + "\nmais\n", encoding="utf-8")
    falha = subprocess.run([sys.executable, str(raiz / "retrato" / "gerar.py"), "--conferir"],
                           capture_output=True, text=True)
    assert falha.returncode != 0
    assert "python3 retrato/gerar.py" in falha.stderr
