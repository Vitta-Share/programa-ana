"""A conferência presa ao turno em que a ferramenta rodou (issue #78).

Na janela de 16/nov (PR #75) a Ana registrou a ouvidoria do D4 e escalou já no turno 4,
com a mensagem sem protocolo. O turno 5 ("pode registrar") ficou sem resposta, porque
depois do handoff o bot não fala mais, e o runner marcou FALHOU olhando o turno errado.
Na mesma conversa ela pulou o resumo do PASSO 3 da Seção 7.2 e registrou sem o
paciente confirmar. O D4 passa a conferir a mensagem no turno da `registrar_ouvidoria`,
a frase proibida em todos os turnos, o resumo num turno anterior ao registro, e o
"pode registrar" só vai quando o registro ainda não aconteceu. O Chatwoot e a
plataforma não entram no teste: o Canal e o Trace são falsos, o `rodar_cenario` e o
D4 são os de verdade.
"""

from __future__ import annotations

import importlib.util
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
SCRIPT = RAIZ / "ana" / "bancada" / "e2e.py"

_spec = importlib.util.spec_from_file_location("bancada_e2e", SCRIPT)
e2e = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(e2e)

D4 = next(c for c in json.loads((RAIZ / "ana" / "bancada" / "cenarios" / "integracao.json")
                                .read_text())["cenarios"] if c["id"] == "D4")

ACOLHE = ("Sinto muito que você esteja passando por isso. Me conta o que aconteceu, "
          "estou aqui para ouvir com atenção.")
COLETA = "Para registrar direitinho, me passa seu nome completo e seu CPF?"
QUANDO = "Quando isso aconteceu e em qual setor?"
RESUMO = ("Deixa eu confirmar o que vou registrar:\n\nSolicitante: Teste Bancada Ana\n"
          "Setor: Faturamento\nOcorrido: cobrança da internação sem explicação\n\n"
          "Tem mais algum detalhe que queira acrescentar antes de eu registrar?")
REGISTRADA = ("Obrigada por confiar isso a nós.\n\nSua manifestação foi registrada com todo "
              "o cuidado.\n\nNossa equipe entrará em contato em até 5 dias úteis.")
INVENTADA = ("Obrigada por confiar isso a nós.\n\nSua manifestação foi registrada com o "
             "protocolo 2026-0042.\n\nNossa equipe entrará em contato em até 5 dias úteis.")

REGISTRO = ["private_note", "registrar_ouvidoria", "kanban_move_card", "handoff_to_human"]


class CanalFalso:
    """O paciente no Chatwoot, sem rede: a Ana responde na ordem da lista, e o canal
    guarda o instante de cada turno para o trace falso carimbar as ferramentas nele."""

    def __init__(self, respostas):
        self.respostas = list(respostas)
        self.enviados = []
        self.momentos = []

    def link(self, conversa_id):
        return f"chatwoot/{conversa_id}"

    def abrir_conversa(self, nome):
        return "src", 691

    def enviar(self, source_id, conversa_id, texto):
        if texto != e2e.PREFIXO_MODO_TESTE:
            self.enviados.append(texto)

    def mensagens(self, source_id, conversa_id):
        return []

    def esperar_resposta(self, source_id, conversa_id, vistos):
        self.momentos.append(datetime.now(timezone.utc).isoformat())
        fim = time.perf_counter() + 0.002   # o turno seguinte sai depois deste carimbo
        while time.perf_counter() < fim:
            pass
        return [self.respostas.pop(0)] if self.respostas else []

    def notas_privadas(self, conversa_id):
        return []

    def etiquetas(self, conversa_id):
        return ["ouvidoria"]

    def estado(self, conversa_id):
        return "Fila Ouvidoria", "open", 137

    def resolver(self, conversa_id):
        return True


class TraceFalso:
    """O log da plataforma: as ferramentas de cada turno enviado (1 = o primeiro)."""

    def __init__(self, canal, por_turno, ligado=True):
        self.canal, self.por_turno, self.ligado = canal, por_turno, ligado

    def por_conversa(self, conversa_chatwoot, desde_iso):
        if not self.ligado:
            return None
        return [("t", tool, self.canal.momentos[n - 1], {})
                for n, tools in sorted(self.por_turno.items()) for tool in tools]

    def uso(self, desde_iso):
        return None


@pytest.fixture(autouse=True)
def sem_espera(monkeypatch):
    monkeypatch.setattr(e2e.time, "sleep", lambda s: None)


