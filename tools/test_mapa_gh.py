"""O comando do Mapa da Global Health (issue #77, PRD #76).

Os testes rodam o comando como o PedroOS vai rodar (processo, saída em JSON)
contra uma Global Health falsa num endereço local: lista cheia, lista vazia,
417, 500 e demora. Nada aqui fala com a Global Health de verdade.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import threading
import time
import urllib.parse
from datetime import date, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

RAIZ = Path(__file__).resolve().parent.parent
COMANDO = RAIZ / "ana" / "api-mv" / "scripts" / "mapa-gh.py"

TOKEN_FALSO = "tok-falso-77-abcdef"
CPF_SONDA = "66301102770"
NOME_SONDA = "TESTE SONDA ANA VITTA"
TELEFONE_SONDA = "5521999990000"

# As 23 chamadas do contrato doc_whatsapp_agendamento_1.10.pdf, lidas à mão do PDF.
CHAMADAS_DO_CONTRATO = {
    "GET /pessoas", "POST /pessoas", "GET /consultas", "GET /exames",
    "GET /convenios", "GET /convenios/{id}/planos",
    "GET /convenios/{id}/planos/{idPlano}/subPlanos",
    "GET /carteiras", "POST /carteiras", "DELETE /carteiras/{id}",
    "GET /prestadores", "GET /agendas/v2", "POST /anexos/agendamento",
    "POST /anexos/upload", "GET /consultas/tipos", "GET /exames/perguntas",
    "GET /horarios/{id}/instrucoes", "POST /horarios/agendar",
    "POST /horarios/reagendar", "GET /agendamentos", "GET /agendamentos/{id}",
    "DELETE /agendamentos/{id}", "GET /exames/instrucaoGeral",
}


class GHFalsa:
    """Global Health falsa: cada rota responde (status, corpo, demora em segundos).

    `rotas_por_query` responde diferente por item de agendamento: (rota, idItemAgendamento).
    """

    def __init__(self, rotas):
        self.rotas = dict(rotas)
        self.rotas_por_query = {}
        self.pedidos = []
        gh = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _responder(self):
                url = urllib.parse.urlparse(self.path)
                caminho = url.path.removeprefix("/rest/whatsapp")
                query = urllib.parse.parse_qs(url.query)
                gh.pedidos.append((self.command, caminho, query, self.headers.get("Token")))
                rota = f"{self.command} {caminho}"
                item = (query.get("idItemAgendamento") or [None])[0]
                resposta = gh.rotas_por_query.get((rota, item)) or gh.rotas.get(rota, (404, {"erro": "rota"}, 0))
                status, corpo, demora = resposta
                if demora:
                    time.sleep(demora)
                dados = json.dumps(corpo).encode()
                try:
                    self.send_response(status)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(dados)))
                    self.end_headers()
                    self.wfile.write(dados)
                except (BrokenPipeError, ConnectionResetError):
                    pass

            do_GET = _responder
            do_POST = _responder
            do_DELETE = _responder

        self.servidor = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.servidor.daemon_threads = True
        self.base = f"http://127.0.0.1:{self.servidor.server_address[1]}/rest/whatsapp"
        threading.Thread(target=self.servidor.serve_forever, daemon=True).start()

    def fechar(self):
        self.servidor.shutdown()
        self.servidor.server_close()


def lista(*itens):
    return {"conteudo": list(itens), "paginaAnterior": "", "paginaSeguinte": ""}


def rotas_cheias():
    """A homologação de 16/11/2026, com nomes de catálogo e a sonda inventada."""
    return {
        "GET /pessoas": (200, {"id": 1681, "cpf": CPF_SONDA, "nome": NOME_SONDA,
                               "dataNascimento": "1990-01-01", "telefone": TELEFONE_SONDA}, 0),
        "GET /carteiras": (200, lista(), 0),
        "GET /consultas": (200, lista({"id": 1843, "nome": "Consulta Cardiologica",
                                       "bloqueado": False, "ordem": 1}), 0),
        "GET /prestadores": (200, lista(*[{"id": i, "nome": n, "ordem": k} for k, (i, n) in enumerate(
            [(21, "Amanda"), (51, "Charles"), (140, "Norvandia"), (160, "Ricardo")], 1)]), 0),
        "GET /convenios": (200, lista({"id": 8, "nome": "Unimed Do Brasil", "particular": False, "ordem": 1},
                                      {"id": 3, "nome": "Particular", "particular": True, "ordem": 2}), 0),
        "GET /convenios/3/planos": (200, lista({"id": 2, "nome": "Particular Apartamento", "ordem": 1},
                                               {"id": 1, "nome": "Particular Enfermaria", "ordem": 2}), 0),
        "GET /convenios/3/planos/2/subPlanos": (200, lista(), 0),
        "GET /agendas/v2": (200, {"dataInicial": "2026-11-26", "dataFinal": "2026-12-09",
                                  "dataPaginaSeguinte": None, "diasPesquisados": 14, "agendas": [
                                      {"idUnidade": 1, "nomeUnidade": "Hospital", "prestadores": [
                                          {"idPrestador": 160, "nomePrestadorRecurso": "Ricardo",
                                           "horarios": [{"idHorario": 68754, "descricaoHorario": "26/Nov 09:15",
                                                         "idAgenda": 2859, "ordem": 1}]}]}]}, 0),
        "GET /consultas/tipos": (200, [{"id": 15, "nome": "CONSULTA SUBSEQUENTE", "ordem": 1},
                                       {"id": 1, "nome": "PRIMEIRA CONSULTA", "ordem": 2}], 0),
        "GET /horarios/68754/instrucoes": (500, {"mensagens": [{"tipo": "ERROR", "texto": "Erro interno"}]}, 0),
        "POST /anexos/agendamento": (200, [], 0),
        "GET /exames": (200, lista(), 0),
        "GET /agendamentos": (200, lista(), 0),
    }


@pytest.fixture
def historico(tmp_path):
    return tmp_path / "global-health" / "ana.jsonl"


def rodar(*args, base=None, historico=None, timeout=None, prazo=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GH_")}
    env["GH_TOKEN_HOMOLOG"] = TOKEN_FALSO
    if base:
        env["GH_MAPA_BASE"] = base
    if historico:
        env["PEDROOS_GLOBAL_HEALTH"] = str(historico)
    if timeout is not None:
        env["GH_MAPA_TIMEOUT"] = str(timeout)
    if prazo is not None:
        env["GH_MAPA_PRAZO"] = str(prazo)
    r = subprocess.run([sys.executable, str(COMANDO), *args], capture_output=True, text=True,
                       env=env, timeout=60)
    return r


def saida(r):
    assert r.stdout, f"sem saída (stderr: {r.stderr})"
    return json.loads(r.stdout)


def capacidades(mapa):
    return [c for caminho in mapa["caminhos"] for c in caminho["capacidades"]]


# Critério 1: o mapa


def test_mapa_traz_todas_as_capacidades_do_contrato_com_a_ficha_completa(historico):
    r = rodar("mapa", historico=historico)
    assert r.returncode == 0, r.stderr
    mapa = saida(r)

    assert [c["id"] for c in mapa["caminhos"]] == ["paciente", "consulta", "exame", "gestao"]
    caps = capacidades(mapa)
    assert {c["chamada"] for c in caps} == CHAMADAS_DO_CONTRATO

    campos = {"id", "caminho", "ordem", "chamada", "tipo", "promessa", "ferramenta_ana",
              "ligada", "chamada_pelo_prompt", "links", "card", "ultimo_estado"}
    for c in caps:
        assert campos <= set(c), (c["id"], campos - set(c))
        assert c["tipo"] in ("leitura", "escrita")
        assert c["promessa"]
        assert c["links"], c["id"]

    por_chamada = {}
    for c in caps:
        por_chamada.setdefault(c["chamada"], []).append(c)
    horarios = por_chamada["GET /agendas/v2"][0]
    assert horarios["ferramenta_ana"] == "consultar_horarios_livres"
    assert horarios["ligada"] is True and horarios["chamada_pelo_prompt"] is True
    cadastro = por_chamada["POST /pessoas"][0]
    assert cadastro["ferramenta_ana"] == "cadastrar_paciente"
    assert cadastro["ligada"] is False and cadastro["tipo"] == "escrita"
    exames = por_chamada["GET /exames"][0]
    assert exames["ferramenta_ana"] is None and exames["ligada"] is False
    assert {c["ferramenta_ana"] for c in por_chamada["GET /pessoas"]} == {
        "buscar_paciente_por_cpf", "buscar_paciente_por_telefone"}
    assert por_chamada["POST /horarios/agendar"][0]["tipo"] == "escrita"
    assert por_chamada["DELETE /agendamentos/{id}"][0]["tipo"] == "escrita"
    for caminho in mapa["caminhos"]:
        ordens = [c["ordem"] for c in caminho["capacidades"]]
        assert ordens == sorted(ordens) and len(set(ordens)) == len(ordens)


# Critério 5: a semente do Histórico


def test_historico_nasce_com_as_tres_execucoes_de_semente_marcadas_como_registro_de_sessao(historico):
    mapa = saida(rodar("mapa", historico=historico))
    saida(rodar("mapa", historico=historico))  # o segundo uso não planta de novo

    linhas = [json.loads(l) for l in historico.read_text().splitlines() if l.strip()]
    assert [l["data"][:10] for l in linhas] == ["2026-09-08", "2026-11-15", "2026-11-16"]
    assert all(l["registro_de_sessao"] is True and l["quem"] == "sessao" for l in linhas)

    assert [e["data"][:10] for e in mapa["historico"]] == ["2026-09-08", "2026-11-15", "2026-11-16"]
    set_08, nov_15, nov_16 = (e["numeros"] for e in mapa["historico"])
    assert set_08["convenios"] == 33 and set_08["horarios_14_dias"] == 3
    assert set_08["escritas"]["agendar"]["status"] == 417
    assert "convenios: fora do ar" in nov_15["erros"] and "horarios: fora do ar" in nov_15["erros"]
    assert nov_16["convenios"] == 25 and nov_16["horarios_14_dias"] == 1
    assert nov_16["ultimo_horario"] == "26/11" and nov_16["exames_publicados"] == 0
    assert nov_16["escritas"]["agendar"]["status"] == 417

    agendar = next(c for c in capacidades(mapa) if c["id"] == "agendar")
    assert agendar["ultimo_estado"]["status"] == 417
    assert agendar["ultimo_estado"]["cor"] == "vermelho"
    assert agendar["ultimo_estado"]["registro_de_sessao"] is True
    assert agendar["ultimo_estado"]["data"].startswith("2026-11-16")


# O Entendimento: cada capacidade explicada e as Cadeias A a F (issue #90, ADR-0038)

ESTADOS_DE_FALHA = {"vazio", "erro", "fora_do_ar", "bloqueado"}
CATALOGO = RAIZ / "ana" / "api-mv" / "mapa-gh.json"


def test_mapa_explica_por_que_cada_capacidade_e_essencial_de_onde_vem_e_por_que_falha(historico):
    caps = capacidades(saida(rodar("mapa", historico=historico)))
    assert len(caps) == 24

    for c in caps:
        assert isinstance(c.get("essencial"), str) and c["essencial"].strip(), c["id"]
        assert isinstance(c.get("depende_de"), list), c["id"]
        origem = c.get("origem_soul") or {}
        assert origem.get("tabela", "").strip() and origem.get("tela", "").strip(), c["id"]
        falha = c.get("falha") or {}
        assert set(falha) == ESTADOS_DE_FALHA, (c["id"], set(falha))
        assert all(isinstance(t, str) and t.strip() for t in falha.values()), c["id"]


def test_origem_no_soul_tem_selo_provado_ou_hipotese_e_todo_provado_cita_a_fonte(historico):
    caps = {c["id"]: c for c in capacidades(saida(rodar("mapa", historico=historico)))}

    for c in caps.values():
        origem = c["origem_soul"]
        assert origem["selo"] in ("provado", "hipotese"), c["id"]
        if origem["selo"] == "provado":
            assert isinstance(origem.get("fonte"), str) and origem["fonte"].strip(), c["id"]

    # o botão do médico na tela do Painel publica o médico: medido em 26/08/2026 (cadeias-gh.md)
    assert caps["prestadores"]["origem_soul"]["selo"] == "provado"
    assert "cadeias-gh.md" in caps["prestadores"]["origem_soul"]["fonte"]
    # de onde o /agendas/v2 tira o horário livre ainda é pergunta ao TI
    assert caps["horarios"]["origem_soul"]["selo"] == "hipotese"


def test_toda_dependencia_aponta_para_uma_capacidade_que_existe_e_diz_o_dado_que_passa(historico):
    caps = {c["id"]: c for c in capacidades(saida(rodar("mapa", historico=historico)))}

    for c in caps.values():
        for dep in c["depende_de"]:
            assert set(dep) == {"capacidade", "dado"}, (c["id"], dep)
            assert dep["capacidade"] in caps and dep["capacidade"] != c["id"], (c["id"], dep)
            assert dep["dado"].strip(), (c["id"], dep)

    # só as portas de entrada não dependem de ninguém: o resto recebe um dado de outra capacidade
    assert {i for i, c in caps.items() if not c["depende_de"]} == {
        "pessoa_por_cpf", "pessoa_por_telefone", "especialidades", "exames"}
    # o /agendas/v2 exige os três ids (cadeias-gh.md, 26/08/2026)
    horarios = {d["capacidade"]: d["dado"] for d in caps["horarios"]["depende_de"]}
    assert set(horarios) == {"especialidades", "convenios", "planos"}
    assert "idItemAgendamento" in horarios["especialidades"]
    assert "idConvenio" in horarios["convenios"] and "idPlano" in horarios["planos"]


def test_mapa_devolve_as_cadeias_a_a_f_que_cobrem_todas_as_capacidades(historico):
    mapa = saida(rodar("mapa", historico=historico))
    ids = {c["id"] for c in capacidades(mapa)}

    cadeias = mapa["cadeias"]
    assert [c["id"] for c in cadeias] == ["A", "B", "C", "D", "E", "F"]
    for cadeia in cadeias:
        assert cadeia["nome"].strip() and cadeia["historia"].strip(), cadeia["id"]
        assert cadeia["capacidades"] and set(cadeia["capacidades"]) <= ids, cadeia["id"]
    assert set().union(*(c["capacidades"] for c in cadeias)) == ids
    por_id = {c["id"]: c["capacidades"] for c in cadeias}
    assert por_id["B"] == ["pessoa_por_cpf", "carteiras", "listar_agendamentos"]
    assert por_id["D"][0] == "especialidades" and por_id["D"][-1] == "agendar"
    assert por_id["F"] == ["listar_agendamentos", "detalhe_agendamento", "reagendar", "cancelar"]


def textos(valor):
    if isinstance(valor, dict):
        return [t for v in valor.values() for t in textos(v)]
    if isinstance(valor, list):
        return [t for v in valor for t in textos(v)]
    return [valor] if isinstance(valor, str) else []


def test_textos_do_entendimento_nao_tem_dado_de_paciente_nem_travessao():
    cat = json.loads(CATALOGO.read_text(encoding="utf-8"))
    novos = textos(cat["cadeias"]) + [t for c in cat["capacidades"] for campo in (
        "essencial", "depende_de", "origem_soul", "falha") for t in textos(c[campo])]

    assert len(novos) > 24 * 7
    for texto in novos:
        assert not varrer(texto), (texto, varrer(texto))
        assert "\u2014" not in texto and "\u2013" not in texto, texto


@pytest.fixture
def gh():
    falsa = GHFalsa(rotas_cheias())
    yield falsa
    falsa.fechar()


# Critério 2: testar


def test_testar_uma_leitura_cheia_devolve_status_tempo_contagem_e_nomes(gh, historico):
    r = rodar("testar", "especialidades", base=gh.base, historico=historico)
    assert r.returncode == 0, r.stderr
    res = saida(r)
    assert res["capacidade"] == "especialidades"
    assert res["estado"] == "ok" and res["cor"] == "verde"
    assert res["status"] == 200
    assert isinstance(res["tempo_ms"], int)
    assert res["contagem"] == 1
    assert res["nomes"] == ["Consulta Cardiologica"]
    assert res["faltou"] is None
    assert gh.pedidos[0][3] == TOKEN_FALSO


def test_testar_mostra_no_maximo_cinco_nomes(gh, historico):
    gh.rotas["GET /consultas"] = (200, lista(*[{"id": i, "nome": f"Consulta {i}", "bloqueado": False, "ordem": i}
                                                for i in range(1, 8)]), 0)
    res = saida(rodar("testar", "especialidades", base=gh.base, historico=historico))
    assert res["contagem"] == 7
    assert res["nomes"] == ["Consulta 1", "Consulta 2", "Consulta 3", "Consulta 4", "Consulta 5"]


def test_testar_uma_lista_vazia_diz_o_que_faltou(gh, historico):
    res = saida(rodar("testar", "exames", base=gh.base, historico=historico))
    assert res["estado"] == "vazio" and res["cor"] == "amarelo"
    assert res["status"] == 200 and res["contagem"] == 0 and res["nomes"] == []
    assert res["faltou"]


def test_testar_um_500_vem_vermelho_com_a_mensagem_da_global_health(gh, historico):
    res = saida(rodar("testar", "instrucoes_horario", base=gh.base, historico=historico))
    assert res["estado"] == "erro" and res["cor"] == "vermelho"
    assert res["status"] == 500
    assert res["faltou"] == "Erro interno"


def test_testar_um_417_vem_vermelho_com_a_regra_de_negocio(gh, historico):
    gh.rotas["GET /carteiras"] = (417, {"mensagens": [{"tipo": "ERROR", "texto": "Regra de negócio recusou"}]}, 0)
    res = saida(rodar("testar", "carteiras", base=gh.base, historico=historico))
    assert res["estado"] == "erro" and res["status"] == 417
    assert res["faltou"] == "Regra de negócio recusou"


def test_testar_uma_escrita_recusa_sem_chamar_e_devolve_o_ultimo_registro(gh, historico):
    r = rodar("testar", "agendar", base=gh.base, historico=historico)
    assert r.returncode == 0, r.stderr
    res = saida(r)
    assert res["recusado"] is True
    assert res["ultimo_registro"]["status"] == 417
    assert res["ultimo_registro"]["data"].startswith("2026-11-16")
    assert res["ultimo_registro"]["registro_de_sessao"] is True
    assert gh.pedidos == []


# Critério 3: rodada


def pedidos_de(gh, caminho):
    return [p for p in gh.pedidos if p[1] == caminho]


def test_rodada_monta_os_ids_ao_vivo_e_nao_de_memoria(gh, historico):
    rotas = gh.rotas
    # a primeira especialidade não tem médico publicado: a cadeia segue pela que tem
    rotas["GET /consultas"] = (200, lista({"id": 1999, "nome": "Consulta Alergologista", "bloqueado": False,
                                           "ordem": 1},
                                          {"id": 2001, "nome": "Consulta Dermatologica", "bloqueado": False,
                                           "ordem": 2}), 0)
    prestadores = rotas.pop("GET /prestadores")
    gh.rotas_por_query = {("GET /prestadores", "1999"): (200, lista(), 0),
                          ("GET /prestadores", "2001"): prestadores}
    rotas["GET /convenios"] = (200, lista({"id": 8, "nome": "Unimed Do Brasil", "particular": False, "ordem": 1},
                                          {"id": 7, "nome": "Particular", "particular": True, "ordem": 2}), 0)
    rotas["GET /convenios/7/planos"] = (200, lista({"id": 9, "nome": "Particular Unico", "ordem": 1}), 0)
    rotas["GET /convenios/7/planos/9/subPlanos"] = (200, lista(), 0)
    rotas["GET /agendas/v2"][1]["agendas"][0]["prestadores"][0]["horarios"][0].update(idHorario=777, idAgenda=55)
    rotas["GET /horarios/777/instrucoes"] = rotas.pop("GET /horarios/68754/instrucoes")

    r = rodar("rodada", base=gh.base, historico=historico)
    assert r.returncode == 0, r.stderr

    assert [p[2]["idItemAgendamento"] for p in pedidos_de(gh, "/prestadores")] == [["1999"], ["2001"]]
    agenda = pedidos_de(gh, "/agendas/v2")[0][2]
    assert (agenda["idItemAgendamento"], agenda["idConvenio"], agenda["idPlano"]) == (["2001"], ["7"], ["9"])
    assert pedidos_de(gh, "/consultas/tipos")[0][2]["idAgenda"] == ["55"]
    assert pedidos_de(gh, "/horarios/777/instrucoes")
    assert saida(r)["execucao"]["ids"] == {"idItemAgendamento": 2001, "idConvenio": 7, "idPlano": 9,
                                           "idHorario": 777, "idAgenda": 55}


def test_rodada_grava_uma_execucao_com_os_numeros_e_nao_escreve_nada(gh, historico):
    r = rodar("rodada", "--quem", "botao", base=gh.base, historico=historico)
    assert r.returncode == 0, r.stderr
    execucao = saida(r)["execucao"]

    assert execucao["quem"] == "botao" and execucao["registro_de_sessao"] is False
    assert isinstance(execucao["duracao_ms"], int)
    n = execucao["numeros"]
    assert n["especialidades_publicadas"] == 1
    assert n["exames_publicados"] == 0
    assert n["medicos_por_especialidade"] == {"Consulta Cardiologica": 4}
    assert n["especialidade_da_cadeia"] == "Consulta Cardiologica"
    assert n["convenios"] == 2
    assert n["planos"] == 2
    assert n["horarios_14_dias"] == 1
    assert n["ultimo_horario"] == "26/11"
    assert n["escritas"]["agendar"]["status"] == 417
    assert n["escritas"]["agendar"]["data"].startswith("2026-11-16")
    assert "instrucoes_horario: HTTP 500" in n["erros"]

    linhas = [json.loads(l) for l in historico.read_text().splitlines() if l.strip()]
    assert len(linhas) == 4 and linhas[-1]["id"] == execucao["id"]
    assert linhas[-1]["resultados"]["especialidades"]["estado"] == "ok"

    escritas = {"POST /pessoas", "POST /carteiras", "DELETE /carteiras", "POST /horarios/agendar",
                "POST /horarios/reagendar", "POST /anexos/upload"}
    feitas = {f"{m} {c}" for m, c, _, _ in gh.pedidos}
    assert not feitas & escritas
    assert all(m == "GET" or c == "/anexos/agendamento" for m, c, _, _ in gh.pedidos)


def test_ultimo_horario_e_a_data_mais_distante_entre_todos_os_medicos(gh, historico):
    # o /agendas/v2 separa por unidade e prestador: o último item não é a data mais distante
    gh.rotas["GET /agendas/v2"] = (200, {"dataInicial": "2026-09-22", "dataFinal": "2026-10-05",
                                         "diasPesquisados": 14, "agendas": [
                                             {"idUnidade": 1, "nomeUnidade": "Hospital", "prestadores": [
                                                 {"idPrestador": 140, "nomePrestadorRecurso": "Norvandia",
                                                  "horarios": [{"idHorario": 1, "descricaoHorario": "24/Sep 08:00",
                                                                "idAgenda": 10, "ordem": 1},
                                                               {"idHorario": 2, "descricaoHorario": "29/Sep 08:00",
                                                                "idAgenda": 10, "ordem": 2}]},
                                                 {"idPrestador": 21, "nomePrestadorRecurso": "Amanda",
                                                  "horarios": [{"idHorario": 3, "descricaoHorario": "25/Sep 10:00",
                                                                "idAgenda": 11, "ordem": 1}]}]}]}, 0)
    gh.rotas["GET /horarios/1/instrucoes"] = (200, {}, 0)

    n = saida(rodar("rodada", base=gh.base, historico=historico))["execucao"]["numeros"]
    assert n["horarios_14_dias"] == 3
    assert n["ultimo_horario"] == "29/09"


def test_ultimo_horario_atravessa_a_virada_do_ano(gh, historico):
    gh.rotas["GET /agendas/v2"] = (200, {"dataInicial": "2026-12-28", "dataFinal": "2027-01-10",
                                         "diasPesquisados": 14, "agendas": [
                                             {"idUnidade": 1, "nomeUnidade": "Hospital", "prestadores": [
                                                 {"idPrestador": 140, "nomePrestadorRecurso": "Norvandia",
                                                  "horarios": [{"idHorario": 1, "descricaoHorario": "05/Jan 08:00",
                                                                "idAgenda": 10, "ordem": 1}]},
                                                 {"idPrestador": 21, "nomePrestadorRecurso": "Amanda",
                                                  "horarios": [{"idHorario": 3, "descricaoHorario": "30/Dec 10:00",
                                                                "idAgenda": 11, "ordem": 1}]}]}]}, 0)
    gh.rotas["GET /horarios/1/instrucoes"] = (200, {}, 0)

    n = saida(rodar("rodada", base=gh.base, historico=historico))["execucao"]["numeros"]
    assert n["ultimo_horario"] == "05/01"


def test_medicos_de_todas_as_especialidades_publicadas_sem_corte(gh, historico):
    # 12 especialidades publicadas; só a 12ª tem médico
    gh.rotas["GET /consultas"] = (200, lista(*[{"id": 3000 + k, "nome": f"Consulta {k:02d}", "bloqueado": False,
                                                "ordem": k} for k in range(1, 13)]), 0)
    prestadores = gh.rotas.pop("GET /prestadores")
    gh.rotas_por_query = {("GET /prestadores", str(3000 + k)): (200, lista(), 0) for k in range(1, 12)}
    gh.rotas_por_query[("GET /prestadores", "3012")] = prestadores

    r = rodar("rodada", base=gh.base, historico=historico)
    assert r.returncode == 0, r.stderr
    execucao = saida(r)["execucao"]
    n = execucao["numeros"]
    assert len(pedidos_de(gh, "/prestadores")) == 12
    assert len(n["medicos_por_especialidade"]) == 12
    assert n["medicos_por_especialidade"]["Consulta 12"] == 4
    assert execucao["resultados"]["prestadores"]["contagem"] == 4
    assert n["especialidade_da_cadeia"] == "Consulta 12"
    assert execucao["ids"]["idItemAgendamento"] == 3012


def test_rodada_devolve_a_diferenca_contra_a_execucao_anterior(gh, historico):
    primeira = saida(rodar("rodada", base=gh.base, historico=historico))
    # contra a semente de 16/11: 25 convênios lá, 2 aqui; horário igual (1)
    assert primeira["anterior"] == "2026-11-16-sessao"
    assert primeira["diferenca"]["numeros"]["convenios"] == {"antes": 25, "depois": 2}
    assert "horarios_14_dias" not in primeira["diferenca"]["numeros"]

    gh.rotas["GET /agendas/v2"] = (200, {"diasPesquisados": 14, "agendas": []}, 0)
    segunda = saida(rodar("rodada", base=gh.base, historico=historico))
    assert segunda["anterior"] == primeira["execucao"]["id"]
    assert segunda["diferenca"]["numeros"]["horarios_14_dias"] == {"antes": 1, "depois": 0}
    assert segunda["diferenca"]["estados"]["horarios"] == {"antes": "ok", "depois": "vazio"}
    assert "convenios" not in segunda["diferenca"]["numeros"]

    mapa = saida(rodar("mapa", historico=historico))
    assert mapa["historico"][-1]["diferenca"]["numeros"]["horarios_14_dias"] == {"antes": 1, "depois": 0}
    horarios = next(c for c in capacidades(mapa) if c["id"] == "horarios")
    assert horarios["ultimo_estado"]["estado"] == "vazio" and horarios["ultimo_estado"]["cor"] == "amarelo"


# Critério 4: Global Health parada


def test_testar_com_a_global_health_demorando_devolve_fora_do_ar_dentro_do_tempo_limite(gh, historico):
    gh.rotas["GET /consultas"] = (200, lista(), 4)
    t0 = time.monotonic()
    r = rodar("testar", "especialidades", base=gh.base, historico=historico, timeout=1)
    assert time.monotonic() - t0 < 3.5
    assert r.returncode == 0, r.stderr
    res = saida(r)
    assert res["estado"] == "fora_do_ar" and res["cor"] == "vermelho"
    assert "fora do ar" in res["faltou"]


def test_testar_com_a_global_health_desligada_devolve_fora_do_ar(historico):
    falsa = GHFalsa({})
    base = falsa.base
    falsa.fechar()
    res = saida(rodar("testar", "exames", base=base, historico=historico, timeout=1))
    assert res["estado"] == "fora_do_ar"


def test_rodada_com_tudo_travado_termina_no_prazo_e_registra_fora_do_ar(gh, historico):
    gh.rotas = {k: (s, c, 4) for k, (s, c, _) in gh.rotas.items()}
    t0 = time.monotonic()
    r = rodar("rodada", base=gh.base, historico=historico, timeout=1, prazo=2)
    assert time.monotonic() - t0 < 6
    assert r.returncode == 0, r.stderr
    execucao = saida(r)["execucao"]
    assert "pessoa_por_cpf: fora do ar" in execucao["numeros"]["erros"]
    assert "especialidades: fora do ar" in execucao["numeros"]["erros"]
    assert execucao["resultados"]["exames"]["estado"] == "fora_do_ar"


# Critério 6: produção recusada e varredura de dado sensível

PRODUCAO = "https://whatsapp.agenda.globalhealth.mv/rest/whatsapp"


@pytest.mark.parametrize("uso", [("testar", "especialidades"), ("rodada",), ("cadeia", "D")])
def test_endereco_de_producao_e_recusado_sem_tocar_o_historico(uso, historico):
    saida(rodar("mapa", historico=historico))
    antes = historico.read_text()
    r = rodar(*uso, base=PRODUCAO, historico=historico)
    assert r.returncode == 2
    assert "produção" in saida(r)["erro"]
    assert historico.read_text() == antes


def test_endereco_fora_da_homologacao_tambem_e_recusado(historico):
    r = rodar("testar", "especialidades", base="https://outro.exemplo.com/rest/whatsapp", historico=historico)
    assert r.returncode == 2 and "recusado" in saida(r)["erro"]


def varrer(texto):
    """Reprova CPF (cru ou formatado), nome e telefone da sonda e o token."""
    achados = [s for s in (CPF_SONDA, NOME_SONDA, TELEFONE_SONDA, TOKEN_FALSO) if s in texto]
    achados += re.findall(r"\b\d{11}\b|\d{3}\.\d{3}\.\d{3}-\d{2}", texto)
    return achados


def test_varredura_reprova_cpf_nome_de_paciente_e_token_na_saida(gh, historico):
    vazamento = f"Paciente {NOME_SONDA}, CPF {CPF_SONDA} (663.011.027-70), token {TOKEN_FALSO}"
    gh.rotas["GET /carteiras"] = (417, {"mensagens": [{"tipo": "ERROR", "texto": vazamento}]}, 0)
    gh.rotas["GET /agendamentos"] = (200, lista({"id": 11191, "especialidadeExame": "CARDIOLOGIA",
                                                 "nomePaciente": NOME_SONDA, "cpf": CPF_SONDA}), 0)
    gh.rotas["GET /agendamentos/11191"] = (500, {"mensagemErro": f"falhou para {NOME_SONDA}"}, 0)

    saidas = [rodar("testar", c, base=gh.base, historico=historico).stdout
              for c in ("pessoa_por_cpf", "pessoa_por_telefone", "carteiras", "detalhe_agendamento")]
    saidas.append(rodar("rodada", base=gh.base, historico=historico).stdout)
    saidas.append(rodar("mapa", historico=historico).stdout)
    saidas.append(historico.read_text())

    assert "CARDIOLOGIA" in saidas[4]  # a varredura olha uma saída que tem conteúdo
    for texto in saidas:
        assert texto and not varrer(texto), varrer(texto)


# Issue #93: pedido, cobrança, estudos e o que falta cadastrar no `mapa`.
# O `mapa` lê o card no GitHub pelo `gh`; aqui um `gh` falso no PATH responde.

GH_FALSO = """#!{python}
import json, os, sys, time
dados = json.loads(open(os.environ["FALSO_GITHUB"], encoding="utf-8").read())
time.sleep(dados.get("demora", 0))
args = sys.argv[1:]
if args[:2] != ["issue", "view"]:
    sys.exit(2)
