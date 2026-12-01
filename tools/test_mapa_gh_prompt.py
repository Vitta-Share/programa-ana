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


def rodar_prompt(pasta=None, comando=COMANDO):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GH_", "PEDROOS_"))}
    if pasta:
        env["GH_MAPA_PROMPT"] = str(pasta)
    r = subprocess.run([sys.executable, str(comando), "prompt"], capture_output=True,
                       text=True, env=env, timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout, json.loads(r.stdout)


def copia_do_repositorio(destino):
    """So o que o uso `prompt` le, fora do repositorio: nenhum .env de cima vale para ela."""
    for relativo in (COMANDO.relative_to(RAIZ), Path("ana/api-mv/mapa-gh.json"),
                     Path("ana/prompt/compilar.py"), Path("os/dados/sop-fluxo.json")):
        (destino / relativo).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(RAIZ / relativo, destino / relativo)
    for arquivo in PROMPT.iterdir():
        if arquivo.suffix == ".md":
            shutil.copy(arquivo, destino / "ana" / "prompt" / arquivo.name)
    return destino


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


def test_secoes_da_p6_vem_desligadas_no_lugar_delas_com_o_texto_legivel():
    _, saida = rodar_prompt()
    titulos = [s["titulo"] for s in saida["secoes"]]
    desligadas = [s for s in saida["secoes"] if s["desligada"]]
    assert [s["titulo"] for s in desligadas] == [
        "2.5 Finalização do Agendamento (agenda online)",
        "2.6 Gestão de Agendamentos Existentes (agenda online)"]
    # no lugar delas: no fim do bloco particular, logo depois da estimativa de cirurgia
    i = titulos.index("2.5 Finalização do Agendamento (agenda online)")
    assert titulos[i - 1] == "6.C Estimativa de Cirurgia"
    assert "Somente após o sim: executar `agendar_horario` uma única vez." in desligadas[0]["markdown"]
    assert all("<!--" not in s["markdown"] for s in saida["secoes"])
    assert "@gated" not in json.dumps(saida, ensure_ascii=False)


def test_ancoras_sao_estaveis_e_seguem_a_regra_do_titulo():
    _, uma = rodar_prompt()
    _, outra = rodar_prompt()
    por_titulo = {s["titulo"]: s["ancora"] for s in uma["secoes"]}
    assert por_titulo["0. Triagem de Urgência (PRIORIDADE ABSOLUTA)"] == "0-triagem-de-urgencia-prioridade-absoluta"
    assert por_titulo['Resposta para "Você é um robô?"'] == "resposta-para-voce-e-um-robo"
    assert por_titulo["SOP: Procedimento Operacional Padrão"] == "sop-procedimento-operacional-padrao"
    assert por_titulo["2.5 Finalização do Agendamento (agenda online)"] == "2-5-finalizacao-do-agendamento-agenda-online"
    assert [s["ancora"] for s in uma["secoes"]] == [s["ancora"] for s in outra["secoes"]]
    assert all(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", s["ancora"]) for s in uma["secoes"])


# Cada ferramenta da Global Health que o prompt cita e a capacidade do contrato que ela usa,
# lidas à mão do prompt e do catálogo (as da P6 ainda não existem na plataforma).
FERRAMENTAS_DA_GLOBAL_HEALTH = {
    "buscar_paciente_por_cpf": "pessoa_por_cpf",
    "buscar_paciente_por_telefone": "pessoa_por_telefone",
    "consultar_especialidades_agenda": "especialidades",
    "consultar_prestadores_agenda": "prestadores",
    "consultar_convenios_agenda": "convenios",
    "consultar_planos_convenio": "planos",
    "consultar_horarios_livres": "horarios",
    "cadastrar_paciente": "cadastrar_paciente",
    "listar_agendamentos": "listar_agendamentos",
    "agendar_horario": "agendar",
    "reagendar_horario": "reagendar",
    "cancelar_agendamento": "cancelar",
}


def test_cada_ferramenta_da_global_health_citada_aponta_para_a_capacidade_certa():
    _, saida = rodar_prompt()
    ancoras = [s["ancora"] for s in saida["secoes"]]
    ferramentas = saida["ferramentas"]
    assert {nome: f["capacidade"] for nome, f in ferramentas.items()} == FERRAMENTAS_DA_GLOBAL_HEALTH
    assert ferramentas["agendar_horario"]["secoes"] == ["2-5-finalizacao-do-agendamento-agenda-online"]
    assert ferramentas["reagendar_horario"]["secoes"] == ["2-6-gestao-de-agendamentos-existentes-agenda-online"]
    assert "fontes-oficiais" in ferramentas["buscar_paciente_por_cpf"]["secoes"]
    assert "2-3-1-cadeia-da-agenda-online-usada-pela-secao-2-4a" in ferramentas["consultar_horarios_livres"]["secoes"]
    for f in ferramentas.values():
        assert f["secoes"] and set(f["secoes"]) <= set(ancoras)
    # o caminho de volta: cada capacidade do catálogo diz as seções que a chamam
    catalogo = json.loads((RAIZ / "ana" / "api-mv" / "mapa-gh.json").read_text(encoding="utf-8"))
    assert set(saida["capacidades"]) == {c["id"] for c in catalogo["capacidades"]}
    assert saida["capacidades"]["agendar"] == ["2-5-finalizacao-do-agendamento-agenda-online"]
    assert saida["capacidades"]["horarios"] == ferramentas["consultar_horarios_livres"]["secoes"]
    assert saida["capacidades"]["subplanos"] == []


def test_saida_do_prompt_passa_pela_trava_contra_cpf_telefone_e_token(tmp_path):
    # uma copia do repositorio so com o que o uso `prompt` le, e o token so no .env da raiz,
    # como na chamada real: ninguem exporta GH_TOKEN_HOMOLOG
    copia = copia_do_repositorio(tmp_path / "repo")
    token = "tok-falso-92-abcdef"
    (copia / ".env").write_text(f'GH_TOKEN_HOMOLOG="{token}"\n', encoding="utf-8")
    vazado = ("\n\n## Dados vazados\n\nCPF 66301102770, de novo 663.011.027-70, "
              f"telefone 5521999990000 e o token {token}.\n")
    nucleo = copia / "ana" / "prompt" / "nucleo-comum.md"
    nucleo.write_text(nucleo.read_text(encoding="utf-8") + vazado, encoding="utf-8")
    bruto, saida = rodar_prompt(comando=copia / COMANDO.relative_to(RAIZ))
    secao = next(s for s in saida["secoes"] if s["titulo"] == "Dados vazados")
    assert secao["markdown"].count("***") == 4
    for segredo in ("66301102770", "663.011.027-70", "5521999990000", token):
        assert segredo not in bruto


def test_prompt_roda_sem_token_no_env(tmp_path):
    copia = copia_do_repositorio(tmp_path / "repo")
    _, saida = rodar_prompt(comando=copia / COMANDO.relative_to(RAIZ))
    assert saida["secoes"]
