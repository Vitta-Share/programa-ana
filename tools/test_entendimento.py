"""A página do Entendimento da Global Health (issue #95, PRD #89).

O gerador lê a saída do `mapa` do mapa-gh.py e grava o JSON da página; recusa gerar
quando acha CPF, token ou URL de ambiente. Os testes rodam o gerador como processo,
com uma saída de exemplo do `mapa` num arquivo. Nada aqui fala com a Global Health.
"""

from __future__ import annotations

import copy
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
GERADOR = RAIZ / "entendimento" / "gerar.py"
_spec = importlib.util.spec_from_file_location("entendimento_gerar", GERADOR)
trava = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(trava)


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


def prompt_de_exemplo():
    """Saída do uso `prompt` do mapa-gh.py (issue #92), encolhida."""
    secoes = [
        {"nivel": 2, "titulo": "Regras globais", "ancora": "regras-globais", "desligada": False,
         "markdown": "1. **Urgência primeiro.** Nunca diagnosticar.\n2. Uma pergunta por mensagem."},
        {"nivel": 3, "titulo": "3.2 Verificar cobertura", "ancora": "3-2-verificar-cobertura", "desligada": False,
         "markdown": "Chame `consultar_convenios_agenda` com o id.\n\n| Etapa | Quando |\n|---|---|\n"
                     "| NOVO CONTATO | Primeiro contato |"},
        {"nivel": 4, "titulo": "2.5 Finalização do agendamento", "ancora": "2-5-finalizacao-do-agendamento",
         "desligada": True,
         "markdown": "- PASSO F2: conferir com `listar_agendamentos`.\n- PASSO F3: executar agendar_horario uma vez."},
    ]
    return {
        "versao": "v7.2", "data": "2026-11-16", "secoes": secoes,
        "ferramentas": {
            "consultar_convenios_agenda": {"capacidade": "convenios", "secoes": ["3-2-verificar-cobertura"]},
            "listar_agendamentos": {"capacidade": "listar_agendamentos",
                                    "secoes": ["2-5-finalizacao-do-agendamento"]},
            "agendar_horario": {"capacidade": "agendar", "secoes": ["2-5-finalizacao-do-agendamento"]},
        },
        "capacidades": {"convenios": ["3-2-verificar-cobertura"], "agendar": ["2-5-finalizacao-do-agendamento"],
                        "listar_agendamentos": ["2-5-finalizacao-do-agendamento"], "pessoa_por_cpf": []},
    }


def gerar(tmp_path, mapa, prompt=None):
    entrada = tmp_path / "mapa.json"
    entrada.write_text(json.dumps(mapa, ensure_ascii=False), encoding="utf-8")
    do_prompt = tmp_path / "prompt.json"
    do_prompt.write_text(json.dumps(prompt or prompt_de_exemplo(), ensure_ascii=False), encoding="utf-8")
    saida = tmp_path / "dados"
    proc = subprocess.run([sys.executable, str(GERADOR), "--entrada", str(entrada), "--prompt", str(do_prompt),
                           "--saida", str(saida)], capture_output=True, text=True, timeout=60)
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


def test_gerador_leva_o_prompt_com_versao_e_todos_os_titulos(tmp_path):
    proc, arquivo = gerar(tmp_path, mapa_de_exemplo())
    assert proc.returncode == 0, proc.stderr
    prompt = json.loads(arquivo.read_text(encoding="utf-8"))["prompt"]

    assert prompt["versao"] == "v7.2" and prompt["data"] == "2026-11-16"
    assert [(s["nivel"], s["titulo"], s["ancora"], s["desligada"]) for s in prompt["secoes"]] == [
        (2, "Regras globais", "regras-globais", False),
        (3, "3.2 Verificar cobertura", "3-2-verificar-cobertura", False),
        (4, "2.5 Finalização do agendamento", "2-5-finalizacao-do-agendamento", True),
    ]