issue = dados.get("issues", {{}}).get(args[2].lstrip("#"))
if issue is None:
    print("could not resolve to an issue", file=sys.stderr)
    sys.exit(1)
print(json.dumps(issue))
"""

COMUNICACAO_5 = """## Contexto

Texto.

## Comunicação (ADR-0036)

Para quem: o analista de TI do hospital.
Pedido enviado: 16/nov/2026, por WhatsApp, no grupo, marcando o analista.
Como saber que acabou: `GET /exames` devolve pelo menos um item com agenda.

## Critérios
"""


@pytest.fixture(autouse=True)
def github_falso(tmp_path, monkeypatch):
    """Nenhum teste fala com o GitHub de verdade: o `gh` do PATH é o falso."""
    pasta = tmp_path / "bin-github"
    pasta.mkdir()
    gh_falso = pasta / "gh"
    gh_falso.write_text(GH_FALSO.format(python=sys.executable), encoding="utf-8")
    gh_falso.chmod(0o755)
    dados = tmp_path / "github.json"
    dados.write_text(json.dumps({"issues": {}}), encoding="utf-8")
    monkeypatch.setenv("PATH", f"{pasta}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("FALSO_GITHUB", str(dados))

    def responder(issues, demora=0):
        dados.write_text(json.dumps({"issues": issues, "demora": demora}), encoding="utf-8")
    return responder


def cap(mapa, cap_id):
    return next(c for c in capacidades(mapa) if c["id"] == cap_id)


def test_capacidade_com_card_traz_envio_dias_e_cobranca(github_falso, historico):
    github_falso({"5": {"number": 5, "state": "OPEN", "body": COMUNICACAO_5,
                        "title": "Perguntar ao TI do hospital: agenda de exame no SoulMV de teste"}})
    mapa = saida(rodar("mapa", historico=historico))

    pedido = cap(mapa, "exames")["pedido"]
    hoje = datetime.now(ZoneInfo("America/Sao_Paulo")).date()
    dias = (hoje - date(2026, 11, 16)).days
    assert pedido["issue"] == "#5"
    assert pedido["titulo"] == "Perguntar ao TI do hospital: agenda de exame no SoulMV de teste"
    assert pedido["enviado_em"] == "2026-11-16"
    assert pedido["dias"] == dias
    linhas = pedido["cobranca"].splitlines()
    assert linhas[0].startswith("Fala")
    assert linhas[-1] == "Qualquer coisa me chama."
    assert "16/11" in pedido["cobranca"] and "agenda de exame no SoulMV de teste" in pedido["cobranca"]
    assert f"{dias} dias" in pedido["cobranca"]
    assert "Perguntar ao TI" not in pedido["cobranca"]
    assert all(len(linha) <= 60 for linha in linhas)


def test_cobranca_nao_tem_travessao_nem_dado_de_paciente(github_falso, historico):
    titulo = (f"Perguntar ao TI do hospital: agenda da sonda {CPF_SONDA} \u2014 telefone "
              f"{TELEFONE_SONDA} \u2013 CPF 663.011.027-70")
    github_falso({"5": {"number": 5, "state": "OPEN", "title": titulo, "body": COMUNICACAO_5}})
    mapa = saida(rodar("mapa", historico=historico))

    cobranca = cap(mapa, "exames")["pedido"]["cobranca"]
    assert "agenda da sonda" in cobranca  # a varredura olha uma cobrança que tem o assunto
    assert "\u2014" not in cobranca and "\u2013" not in cobranca
    assert not varrer(cobranca), varrer(cobranca)


def test_sem_resposta_do_github_no_prazo_o_pedido_sai_sem_dado(github_falso, historico, monkeypatch):
    github_falso({"5": {"number": 5, "state": "OPEN", "title": "Exames", "body": COMUNICACAO_5}}, demora=10)
    monkeypatch.setenv("MAPA_GITHUB_PRAZO", "1")

    inicio = time.monotonic()
    r = rodar("mapa", historico=historico)
    gasto = time.monotonic() - inicio

    assert r.returncode == 0, r.stderr
    mapa = saida(r)
    assert gasto < 6
    assert cap(mapa, "exames")["pedido"] == {"sem_dado": True}
    assert cap(mapa, "agendar")["pedido"] == {"sem_dado": True}
    assert len(capacidades(mapa)) == 24


def test_capacidade_vermelha_sem_card_traz_falta_abrir_pedido(historico):
    mapa = saida(rodar("mapa", historico=historico))

    instrucoes = cap(mapa, "instrucoes_horario")  # semente de 16/11: HTTP 500, sem card
    assert instrucoes["card"] is None and instrucoes["ultimo_estado"]["cor"] == "vermelho"
    assert instrucoes["pedido"] == {"falta_abrir": True}
    cpf = cap(mapa, "pessoa_por_cpf")  # sem card e não vermelha: nada a pedir
    assert cpf["card"] is None and cpf["ultimo_estado"]["cor"] != "vermelho"
    assert cpf["pedido"] is None


def test_estudos_saem_em_trechos_com_titulo_e_a_lista_do_que_falta_cadastrar(historico):
    mapa = saida(rodar("mapa", historico=historico))

    estudos = mapa["estudos"]
    assert {e["fonte"] for e in estudos} == {"ana/api-mv/cadeias-gh.md",
                                             "ana/api-mv/perguntas-global-health.md"}
    assert all(set(e) == {"fonte", "titulo", "texto"} and e["titulo"] and e["texto"] for e in estudos)
    titulos = [e["titulo"] for e in estudos]
    assert "Cadeia D: agendar consulta (a vitrine, bloqueada no elo 1)" in titulos
    assert "Perguntas para o TI do hospital (esquemas MVBIKE e MVINTEGRA)" in titulos
    assert not any(t.startswith("#") for t in titulos)
    cadeia_e = next(e for e in estudos if e["titulo"].startswith("Cadeia E"))
    assert "Cadeia F" not in cadeia_e["texto"]

    # Semente de 16/11: exames vazio (amarelo), agendar 417 (vermelho), especialidades ok (verde).
    falta = {f["capacidade"]: f for f in mapa["falta_cadastrar"]}
    assert {"exames", "agendar"} <= set(falta)
    assert "especialidades" not in falta and "instrucoes_horario" not in falta
    for item in mapa["falta_cadastrar"]:
        assert set(item) == {"capacidade", "o_que", "onde"} and item["o_que"]
        assert item["onde"] in ("SoulMV", "Painel GH", "SoulMV e Painel GH")
        assert cap(mapa, item["capacidade"])["ultimo_estado"]["cor"] in ("amarelo", "vermelho")
    assert falta["agendar"]["onde"] == "SoulMV"


# Issue #91: o uso `cadeia <A-F>` roda uma cadeia elo a elo, sem tocar o Histórico (ADR-0038).

CADEIA_D = ["especialidades", "prestadores", "convenios", "planos", "horarios", "instrucoes_horario",
            "tipos_consulta", "agendar"]


def test_cadeia_d_passa_o_id_da_especialidade_adiante_e_devolve_um_resultado_por_elo(gh, historico):
    gh.rotas["GET /horarios/68754/instrucoes"] = (200, {"instrucoes": "Chegar 15 minutos antes"}, 0)

    r = rodar("cadeia", "D", base=gh.base, historico=historico)
    assert r.returncode == 0, r.stderr
    res = saida(r)

    assert res["cadeia"] == "D" and res["nome"] == "Agendar consulta"
    assert res["parou_em"] is None and res["motivo"] is None
    assert [e["capacidade"] for e in res["elos"]] == CADEIA_D
    for elo in res["elos"]:
        assert {"capacidade", "chamada", "estado", "cor", "status", "tempo_ms", "contagem", "nomes",
                "faltou"} <= set(elo), elo["capacidade"]
    assert [e["estado"] for e in res["elos"][:-1]] == ["ok"] * 7
    assert res["elos"][0]["nomes"] == ["Consulta Cardiologica"]
    for caminho in ("/prestadores", "/convenios", "/agendas/v2", "/horarios/68754/instrucoes"):
        assert pedidos_de(gh, caminho)[0][2]["idItemAgendamento"] == ["1843"], caminho
    assert res["elos"][2]["especialidade_da_cadeia"] == "Consulta Cardiologica"


def test_cadeia_para_no_primeiro_elo_vazio_e_diz_qual_e_por_que(gh, historico):
    gh.rotas["GET /agendas/v2"] = (200, {"diasPesquisados": 14, "agendas": []}, 0)

    r = rodar("cadeia", "D", base=gh.base, historico=historico)
    assert r.returncode == 0, r.stderr
    res = saida(r)

    assert res["parou_em"] == "horarios"
    assert res["motivo"] == "nenhum horário livre nos próximos 14 dias"
    assert [e["capacidade"] for e in res["elos"]] == CADEIA_D[:5]
    assert res["elos"][-1]["estado"] == "vazio" and res["elos"][-1]["cor"] == "amarelo"
    assert not pedidos_de(gh, "/consultas/tipos") and not pedidos_de(gh, "/horarios/68754/instrucoes")


def test_cadeia_para_no_primeiro_elo_com_erro(gh, historico):
    res = saida(rodar("cadeia", "D", base=gh.base, historico=historico))

    assert res["parou_em"] == "instrucoes_horario"
    assert res["motivo"] == "Erro interno"
    assert res["elos"][-1]["estado"] == "erro" and res["elos"][-1]["status"] == 500
    assert not pedidos_de(gh, "/consultas/tipos")


def test_elo_de_escrita_no_meio_da_cadeia_nao_e_chamado_e_sai_bloqueado(gh, historico):
    r = rodar("cadeia", "A", base=gh.base, historico=historico)
    assert r.returncode == 0, r.stderr
    res = saida(r)

    assert [e["capacidade"] for e in res["elos"]] == [
        "pessoa_por_cpf", "cadastrar_paciente", "pessoa_por_telefone", "listar_agendamentos"]
    cadastro = res["elos"][1]
    assert cadastro["estado"] == "bloqueado" and cadastro["cor"] == "cinza"
    assert "escrita" in cadastro["faltou"]
    assert cadastro["chamada"] == "POST /pessoas"
    # a cadeia segue depois da escrita: a busca por telefone roda
    assert res["elos"][2]["estado"] == "ok"
    assert all(m == "GET" for m, _, _, _ in gh.pedidos)
    assert res["parou_em"] == "listar_agendamentos"  # a sonda não tem agendamento na Global Health falsa


def test_historico_nao_muda_depois_de_uma_cadeia(gh, historico, tmp_path):
    saida(rodar("mapa", historico=historico))
    antes = historico.read_text()
    gh.rotas["GET /horarios/68754/instrucoes"] = (200, {"instrucoes": "Chegar 15 minutos antes"}, 0)

    assert rodar("cadeia", "D", base=gh.base, historico=historico).returncode == 0
    assert historico.read_text() == antes

    novo = tmp_path / "sem-historico" / "ana.jsonl"
    assert rodar("cadeia", "B", base=gh.base, historico=novo).returncode == 0
    assert not novo.exists()


def test_cadeia_que_nao_existe_e_recusada_com_erro_claro(gh, historico):
    r = rodar("cadeia", "Z", base=gh.base, historico=historico)
    assert r.returncode == 2
    res = saida(r)
    assert res["erro"] == "cadeia desconhecida: Z"
    assert res["cadeias"] == ["A", "B", "C", "D", "E", "F"]
    assert gh.pedidos == []

    sem_letra = rodar("cadeia", base=gh.base, historico=historico)
    assert sem_letra.returncode == 2 and "cadeia <A-F>" in saida(sem_letra)["erro"]


# Achado de 01/12/2026: a rodada pegou Alergologia, a primeira especialidade, que não tem convênio,
# e a cadeia de consulta inteira ficou cinza. Cadeia e rodada usam a primeira que tem convênio.

CONVENIOS_CHEIOS = (200, lista({"id": 8, "nome": "Unimed Do Brasil", "particular": False, "ordem": 1},
                               {"id": 3, "nome": "Particular", "particular": True, "ordem": 2}), 0)


def duas_especialidades_a_primeira_sem_convenio(gh):
    gh.rotas["GET /consultas"] = (200, lista({"id": 1999, "nome": "Consulta Alergologista", "bloqueado": False,
                                              "ordem": 1},
                                             {"id": 2001, "nome": "Consulta Dermatologica", "bloqueado": False,
                                              "ordem": 2}), 0)
    gh.rotas.pop("GET /convenios")
    gh.rotas_por_query = {("GET /convenios", "1999"): (200, lista(), 0),
                          ("GET /convenios", "2001"): CONVENIOS_CHEIOS}


def test_cadeia_monta_a_primeira_especialidade_que_tem_convenio_e_diz_qual(gh, historico):
    duas_especialidades_a_primeira_sem_convenio(gh)

    res = saida(rodar("cadeia", "C", base=gh.base, historico=historico))

    convenios = next(e for e in res["elos"] if e["capacidade"] == "convenios")
    assert convenios["estado"] == "ok" and convenios["contagem"] == 2
    assert convenios["especialidade_da_cadeia"] == "Consulta Dermatologica"
    assert pedidos_de(gh, "/convenios/3/planos")[0][2]["idItemAgendamento"] == ["2001"]


def test_sem_especialidade_com_convenio_a_cadeia_para_no_elo_de_convenio(gh, historico):
    duas_especialidades_a_primeira_sem_convenio(gh)
    gh.rotas_por_query[("GET /convenios", "2001")] = (200, lista(), 0)

    res = saida(rodar("cadeia", "D", base=gh.base, historico=historico))

    assert res["parou_em"] == "convenios"
    assert res["motivo"] == "nenhuma especialidade publicada tem convênio"
    assert res["elos"][-1]["especialidade_da_cadeia"] is None
    assert not pedidos_de(gh, "/agendas/v2")


def test_rodada_usa_a_mesma_escolha_da_especialidade_com_convenio(gh, historico):
    duas_especialidades_a_primeira_sem_convenio(gh)  # as duas têm médico publicado

    execucao = saida(rodar("rodada", base=gh.base, historico=historico))["execucao"]

    assert execucao["numeros"]["especialidade_da_cadeia"] == "Consulta Dermatologica"
    assert execucao["numeros"]["convenios"] == 2
    assert execucao["ids"]["idItemAgendamento"] == 2001
    assert pedidos_de(gh, "/agendas/v2")[0][2]["idItemAgendamento"] == ["2001"]


# Revisão do PR #102: cada elo roda antes as leituras de que depende (as do `cadeia_ate`),
# marcadas como preparo. E e F não têm a busca por CPF, e a E não monta o idHorario.


def global_health_cheia(gh):
    gh.rotas["GET /horarios/68754/instrucoes"] = (200, {"instrucoes": "Chegar 15 minutos antes"}, 0)
    gh.rotas["POST /anexos/agendamento"] = (200, [{"id": 4, "nome": "Pedido médico"}], 0)
    gh.rotas["GET /exames"] = (200, lista({"id": 3001, "nome": "Ecocardiograma", "bloqueado": False}), 0)
    gh.rotas["GET /exames/perguntas"] = (200, lista({"id": 1, "descricao": "Está em jejum?"}), 0)
    gh.rotas["GET /exames/instrucaoGeral"] = (200, {"instrucoes": "Trazer exames anteriores"}, 0)
    gh.rotas["GET /agendamentos"] = (200, lista({"id": 11191, "especialidadeExame": "CARDIOLOGIA"}), 0)
    gh.rotas["GET /agendamentos/11191"] = (200, {"id": 11191, "especialidadeExame": "CARDIOLOGIA"}, 0)


def test_cadeia_e_roda_a_busca_por_cpf_e_o_horario_antes_e_chega_ao_fim_das_leituras(gh, historico):
    global_health_cheia(gh)

    r = rodar("cadeia", "E", base=gh.base, historico=historico)
    assert r.returncode == 0, r.stderr
    res = saida(r)

    assert res["parou_em"] is None and res["motivo"] is None
    da_cadeia = [e for e in res["elos"] if not e.get("preparo")]
    assert [e["capacidade"] for e in da_cadeia] == [
        "exames", "perguntas_exame", "instrucao_geral_exame", "anexos_exigidos", "enviar_anexo", "agendar"]
    assert [e["estado"] for e in da_cadeia[:4]] == ["ok"] * 4
    preparo = [e["capacidade"] for e in res["elos"] if e.get("preparo")]
    assert "pessoa_por_cpf" in preparo and "horarios" in preparo
    assert pedidos_de(gh, "/exames/perguntas")[0][2]["cpf"] == [CPF_SONDA]
    assert pedidos_de(gh, "/anexos/agendamento")
    assert all(m == "GET" or c == "/anexos/agendamento" for m, c, _, _ in gh.pedidos)


def test_cadeia_f_roda_a_busca_por_cpf_antes_e_chega_ao_fim_das_leituras(gh, historico):
    global_health_cheia(gh)

    r = rodar("cadeia", "F", base=gh.base, historico=historico)
    assert r.returncode == 0, r.stderr
    res = saida(r)

    assert res["parou_em"] is None and res["motivo"] is None
    assert [e["capacidade"] for e in res["elos"]] == [
        "pessoa_por_cpf", "listar_agendamentos", "detalhe_agendamento", "reagendar", "cancelar"]
    assert res["elos"][0]["preparo"] is True
    assert [e["estado"] for e in res["elos"][:3]] == ["ok"] * 3
    assert pedidos_de(gh, "/agendamentos/11191")
    assert all(m == "GET" for m, _, _, _ in gh.pedidos)


def test_preparo_sem_sonda_diz_que_a_busca_por_cpf_rodou_e_nao_achou(gh, historico):
    gh.rotas["GET /pessoas"] = (200, {}, 0)

    res = saida(rodar("cadeia", "F", base=gh.base, historico=historico))

    assert res["elos"][0]["capacidade"] == "pessoa_por_cpf" and res["elos"][0]["estado"] == "vazio"
    assert res["parou_em"] == "listar_agendamentos"
    assert pedidos_de(gh, "/pessoas")  # o motivo "a busca por CPF não achou" agora é verdade
