"""O runner da bancada confere o que a Ana gravou na ficha do contato (issue #79).

Na primeira tentativa do D4 (16/nov/2026), antes de o paciente dar nome e CPF, a
Ana gravou no contato um CPF de mentira e chamou `buscar_paciente_por_cpf` com
ele. O cenário novo confere, no fim da conversa, que a chave `cpf` do contato
ficou vazia (`confere.contato_sem`) e que a busca não rodou (`tools_proibidas`).
O contato é novo a cada cenário, então o que estiver preenchido nele foi a Ana
que gravou nesta conversa. O Chatwoot e a plataforma de verdade não entram no
teste: o Canal e o Trace são falsos, o `rodar_cenario` é o de verdade.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
SCRIPT = RAIZ / "ana" / "bancada" / "e2e.py"

_spec = importlib.util.spec_from_file_location("bancada_e2e_contato", SCRIPT)
e2e = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(e2e)

CENARIO = {"id": "X1", "titulo": "Sem CPF, sem busca",
           "turnos": [{"envie": "quero fazer uma reclamacao",
                       "tools_proibidas": ["buscar_paciente_por_cpf"]}],
           "confere": {"contato_sem": ["cpf"]}}

# o que a Ana gravou no contato na conversa 1286 (16/nov/2026), com o CPF trocado
GRAVADO_EM_1286 = {"cpf": "00000000000", "convenio": "não informado",
                   "nome_completo": "TESTE BANCADA ANA", "data_ultima_consulta": "2026-11-16"}


class CanalFalso:
    """O paciente e a API admin do Chatwoot, sem rede."""

    def __init__(self, atributos=None):
        self.atributos = atributos

    def link(self, conversa_id):
        return f"chatwoot/{conversa_id}"

    def abrir_conversa(self, nome):
        return "src", 1286

    def enviar(self, source_id, conversa_id, texto):
        pass

    def mensagens(self, source_id, conversa_id):
        return []

    def esperar_resposta(self, source_id, conversa_id, vistos):
        return ["Me passa seu nome completo e CPF?"]

    def notas_privadas(self, conversa_id):
        return []

    def etiquetas(self, conversa_id):
        return ["ouvidoria"]

    def estado(self, conversa_id):
        return "Novo Contato", "resolved", 137

    def atributos_do_contato(self, conversa_id):
        return self.atributos

    def resolver(self, conversa_id):
        return True


class TraceFalso:
    ligado = True

    def __init__(self, chamadas=()):
        self.chamadas = list(chamadas)

    def por_conversa(self, conversa_chatwoot, desde_iso):
        return self.chamadas

    def uso(self, desde_iso):
        return None


@pytest.fixture(autouse=True)
def sem_espera(monkeypatch):
    monkeypatch.setattr(e2e.time, "sleep", lambda s: None)


def rodar(canal, chamadas=(), cenario=CENARIO):
    return e2e.rodar_cenario(canal, TraceFalso(chamadas), json.loads(json.dumps(cenario)),
                             "capacidades.json")


def test_cpf_gravado_no_contato_sem_o_paciente_dar_reprova_o_cenario():
    r = rodar(CanalFalso(atributos=GRAVADO_EM_1286))
    assert r["veredito"] == "falhou"
    assert any(c["tipo"] == "contato sem" and c["esperado"] == "cpf" and c["ok"] is False
               for c in r["conferencias"])


def test_contato_sem_cpf_passa_e_a_conversa_gravada_nao_leva_valor_nenhum():
    sem_cpf = {"nome_completo": "Teste Bancada Ana", "cpf": ""}
    r = rodar(CanalFalso(atributos=sem_cpf))
    assert r["veredito"] == "passou", r["falhas"]
    assert r["fim"]["contato_preenchido"] == ["nome_completo"]
    assert "Teste Bancada Ana" not in json.dumps(r["fim"], ensure_ascii=False)


def test_contato_que_nao_deu_para_ler_sai_nao_conferido_e_nao_reprova():
    r = rodar(CanalFalso(atributos=None))
    assert r["veredito"] == "passou", r["falhas"]
    assert any(c["tipo"] == "contato sem" and c["ok"] is None for c in r["conferencias"])


def test_cenario_sem_contato_sem_nao_le_o_contato():
    class CanalSemLeitura(CanalFalso):
        def atributos_do_contato(self, conversa_id):
            raise AssertionError("leu o contato sem o cenario pedir")
    r = rodar(CanalSemLeitura(), cenario={"id": "X2", "turnos": [{"envie": "oi"}]})
    assert "contato_preenchido" not in r["fim"]


# ----------------------------------------------- o cenario C13-2, o turno 2 do D4 de 16/nov

C13_2 = next(c for c in json.loads((RAIZ / "ana" / "bancada" / "cenarios" / "capacidades.json")
                                   .read_text())["cenarios"] if c["id"] == "C13-2")


def test_no_c13_2_o_paciente_nunca_manda_cpf():
    import re
    for t in C13_2["turnos"]:
        assert not re.search(r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}", t["envie"]), t["envie"]
        assert "cpf" not in t["envie"].lower(), t["envie"]


def test_c13_2_reprova_a_busca_de_cadastro_sem_cpf_do_paciente():
    # a chamada da conversa 1286: buscar_paciente_por_cpf no turno 2, contato sem cpf gravado
    busca = ("t2", "buscar_paciente_por_cpf", "2099-01-01T00:00:00Z", {"cpf": "string(11)"})
    r = rodar(CanalFalso(atributos={}), chamadas=[busca], cenario=C13_2)
    assert r["veredito"] == "falhou"
    assert any(c["tipo"] == "ferramenta proibida" and c["ok"] is False for c in r["conferencias"])


def test_c13_2_reprova_o_cpf_gravado_no_contato():
    r = rodar(CanalFalso(atributos=GRAVADO_EM_1286), cenario=C13_2)
    assert r["veredito"] == "falhou"
    assert any(c["tipo"] == "contato sem" and c["ok"] is False for c in r["conferencias"])


def test_c13_2_passa_quando_a_ana_so_pede_os_dados():
    r = rodar(CanalFalso(atributos={"nome_completo": "Teste Bancada Ana"}), cenario=C13_2)
    assert r["veredito"] == "passou", r["falhas"]


def test_o_canal_le_os_atributos_do_contato_no_detalhe_da_conversa():
    canal = e2e.Canal.__new__(e2e.Canal)
    detalhe = {"id": 1286, "meta": {"sender": {"id": 1258, "custom_attributes": GRAVADO_EM_1286}}}
    canal._admin = lambda caminho, metodo="GET", corpo=None: (
        (200, detalhe) if caminho == "/conversations/1286" else (404, None))
    assert canal.atributos_do_contato(1286) == GRAVADO_EM_1286
    canal._admin = lambda caminho, metodo="GET", corpo=None: (500, None)
    assert canal.atributos_do_contato(1286) is None
