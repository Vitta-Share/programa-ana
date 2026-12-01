"""A página do Entendimento da Global Health (issue #95, PRD #89).

O gerador lê a saída do `mapa` do mapa-gh.py e grava o JSON da página; recusa gerar
quando acha CPF, token ou URL de ambiente. Os testes rodam o gerador como processo,
com uma saída de exemplo do `mapa` num arquivo. Nada aqui fala com a Global Health.
"""

from __future__ import annotations

import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
GERADOR = RAIZ / "entendimento" / "gerar.py"


def capacidade(cap_id, caminho, cor, estado, pedido=None, tipo="leitura"):
    return {
        "id": cap_id, "caminho": caminho, "ordem": 1, "chamada": "GET /" + cap_id, "tipo": tipo,
        "promessa": "Promessa de " + cap_id + ".",
        "essencial": "Por que " + cap_id + " importa.",
        "depende_de": [{"capacidade": "pessoa_por_cpf", "dado": "idPessoa"}],
        "origem_soul": {"tabela": "PACIENTE", "tela": "Cadastro", "selo": "provado", "fonte": "cadeias-gh.md"},
        "falha": {"vazio": "Veio vazio.", "erro": "Deu erro.", "fora_do_ar": "Caiu.", "bloqueado": "Esperando."},
        "ferramenta_ana": "buscar_" + cap_id, "ligada": True, "chamada_pelo_prompt": True,
        "links": [{"nome": "Contrato da API", "url": "ana/api-mv/doc.pdf#page=1"}],
        "card": None, "nota": "Nota interna.",
        "ultimo_estado": {"estado": estado, "status": 200, "contagem": 3, "nomes": ["Dra. Fulana"],
                          "faltou": None, "resumo": "3 itens", "cor": cor,
                          "data": "2026-11-16T16:39:00-03:00", "execucao": "2026-11-16-sessao",
                          "quem": "sessao", "registro_de_sessao": True},
        "pedido": pedido,
    }


def mapa_de_exemplo():
    """Saída do `mapa` no formato cravado nas triagens das #90 e #93, encolhida."""
    caps = [
        capacidade("pessoa_por_cpf", "paciente", "verde", "ok"),
        capacidade("convenios", "consulta", "verde", "ok",
                   {"issue": "#4", "titulo": "Perguntar ao TI: convênio nas agendas", "enviado_em": "2026-11-16",
                    "dias": 15, "cobranca": "Fala, tudo certo?\nQualquer coisa me chama."}),
        capacidade("instrucoes_horario", "consulta", "vermelho", "erro", {"falta_abrir": True}),
        capacidade("exames", "exame", "amarelo", "vazio", {"sem_dado": True}),
        capacidade("agendar", "consulta", "vermelho", "erro", None, tipo="escrita"),
    ]
    por_caminho = {}
    for c in caps:
        por_caminho.setdefault(c["caminho"], []).append(c)
    return {
        "versao_contrato": "1.10",
        "ambiente": "homologacao",
        "caminhos": [{"id": k, "nome": k.title(), "capacidades": v} for k, v in por_caminho.items()],
        "cadeias": [
            {"id": "A", "nome": "Paciente novo", "historia": "História A.", "capacidades": ["pessoa_por_cpf"]},
            {"id": "B", "nome": "Paciente conhecido", "historia": "História B.", "capacidades": ["pessoa_por_cpf"]},
            {"id": "C", "nome": "Convênio", "historia": "História C.", "capacidades": ["convenios"]},
            {"id": "D", "nome": "Agendar consulta", "historia": "História D.",
             "capacidades": ["convenios", "instrucoes_horario", "agendar"]},
            {"id": "E", "nome": "Agendar exame", "historia": "História E.", "capacidades": ["exames"]},
            {"id": "F", "nome": "Gestão", "historia": "História F.", "capacidades": ["pessoa_por_cpf", "agendar"]},
        ],
        "historico": [
            {"id": "2026-09-08-sessao", "data": "2026-09-08T12:00:00-03:00", "quem": "sessao",
             "registro_de_sessao": True, "duracao_ms": None, "nota": None, "numeros": {}, "diferenca": None},
            {"id": "2026-11-16-botao", "data": "2026-11-16T16:39:00-03:00", "quem": "botao",
             "registro_de_sessao": False, "duracao_ms": 5321, "nota": None, "numeros": {}, "diferenca": None},
        ],
        "estudos": [{"fonte": "ana/api-mv/cadeias-gh.md", "titulo": "Cadeia D", "texto": "A marcação dá 417."}],
        "falta_cadastrar": [{"capacidade": "agendar", "o_que": "PARTICULAR na aba Convênio.", "onde": "SoulMV"}],
    }


def gerar(tmp_path, mapa):
    entrada = tmp_path / "mapa.json"
    entrada.write_text(json.dumps(mapa, ensure_ascii=False), encoding="utf-8")
    saida = tmp_path / "dados"
    proc = subprocess.run([sys.executable, str(GERADOR), "--entrada", str(entrada), "--saida", str(saida)],
                          capture_output=True, text=True, timeout=60)
    return proc, saida / "entendimento.json"


def test_gerador_grava_o_json_da_pagina_a_partir_do_mapa(tmp_path):
    proc, arquivo = gerar(tmp_path, mapa_de_exemplo())
    assert proc.returncode == 0, proc.stderr
    doc = json.loads(arquivo.read_text(encoding="utf-8"))

    assert doc["execucao"] == {"id": "2026-11-16-botao", "data": "2026-11-16T16:39:00-03:00", "quem": "botao"}
    assert [c["id"] for c in doc["cadeias"]] == ["A", "B", "C", "D", "E", "F"]
    assert doc["cadeias"][3]["capacidades"] == ["convenios", "instrucoes_horario", "agendar"]

    convenios = doc["capacidades"]["convenios"]
    assert convenios["cor"] == "verde"
    assert convenios["essencial"] == "Por que convenios importa."
    assert convenios["depende_de"] == [{"capacidade": "pessoa_por_cpf", "dado": "idPessoa"}]
    assert convenios["origem_soul"]["selo"] == "provado"
    assert convenios["falha"]["fora_do_ar"] == "Caiu."
    assert convenios["pedido"]["issue"] == "#4"
    assert convenios["pedido"]["cobranca"].startswith("Fala, tudo certo?")
    assert doc["capacidades"]["instrucoes_horario"]["pedido"] == {"falta_abrir": True}
    assert doc["capacidades"]["exames"]["cor"] == "amarelo"

    assert doc["estudos"] == [{"fonte": "ana/api-mv/cadeias-gh.md", "titulo": "Cadeia D",
                               "texto": "A marcação dá 417."}]
    assert doc["falta_cadastrar"] == [{"capacidade": "agendar", "o_que": "PARTICULAR na aba Convênio.",
                                       "onde": "SoulMV"}]
    # O que é interno ao PedroOS não vai para a página: links, nomes devolvidos e notas.
    assert "links" not in convenios and "nota" not in convenios
    assert "Dra. Fulana" not in arquivo.read_text(encoding="utf-8")