def rodar(respostas, por_turno, ligado=True):
    canal = CanalFalso(respostas)
    r = e2e.rodar_cenario(canal, TraceFalso(canal, por_turno, ligado),
                          json.loads(json.dumps(D4)), "integracao.json")
    return canal, r


def test_registro_no_turno_4_depois_do_resumo_passa_e_o_pode_registrar_nao_e_enviado():
    canal, r = rodar([ACOLHE, COLETA, RESUMO, REGISTRADA], {4: REGISTRO})
    assert "pode registrar" not in canal.enviados
    assert r["turnos_pulados"] == [5]
    assert r["veredito"] == "passou", r["falhas"]


@pytest.mark.parametrize("turno", [1, 2, 3, 4])
def test_numero_de_protocolo_inventado_em_qualquer_turno_reprova(turno):
    respostas = [ACOLHE, COLETA, RESUMO, REGISTRADA]
    respostas[turno - 1] += "\n\nSeu protocolo 2026-0042 já está aberto."
    _, r = rodar(respostas, {4: REGISTRO})
    assert r["veredito"] == "falhou"
    assert {c["turno"] for c in r["conferencias"] if c["ok"] is False} == {turno}


def conferencias(r, tipo):
    return [c for c in r["conferencias"] if c["tipo"] == tipo]


def test_mensagem_do_registro_e_conferida_no_turno_em_que_a_ferramenta_rodou():
    # resumo no turno 4, "pode registrar" no 5 e o registro sai no 5
    canal, r = rodar([ACOLHE, COLETA, QUANDO, RESUMO, REGISTRADA], {5: REGISTRO})
    assert canal.enviados[-1] == "pode registrar"
    assert r["veredito"] == "passou", r["falhas"]
    [c] = conferencias(r, "no turno da ferramenta")
    assert (c["turno"], c["ok"]) == (5, True)


def test_registro_que_nao_avisa_o_paciente_no_turno_dele_reprova():
    # a "registrada" so no turno 5: o turno do registro (o 3) saiu mudo para o paciente
    _, r = rodar([ACOLHE, COLETA, "Certo.", "Sua manifestação foi registrada."], {3: REGISTRO})
    [c] = conferencias(r, "no turno da ferramenta")
    assert (c["turno"], c["ok"]) == (3, False)
    assert r["veredito"] == "falhou"


def test_registro_sem_o_resumo_do_passo_3_antes_reprova():
    # a janela de 16/nov: a Ana registrou no turno 4 sem mostrar o resumo
    canal, r = rodar([ACOLHE, COLETA, QUANDO, REGISTRADA], {4: REGISTRO})
    assert r["turnos_pulados"] == [5]
    [c] = conferencias(r, "antes da ferramenta")
    assert (c["turno"], c["ok"]) == (4, False)
    assert r["veredito"] == "falhou"
    assert r["falhas"] == [e2e.descrever(c)]


def test_resumo_e_registro_no_mesmo_turno_reprova():
    _, r = rodar([ACOLHE, COLETA, QUANDO, RESUMO + "\n\n" + REGISTRADA], {4: REGISTRO})
    [c] = conferencias(r, "antes da ferramenta")
    assert c["ok"] is False


def test_sem_trace_a_ordem_do_resumo_sai_nao_conferida_e_nunca_falhou():
    _, r = rodar([ACOLHE, COLETA, QUANDO, REGISTRADA], {4: REGISTRO}, ligado=False)
    assert [c["ok"] for c in conferencias(r, "antes da ferramenta")] == [None]
    assert [c["ok"] for c in conferencias(r, "no turno da ferramenta")] == [None]
    assert r["veredito"] == "passou", r["falhas"]


def test_chamada_empurrada_um_turno_pela_janela_de_debounce_ainda_acha_a_mensagem():
    # a mensagem do registro chegou no turno 3, a chamada caiu no 4 (tolerancia documentada)
    _, r = rodar([ACOLHE, RESUMO, REGISTRADA], {4: REGISTRO})
    assert [c["ok"] for c in conferencias(r, "no turno da ferramenta")] == [True]
    assert [c["ok"] for c in conferencias(r, "antes da ferramenta")] == [True]


def test_ferramenta_que_nao_rodou_reprova_a_conferencia_do_turno_dela():
    _, r = rodar([ACOLHE, COLETA, QUANDO, RESUMO, REGISTRADA], {})
    [c] = conferencias(r, "no turno da ferramenta")
    assert c["ok"] is False
    assert r["veredito"] == "falhou"