def test_ferramenta_citada_leva_ao_no_do_mapa_e_o_no_volta_a_secao(tmp_path):
    proc, arquivo = gerar(tmp_path, mapa_de_exemplo())
    assert proc.returncode == 0, proc.stderr
    doc = json.loads(arquivo.read_text(encoding="utf-8"))
    html = {s["ancora"]: s["html"] for s in doc["prompt"]["secoes"]}

    assert ('<a class="ferramenta" href="#mapa/convenios" data-cap="convenios">consultar_convenios_agenda</a>'
            in html["3-2-verificar-cobertura"])
    final = html["2-5-finalizacao-do-agendamento"]
    assert 'href="#mapa/listar_agendamentos" data-cap="listar_agendamentos">listar_agendamentos</a>' in final
    assert 'href="#mapa/agendar" data-cap="agendar">agendar_horario</a>' in final
    assert final.count('class="ferramenta"') == 2

    caps = doc["capacidades"]
    assert caps["convenios"]["secoes_prompt"] == [{"ancora": "3-2-verificar-cobertura",
                                                   "titulo": "3.2 Verificar cobertura"}]
    assert caps["agendar"]["secoes_prompt"] == [{"ancora": "2-5-finalizacao-do-agendamento",
                                                 "titulo": "2.5 Finalização do agendamento"}]
    assert caps["pessoa_por_cpf"]["secoes_prompt"] == []


def test_secao_do_prompt_vira_html_legivel(tmp_path):
    """Lista, negrito, código e tabela do Markdown aparecem como no Obsidian, com o texto escapado."""
    prompt = prompt_de_exemplo()
    prompt["secoes"][0]["markdown"] += "\n\n> Nota <b>crua</b> & solta.\n\n```\nnome: 2 palavras\n```\n\n---"
    proc, arquivo = gerar(tmp_path, mapa_de_exemplo(), prompt)
    assert proc.returncode == 0, proc.stderr
    html = {s["ancora"]: s["html"] for s in json.loads(arquivo.read_text(encoding="utf-8"))["prompt"]["secoes"]}

    regras = html["regras-globais"]
    assert regras.startswith("<ol><li><strong>Urgência primeiro.</strong> Nunca diagnosticar.</li>"
                             "<li>Uma pergunta por mensagem.</li></ol>")
    assert "<blockquote><p>Nota &lt;b&gt;crua&lt;/b&gt; &amp; solta.</p></blockquote>" in regras
    assert regras.endswith("<pre><code>nome: 2 palavras</code></pre><hr>")
    assert "<table><thead><tr><th>Etapa</th><th>Quando</th></tr></thead>" in html["3-2-verificar-cobertura"]
    assert "<tr><td>NOVO CONTATO</td><td>Primeiro contato</td></tr>" in html["3-2-verificar-cobertura"]
    assert html["2-5-finalizacao-do-agendamento"].startswith("<ul><li>PASSO F2: conferir com <code>")


TOKEN_DO_ENV = "tok-segredo-95-abcdef123"

PROIBIDOS = [
    ("CPF", "falha", "Recusou o CPF 123.456.789-09 no teste."),
    ("CPF", "estudo", "Paciente 12345678909 criado na cadeia A."),
    ("token", "falha", "Header Authorization: Bearer abc123def456."),
    ("token", "estudo", "O valor do token do .env vazou: " + TOKEN_DO_ENV + "."),
    ("token", "estudo", "Copiado do log: eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.c2lnbmF0dXJh."),
    ("token", "cadastro", "Rode com GH_TOKEN_HOMOLOG no ambiente."),
    ("URL de ambiente", "estudo", "Base: https://dem.agenda.globalhealth.mv/rest/whatsapp."),
    ("URL de ambiente", "falha", "A homologação (dem.agenda.globalhealth.mv) não respondeu."),
    ("URL de ambiente", "cadastro", "A plataforma em agents.hospitalsaomatheus.cloud recusa."),
    ("URL de ambiente", "estudo", "O Chatwoot de teste em chat.10-0-0-1.sslip.io."),
    ("credencial", "estudo", "Login do Painel: senha: Abc12345."),
]


