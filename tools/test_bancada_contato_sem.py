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
        return []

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