def injetar(mapa, onde, texto):
    if onde == "falha":
        mapa["caminhos"][0]["capacidades"][0]["falha"]["erro"] = texto
    elif onde == "estudo":
        mapa["estudos"][0]["texto"] += " " + texto
    else:
        mapa["falta_cadastrar"][0]["o_que"] = texto
    return mapa


@pytest.mark.parametrize("rotulo,onde,texto", PROIBIDOS, ids=[f"{r}-{o}-{i}" for i, (r, o, _) in enumerate(PROIBIDOS)])
def test_gerador_recusa_cpf_token_e_url_de_ambiente(tmp_path, monkeypatch, rotulo, onde, texto):
    monkeypatch.setenv("GH_TOKEN_HOMOLOG", TOKEN_DO_ENV)
    proc, arquivo = gerar(tmp_path, injetar(mapa_de_exemplo(), onde, texto))
    assert proc.returncode == 3, proc.stdout + proc.stderr
    assert rotulo in proc.stderr
    assert not arquivo.exists()
    assert not arquivo.with_suffix(".js").exists()


def test_gerador_aceita_o_vocabulario_da_api_sem_segredo(tmp_path):
    """Falar de token, de HTTP 417 e do portal público da documentação não é vazar nada."""
    mapa = mapa_de_exemplo()
    injetar(mapa, "falha", "A Global Health recusou, quase sempre por token inválido (HTTP 401).")
    injetar(mapa, "estudo", "Autenticação por header `Token` estático; o portal apidocs.globalhealth.mv "
                            "publica a v1.10; o POST /horarios/agendar dá HTTP 417.")
    proc, arquivo = gerar(tmp_path, mapa)
    assert proc.returncode == 0, proc.stderr
    assert "token inválido" in arquivo.read_text(encoding="utf-8")


def test_travessao_do_prompt_vai_escapado_nos_dados(tmp_path):
    """O prompt cita as colunas do kanban como estão na plataforma, com travessão: o dado fica igual,
    mas o arquivo publicado leva o escape, e o lint de travessão do CI continua valendo na pasta."""
    prompt = prompt_de_exemplo()
    prompt["secoes"][1]["markdown"] += "\n| EM ATENDIMENTO \u2014 ANA | Iniciou \u2013 já |"
    proc, arquivo = gerar(tmp_path, mapa_de_exemplo(), prompt)
    assert proc.returncode == 0, proc.stderr
    for gravado in (arquivo, arquivo.with_suffix(".js")):
        bruto = gravado.read_text(encoding="utf-8")
        assert "\u2014" not in bruto and "\u2013" not in bruto, gravado.name
    secao = json.loads(arquivo.read_text(encoding="utf-8"))["prompt"]["secoes"][1]["html"]
    assert "<td>EM ATENDIMENTO \u2014 ANA</td><td>Iniciou \u2013 já</td>" in secao


def test_gerador_recusa_segredo_no_prompt(tmp_path, monkeypatch):
    monkeypatch.setenv("GH_TOKEN_HOMOLOG", TOKEN_DO_ENV)
    prompt = prompt_de_exemplo()
    prompt["secoes"][2]["markdown"] += "\n- Header: " + TOKEN_DO_ENV
    proc, arquivo = gerar(tmp_path, mapa_de_exemplo(), prompt)
    assert proc.returncode == 3, proc.stdout + proc.stderr
    assert "/prompt/secoes[2]/html" in proc.stderr
    assert not arquivo.exists()


PAGINA = RAIZ / "entendimento"
ARQUIVOS_DA_PAGINA = sorted(p for p in PAGINA.rglob("*") if p.suffix in (".html", ".css", ".js", ".json"))
CHAMADA_DE_REDE = re.compile(r"\bfetch\s*\(|XMLHttpRequest|WebSocket|EventSource|sendBeacon|\bimport\s*\(|"
                             r"https?://|//[a-z0-9-]+\.[a-z]{2,}/|<link[^>]+rel=[\"']?(?:preconnect|prefetch|dns-prefetch)",
                             re.I)


def test_pagina_tem_noindex():
    html = (PAGINA / "index.html").read_text(encoding="utf-8")
    assert re.search(r"<meta\s+name=\"robots\"\s+content=\"noindex,\s*nofollow\">", html)


def test_pagina_nao_faz_chamada_de_rede():
    assert (PAGINA / "index.html") in ARQUIVOS_DA_PAGINA
    for arq in ARQUIVOS_DA_PAGINA:
        if arq.suffix == ".json":
            continue
        texto = arq.read_text(encoding="utf-8")
        assert not CHAMADA_DE_REDE.search(texto), f"{arq.relative_to(RAIZ)}: {CHAMADA_DE_REDE.search(texto).group(0)}"
    html = (PAGINA / "index.html").read_text(encoding="utf-8")
    for src in re.findall(r"(?:src|href)=\"([^\"]+)\"", html):
        assert src == "data:," or (PAGINA / src).is_file(), f"recurso fora da pasta da página: {src}"


def test_pagina_sem_travessao():
    for arq in ARQUIVOS_DA_PAGINA:
        texto = arq.read_text(encoding="utf-8")
        assert "\u2014" not in texto and "\u2013" not in texto, arq.relative_to(RAIZ)


def test_dados_gravados_passam_pela_trava(tmp_path):
    """O JSON que vai junto com a página saiu do gerador e continua limpo."""
    doc = json.loads((PAGINA / "dados" / "entendimento.json").read_text(encoding="utf-8"))
    assert [c["id"] for c in doc["cadeias"]] == ["A", "B", "C", "D", "E", "F"]
    js = (PAGINA / "dados" / "entendimento.js").read_text(encoding="utf-8")
    assert json.loads(js.removeprefix("window.ENTENDIMENTO = ").rstrip().rstrip(";")) == doc
    assert trava.varrer(doc) == []


def titulos_do_compilado():
    """Os títulos de nível 2 a 4 do ana/prompt/prompt-compilado.md, fora de bloco de código."""
    achados, cerca = [], False
    for linha in (RAIZ / "ana" / "prompt" / "prompt-compilado.md").read_text(encoding="utf-8").splitlines():
        if linha.startswith("```"):
            cerca = not cerca
        m = re.match(r"(#{2,4}) (.+)", linha)
        if m and not cerca:
            achados.append(m.group(2).strip())
    return achados


def test_dados_gravados_tem_todos_os_titulos_do_compilado_e_os_links_fecham():
    """Vermelho aqui depois de mudar o prompt: rode python3 entendimento/gerar.py e comite os dados."""
    doc = json.loads((PAGINA / "dados" / "entendimento.json").read_text(encoding="utf-8"))
    secoes = doc["prompt"]["secoes"]
    titulos = iter(s["titulo"] for s in secoes)
    faltam = [t for t in titulos_do_compilado() if t not in titulos]
    assert faltam == [], "títulos do compilado fora do sumário, ou fora de ordem"
    assert any(s["desligada"] for s in secoes), "as seções da P6 sumiram da aba Prompt"

    ancoras = {s["ancora"] for s in secoes}
    for s in secoes:
        for cap in re.findall(r'href="#mapa/([^"]+)"', s["html"]):
            assert cap in doc["capacidades"], (s["ancora"], cap)
    ligadas = 0
    for cap, c in doc["capacidades"].items():
        for alvo in c["secoes_prompt"]:
            assert alvo["ancora"] in ancoras, (cap, alvo)
            ligadas += 1
    assert ligadas >= 10


def test_pagina_tem_as_abas_mapa_e_prompt():
    html = (PAGINA / "index.html").read_text(encoding="utf-8")
    assert re.findall(r'data-aba="(\w+)"', html) == ["mapa", "prompt"]
    for id_ in ("aba-prompt", "sumario", "secoes", "prompt-versao"):
        assert f'id="{id_}"' in html, id_
