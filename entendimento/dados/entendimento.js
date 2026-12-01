window.ENTENDIMENTO = {
 "versao_contrato": "1.10",
 "ambiente": "homologacao",
 "execucao": {
  "id": "2026-12-01T14:03:41-03:00",
  "data": "2026-12-01T14:03:41-03:00",
  "quem": "sessao"
 },
 "cadeias": [
  {
   "id": "A",
   "nome": "Paciente novo chega pelo WhatsApp",
   "historia": "A busca por CPF não acha ninguém, a Ana cadastra, e o cadastro que não existia volta pelo telefone, com a lista de agendamentos vazia, como deve ser para quem acabou de chegar.",
   "capacidades": [
    "pessoa_por_cpf",
    "cadastrar_paciente",
    "pessoa_por_telefone",
    "listar_agendamentos"
   ]
  },
  {
   "id": "B",
   "nome": "Paciente conhecido",
   "historia": "O paciente-sonda, criado em julho, continua lá: a busca por CPF o acha, e as carteiras e os agendamentos voltam vazios, coerentes com o que nunca gravamos para ele.",
   "capacidades": [
    "pessoa_por_cpf",
    "carteiras",
    "listar_agendamentos"
   ]
  },
  {
   "id": "C",
   "nome": "Convênio e carteiras",
   "historia": "A árvore do convênio (convênio, plano, subplano) e a carteira do paciente, cadastrada e excluída. A lista de convênios é por especialidade (ADR-0025), então a cadeia começa nela.",
   "capacidades": [
    "especialidades",
    "convenios",
    "planos",
    "subplanos",
    "cadastrar_carteira",
    "excluir_carteira"
   ]
  },
  {
   "id": "D",
   "nome": "Agendar consulta",
   "historia": "A vitrine: especialidade, médicos, convênio, plano, horários livres, instrução e tipo de consulta, até a marcação. Destravou em 26/08/2026 com o botão do médico no Painel; a marcação ainda recusa todo convênio.",
   "capacidades": [
    "especialidades",
    "prestadores",
    "convenios",
    "planos",
    "horarios",
    "instrucoes_horario",
    "tipos_consulta",
    "agendar"
   ]
  },
  {
   "id": "E",
   "nome": "Agendar exame",
   "historia": "O que o exame tem a mais que a consulta: triagem que pode impedir a marcação, preparo e anexos que sobem para a Global Health. Parada no primeiro elo enquanto nenhum exame estiver publicado.",
   "capacidades": [
    "exames",
    "perguntas_exame",
    "instrucao_geral_exame",
    "anexos_exigidos",
    "enviar_anexo",
    "agendar"
   ]
  },
  {
   "id": "F",
   "nome": "Gerir o que foi agendado",
   "historia": "Listar, detalhar, remarcar e cancelar. Só as duas leituras rodam; remarcar e cancelar gravam no Soul e ficam na bancada.",
   "capacidades": [
    "listar_agendamentos",
    "detalhe_agendamento",
    "reagendar",
    "cancelar"
   ]
  }
 ],
 "capacidades": {
  "pessoa_por_cpf": {
   "id": "pessoa_por_cpf",
   "caminho": "paciente",
   "chamada": "GET /pessoas",
   "tipo": "leitura",
   "promessa": "Diz se a pessoa já tem cadastro, procurando pelo CPF.",
   "essencial": "É a porta de entrada da Ana: sem saber se o paciente já tem cadastro, ela não sabe se pede os dados para cadastrar ou se segue para marcar. O CPF é o que liga o paciente à carteira, ao agendamento e à triagem.",
   "depende_de": [],
   "origem_soul": {
    "tabela": "Cadastro de pessoas da própria Global Health; o par no Soul seria PACIENTE (NR_CPF)",
    "tela": "Nenhuma tela do Soul: o cadastro nasce pela API",
    "selo": "hipotese",
    "fonte": "cadeias-gh.md (a cadeia A grava no banco da Global Health) e perguntas-global-health.md, pergunta 24 (o paciente criado pela API existe no Soul?)"
   },
   "falha": {
    "vazio": "O CPF não tem cadastro. Para a Ana é caminho normal (paciente novo); no Mapa quer dizer que o paciente-sonda sumiu da homologação.",
    "erro": "A Global Health recusou a busca, quase sempre por token inválido ou CPF fora do formato de 11 dígitos.",
    "fora_do_ar": "A homologação não respondeu no tempo limite; a Ana não identifica ninguém e todo atendimento de agenda para.",
    "bloqueado": "Não fica bloqueada: é porta de entrada e não espera dado de nenhuma outra capacidade."
   },
   "pedido": null,
   "caminho_nome": "Paciente",
   "cor": "verde",
   "ultimo_estado": {
    "estado": "ok",
    "status": 200,
    "resumo": "encontrado",
    "faltou": null,
    "data": "2026-12-01T14:03:41-03:00"
   }
  },
  "pessoa_por_telefone": {
   "id": "pessoa_por_telefone",
   "caminho": "paciente",
   "chamada": "GET /pessoas",
   "tipo": "leitura",
   "promessa": "Diz se a pessoa já tem cadastro, procurando pelo telefone.",
   "essencial": "Deixa a Ana reconhecer o paciente pelo número do WhatsApp antes de pedir o CPF, o que poupa uma pergunta. O CPF continua sendo a confirmação, porque o telefone pode ser de outra pessoa.",
   "depende_de": [],
   "origem_soul": {
    "tabela": "Cadastro de pessoas da Global Health; o par no Soul seria PACIENTE (NR_DDD_CELULAR e NR_CELULAR)",
    "tela": "Nenhuma tela do Soul: o telefone vem do cadastro feito pela API",
    "selo": "hipotese",
    "fonte": "dicionario-colunas.md (achado 8, o DDD em coluna própria) e cadeias-gh.md (cadeia A, elo A4)"
   },
   "falha": {
    "vazio": "Nenhum cadastro com esse telefone. Para a Ana não é erro: ela pede o CPF.",
    "erro": "A Global Health recusou a busca; costuma ser o telefone num formato que ela não reconhece (com ou sem o 55 e o DDD).",
    "fora_do_ar": "A homologação não respondeu no tempo limite; a Ana perde o atalho e pede o CPF.",
    "bloqueado": "No Mapa a busca usa o telefone do paciente-sonda, que só vem da busca por CPF; se o CPF não achou a sonda, não há telefone para procurar. Na conversa o telefone vem do próprio WhatsApp."
   },
   "pedido": null,
   "caminho_nome": "Paciente",
   "cor": "amarelo",
   "ultimo_estado": {
    "estado": "vazio",
    "status": 200,
    "resumo": "não encontrado",
    "faltou": "paciente-sonda não encontrado",
    "data": "2026-12-01T14:03:41-03:00"
   }
  },
  "cadastrar_paciente": {
   "id": "cadastrar_paciente",
   "caminho": "paciente",
   "chamada": "POST /pessoas",
   "tipo": "escrita",
   "promessa": "Cadastra ou atualiza os dados de uma pessoa.",
   "essencial": "Sem cadastro não há marcação: o agendamento exige o CPF de alguém que a Global Health conhece, então o paciente novo precisa ser cadastrado antes.",
   "depende_de": [
    {
     "capacidade": "pessoa_por_cpf",
     "dado": "a confirmação de que o CPF ainda não tem cadastro"
    }
   ],
   "origem_soul": {
    "tabela": "Cadastro de pessoas da Global Health; se ele desce para o PACIENTE do Soul é pergunta aberta",
    "tela": "Nenhuma tela do Soul: a gravação é pela API",
    "selo": "hipotese",
    "fonte": "perguntas-global-health.md, pergunta 24"
   },
   "falha": {
    "vazio": "Escrita não devolve lista: o equivalente ao vazio é a API aceitar sem devolver o id, o que nunca foi visto.",
    "erro": "HTTP 417 com a regra de negócio, como \"O nome da pessoa não pode conter números\" (06/08/2026): o nome vindo do WhatsApp precisa de limpeza antes.",
    "fora_do_ar": "A homologação não respondeu no tempo limite; a Ana não sabe se o cadastro gravou e busca o CPF de novo antes de tentar outra vez.",
    "bloqueado": "Escrita nunca roda pelo Mapa (ADR-0038); a ferramenta também está fora da permissão da Ana desde o ADR-0014."
   },
   "pedido": {
    "issue": "#28",
    "titulo": "PRD: A Ana agenda de verdade",
    "enviado_em": null,
    "dias": null,
    "cobranca": null
   },
   "caminho_nome": "Paciente",
   "cor": "cinza",
   "ultimo_estado": {
    "estado": "sem_registro",
    "status": null,
    "resumo": null,
    "faltou": null,
    "data": null
   }
  },
  "carteiras": {
   "id": "carteiras",
   "caminho": "paciente",
   "chamada": "GET /carteiras",
   "tipo": "leitura",
   "promessa": "Lista as carteiras de convênio que a pessoa tem cadastradas.",
   "essencial": "Mostra o convênio e a carteirinha que o paciente já usou, para a Ana não perguntar de novo a quem volta.",
   "depende_de": [
    {
     "capacidade": "pessoa_por_cpf",
     "dado": "o CPF do paciente com cadastro"
    }
   ],
   "origem_soul": {
    "tabela": "Carteiras da Global Health; no Soul a carteirinha fica no horário marcado (IT_AGENDA_CENTRAL: NR_CARTEIRA, CD_CONVENIO, CD_CON_PLA)",
    "tela": "Nenhuma tela do Soul identificada",
    "selo": "hipotese",
    "fonte": "dicionario-colunas.md (IT_AGENDA_CENTRAL)"
   },
   "falha": {
    "vazio": "O paciente não tem carteira salva; com o paciente-sonda é o esperado, porque nunca cadastramos carteira para ele.",
    "erro": "A Global Health recusou a busca; com CPF de paciente cadastrado, aponta defeito do lado dela.",
    "fora_do_ar": "A homologação não respondeu no tempo limite; a Ana pergunta o convênio, como faria com quem chega pela primeira vez.",
    "bloqueado": "Sem o paciente identificado pela busca por CPF não há de quem listar carteira."
   },
   "pedido": {
    "issue": "#11",
    "titulo": "A Ana marca, remarca e cancela uma consulta de ponta a ponta",
    "enviado_em": null,
    "dias": null,
    "cobranca": null
   },
   "caminho_nome": "Paciente",
   "cor": "amarelo",
   "ultimo_estado": {
    "estado": "vazio",
    "status": 200,
    "resumo": null,
    "faltou": "a sonda não tem carteira",
    "data": "2026-12-01T14:03:41-03:00"
   }
  },
  "cadastrar_carteira": {
   "id": "cadastrar_carteira",
   "caminho": "paciente",
   "chamada": "POST /carteiras",
   "tipo": "escrita",
   "promessa": "Cadastra ou atualiza uma carteira de convênio.",
   "essencial": "Guarda o convênio e a carteirinha do paciente para a próxima marcação; na marcação por convênio o número da carteira (nrCarteira) é obrigatório.",
   "depende_de": [
    {
     "capacidade": "pessoa_por_cpf",
     "dado": "o CPF do paciente"
    },
    {
     "capacidade": "convenios",
     "dado": "o idConvenio escolhido"
    },
    {
     "capacidade": "planos",
     "dado": "o idPlano escolhido"
    }
   ],
   "origem_soul": {
    "tabela": "Carteiras da Global Health; no Soul, NR_CARTEIRA e DT_VALIDADE_CARTEIRA ficam no horário marcado (IT_AGENDA_CENTRAL)",
    "tela": "Nenhuma tela do Soul identificada",
    "selo": "hipotese",
    "fonte": "dicionario-colunas.md e cadeias-gh.md (cadeia C, elo C4)"
   },
   "falha": {
    "vazio": "Escrita não devolve lista: o equivalente ao vazio é gravar sem devolver o id da carteira.",
    "erro": "HTTP 417 com a regra de negócio, como \"nrCarteira é obrigatório.\" (06/08/2026): a API valida de verdade.",
    "fora_do_ar": "A homologação não respondeu no tempo limite; só listando as carteiras de novo dá para saber se gravou.",
    "bloqueado": "Escrita nunca roda pelo Mapa (ADR-0038); fica para a bancada."
   },
   "pedido": {
    "issue": "#11",
    "titulo": "A Ana marca, remarca e cancela uma consulta de ponta a ponta",
    "enviado_em": null,
    "dias": null,
    "cobranca": null
   },
   "caminho_nome": "Paciente",
   "cor": "cinza",
   "ultimo_estado": {
    "estado": "sem_registro",
    "status": null,
    "resumo": null,
    "faltou": null,
    "data": null
   }
  },
  "excluir_carteira": {
   "id": "excluir_carteira",
   "caminho": "paciente",
   "chamada": "DELETE /carteiras/{id}",
   "tipo": "escrita",
   "promessa": "Exclui uma carteira de convênio.",
   "essencial": "Apaga a carteira vencida ou errada, para a Ana não oferecer de novo um convênio que o paciente não tem mais.",
   "depende_de": [
    {
     "capacidade": "carteiras",
     "dado": "o id da carteira a excluir"
    }
   ],
   "origem_soul": {
    "tabela": "Carteiras da Global Health",
    "tela": "Nenhuma tela do Soul identificada",
    "selo": "hipotese",
    "fonte": "Contrato v1.10, pág. 5"
   },
   "falha": {
    "vazio": "Escrita não devolve lista: o equivalente ao vazio é o id da carteira já não existir.",
    "erro": "A Global Health recusou a exclusão; com id que não veio da lista de carteiras, é o esperado.",
    "fora_do_ar": "A homologação não respondeu no tempo limite; a Ana lista as carteiras de novo para saber se apagou.",
    "bloqueado": "Escrita nunca roda pelo Mapa (ADR-0038); e sem carteira criada não há id para excluir."
   },
   "pedido": {
    "issue": "#11",
    "titulo": "A Ana marca, remarca e cancela uma consulta de ponta a ponta",
    "enviado_em": null,
    "dias": null,
    "cobranca": null
   },
   "caminho_nome": "Paciente",
   "cor": "cinza",
   "ultimo_estado": {
    "estado": "sem_registro",
    "status": null,
    "resumo": null,
    "faltou": null,
    "data": null
   }
  },
  "especialidades": {
   "id": "especialidades",
   "caminho": "consulta",
   "chamada": "GET /consultas",
   "tipo": "leitura",
   "promessa": "Lista as consultas publicadas, pesquisando pelo texto digitado.",
   "essencial": "É o começo de toda marcação de consulta: devolve o idItemAgendamento, que os médicos, os convênios e os horários exigem.",
   "depende_de": [],
   "origem_soul": {
    "tabela": "ITEM_AGENDAMENTO (TP_ITEM A, ambulatório)",
    "tela": "Painel de Controle da Global Health, Agenda > Itens Agendamento",
    "selo": "hipotese",
    "fonte": "dicionario-colunas.md (ITEM_AGENDAMENTO) e cadeias-gh.md (o item Consulta Cardiologica publicado)"
   },
   "falha": {
    "vazio": "Nenhuma consulta publicada: o item não está cadastrado no Soul ou não está ligado no Painel. Hoje só a Cardiologia está publicada na homologação.",
    "erro": "A Global Health recusou a pesquisa; ela não depende de dado nosso, então é defeito ou token.",
    "fora_do_ar": "A homologação não respondeu no tempo limite; nenhuma marcação de consulta começa.",
    "bloqueado": "Não fica bloqueada: é porta de entrada da cadeia da consulta."
   },
   "pedido": {
    "issue": "#5",
    "titulo": "Perguntar ao TI do hospital: agenda de exame e agendas públicas no SoulMV de teste",
    "enviado_em": "2026-11-16",
    "dias": 15,
    "cobranca": "Fala, tudo certo?\nPassando pra lembrar do pedido que mandei em 16/11:\nagenda de exame e agendas públicas no SoulMV de teste.\nJá faz 15 dias. Conseguiu olhar?\nQualquer coisa me chama."
   },
   "caminho_nome": "Consulta",
   "cor": "verde",
   "ultimo_estado": {
    "estado": "ok",
    "status": 200,
    "resumo": null,
    "faltou": null,
    "data": "2026-12-01T14:03:41-03:00"
   }
  },
  "prestadores": {
   "id": "prestadores",
   "caminho": "consulta",
   "chamada": "GET /prestadores",
   "tipo": "leitura",
   "promessa": "Lista os médicos publicados, por especialidade.",
   "essencial": "Diz quais médicos atendem a especialidade, para a Ana responder quem atende e mostrar só os horários do médico que o paciente pediu.",
   "depende_de": [
    {
     "capacidade": "especialidades",
     "dado": "o idItemAgendamento da especialidade"
    }
   ],
   "origem_soul": {
    "tabela": "ESCALA_CENTRAL e AGENDA_CENTRAL (CD_PRESTADOR): o médico aparece pelo botão, mas ter horário depende da escala dele no Soul",
    "tela": "Painel de Controle da Global Health, Agenda > Itens Agendamento (o botão do médico)",
    "selo": "provado",
    "fonte": "cadeias-gh.md, cadeia D em 26/08/2026: ligar o botão de dois médicos na tela fez a API passar de 2 para 4 médicos, sem outra mudança; um deles segue publicado e sem horário, por falta de escala"
   },
   "falha": {
    "vazio": "Nenhum médico com o botão ligado na tela do Painel para a especialidade; quem resolve é quem administra o Painel.",
    "erro": "A Global Health recusou a busca. O parâmetro pesquisa nunca casa (pergunta 23), então a busca vai pelo idItemAgendamento.",
    "fora_do_ar": "A homologação não respondeu no tempo limite. Com somentePrestadoresComHorario ligado isso acontece sempre (60 segundos em 5 de 5 tentativas, pergunta 22).",
    "bloqueado": "Sem especialidade publicada não há idItemAgendamento para perguntar os médicos."
   },
   "pedido": {
    "issue": "#5",
    "titulo": "Perguntar ao TI do hospital: agenda de exame e agendas públicas no SoulMV de teste",
    "enviado_em": "2026-11-16",
    "dias": 15,
    "cobranca": "Fala, tudo certo?\nPassando pra lembrar do pedido que mandei em 16/11:\nagenda de exame e agendas públicas no SoulMV de teste.\nJá faz 15 dias. Conseguiu olhar?\nQualquer coisa me chama."
   },
   "caminho_nome": "Consulta",
   "cor": "verde",
   "ultimo_estado": {
    "estado": "ok",
    "status": 200,
    "resumo": null,
    "faltou": null,
    "data": "2026-12-01T14:03:41-03:00"
   }
  },
  "convenios": {
   "id": "convenios",
   "caminho": "consulta",
   "chamada": "GET /convenios",
   "tipo": "leitura",
   "promessa": "Lista os convênios aceitos para a especialidade.",
   "essencial": "Responde se o hospital aceita o convênio do paciente naquela especialidade (ADR-0025) e dá o idConvenio, inclusive o do Particular, que o horário exige.",
   "depende_de": [
    {
     "capacidade": "especialidades",
     "dado": "o idItemAgendamento: a lista de convênios é por especialidade"
    }
   ],
   "origem_soul": {
    "tabela": "CONVENIO, vinculado à agenda na aba Convênio do Cadastro de Agendas",
    "tela": "Soul, Cadastro de Agendas, aba Convênio; ou o De/Para do Painel, que na homologação está vazio",
    "selo": "hipotese",
    "fonte": "perguntas-global-health.md, pergunta 21 (a lista vem do cadastro do MV ou do De/Para?)"
   },
   "falha": {
    "vazio": "Nenhum convênio para a especialidade; sem o idItemAgendamento, ou com um que não existe, a lista também volta vazia.",
    "erro": "A Global Health recusou a busca; com idItemAgendamento que veio da lista, não é o esperado.",
    "fora_do_ar": "A homologação não respondeu no tempo limite, como em 15/11/2026; a Ana não confirma cobertura nem chega no horário.",
    "bloqueado": "Sem especialidade publicada não há idItemAgendamento."
   },
   "pedido": {
    "issue": "#4",
    "titulo": "Perguntar ao TI do hospital: convênio nas agendas de Cardiologia (a marcação dá 417)",
    "enviado_em": "2026-11-16",
    "dias": 15,
    "cobranca": "Fala, tudo certo?\nPassando pra lembrar do pedido que mandei em 16/11:\nconvênio nas agendas de Cardiologia (a marcação dá 417).\nJá faz 15 dias. Conseguiu olhar?\nQualquer coisa me chama."
   },
   "caminho_nome": "Consulta",
   "cor": "amarelo",
   "ultimo_estado": {
    "estado": "vazio",
    "status": 200,
    "resumo": null,
    "faltou": "nenhum convênio para a especialidade",
    "data": "2026-12-01T14:03:41-03:00"
   }
  },
  "planos": {
   "id": "planos",
   "caminho": "consulta",
   "chamada": "GET /convenios/{id}/planos",
   "tipo": "leitura",
   "promessa": "Lista os planos do convênio escolhido.",
   "essencial": "O horário exige o idPlano; sem ele a Ana não chega na agenda, nem no Particular (Apartamento ou Enfermaria).",
   "depende_de": [
    {
     "capacidade": "convenios",
     "dado": "o idConvenio escolhido"
    },
    {
     "capacidade": "especialidades",
     "dado": "o idItemAgendamento da especialidade"
    }
   ],
   "origem_soul": {
    "tabela": "CON_PLA (planos do convênio)",
    "tela": "Soul, cadastro de convênios e planos (o plano precisa permitir atendimento ambulatorial)",
    "selo": "hipotese",
    "fonte": "perguntas-global-health.md (CON_PLA) e cadeias-gh.md (prova da finalização, 08/09/2026)"
   },
   "falha": {
    "vazio": "O convênio não tem plano para a especialidade; a cadeia para aqui.",
    "erro": "A Global Health recusou a busca; com idConvenio vindo da lista, é defeito do lado dela.",
    "fora_do_ar": "A homologação não respondeu no tempo limite; sem plano não há horário.",
    "bloqueado": "Sem convênio escolhido não há idConvenio para listar planos."
   },
   "pedido": {
    "issue": "#4",
    "titulo": "Perguntar ao TI do hospital: convênio nas agendas de Cardiologia (a marcação dá 417)",
    "enviado_em": "2026-11-16",
    "dias": 15,
    "cobranca": "Fala, tudo certo?\nPassando pra lembrar do pedido que mandei em 16/11:\nconvênio nas agendas de Cardiologia (a marcação dá 417).\nJá faz 15 dias. Conseguiu olhar?\nQualquer coisa me chama."
   },
   "caminho_nome": "Consulta",
   "cor": "cinza",
   "ultimo_estado": {
    "estado": "bloqueado",
    "status": null,
    "resumo": null,
    "faltou": "sem convênio",
    "data": "2026-12-01T14:03:41-03:00"
   }
  },
  "subplanos": {
   "id": "subplanos",
   "caminho": "consulta",
   "chamada": "GET /convenios/{id}/planos/{idPlano}/subPlanos",
   "tipo": "leitura",
   "promessa": "Lista os subplanos do plano escolhido (a maioria dos hospitais não usa).",
   "essencial": "Só pesa se o hospital usar subplano: a marcação aceita o idSubPlano vazio, e o Particular não tem subplano.",
   "depende_de": [
    {
     "capacidade": "convenios",
     "dado": "o idConvenio escolhido"
    },
    {
     "capacidade": "planos",
     "dado": "o idPlano escolhido"
    }
   ],
   "origem_soul": {
    "tabela": "Subplano do convênio; no Soul, IT_AGENDA_CENTRAL.CD_SUB_PLANO",
    "tela": "Soul, cadastro de convênios e planos",
    "selo": "hipotese",
    "fonte": "dicionario-colunas.md e perguntas-global-health.md, pergunta 13 (o hospital usa subplanos?)"
   },
   "falha": {
    "vazio": "Nenhum subplano: é o normal para o Particular e para a maioria dos hospitais.",
    "erro": "A Global Health recusou a busca; com ids que vieram da cadeia, não é o esperado.",
    "fora_do_ar": "A homologação não respondeu no tempo limite; a Ana pode seguir sem subplano.",
    "bloqueado": "Sem plano escolhido não há idPlano."
   },
   "pedido": null,
   "caminho_nome": "Consulta",
   "cor": "cinza",
   "ultimo_estado": {
    "estado": "bloqueado",
    "status": null,
    "resumo": null,
    "faltou": "sem plano",
    "data": "2026-12-01T14:03:41-03:00"
   }
  },
  "horarios": {
   "id": "horarios",
   "caminho": "consulta",
   "chamada": "GET /agendas/v2",
   "tipo": "leitura",
   "promessa": "Lista os horários livres dos próximos 14 dias para especialidade, convênio e plano.",
   "essencial": "É a resposta que o paciente quer: os horários livres. Sem eles a Ana não oferece nada e passa a conversa para a central.",
   "depende_de": [
    {
     "capacidade": "especialidades",
     "dado": "o idItemAgendamento da especialidade"
    },
    {
     "capacidade": "convenios",
     "dado": "o idConvenio escolhido"
    },
    {
     "capacidade": "planos",
     "dado": "o idPlano escolhido"
    }
   ],
   "origem_soul": {
    "tabela": "IT_AGENDA_CENTRAL (horário livre: CD_PACIENTE nulo e SN_BLOQUEADO N) dentro de uma AGENDA_CENTRAL liberada",
    "tela": "Soul, Cadastro de Agendas e a geração da agenda a partir da escala",
    "selo": "hipotese",
    "fonte": "dicionario-colunas.md (leitura de disponibilidade, pergunta 6 ao TI)"
   },
   "falha": {
    "vazio": "Nenhum horário livre nos 14 dias da janela. Com idConvenio ou idPlano que não existe a resposta é igual, por isso os ids só vêm dos elos anteriores.",
    "erro": "HTTP 500 quando falta um dos três ids ou ele vai vazio.",
    "fora_do_ar": "A homologação não respondeu no tempo limite, como em 15/11/2026; a Ana não oferece horário.",
    "bloqueado": "Faltam a especialidade, o convênio e o plano montados ao vivo."
   },
   "pedido": {
    "issue": "#73",
    "titulo": "Perguntar ao TI do hospital: mais horários de teste nas agendas de Cardiologia",
    "enviado_em": "2026-11-16",
    "dias": 15,
    "cobranca": "Fala, tudo certo?\nPassando pra lembrar do pedido que mandei em 16/11:\nmais horários de teste nas agendas de Cardiologia.\nJá faz 15 dias. Conseguiu olhar?\nQualquer coisa me chama."
   },
   "caminho_nome": "Consulta",
   "cor": "cinza",
   "ultimo_estado": {
    "estado": "bloqueado",
    "status": null,
    "resumo": null,
    "faltou": "sem especialidade, convênio e plano montados ao vivo",
    "data": "2026-12-01T14:03:41-03:00"
   }
  },
  "tipos_consulta": {
   "id": "tipos_consulta",
   "caminho": "consulta",
   "chamada": "GET /consultas/tipos",
   "tipo": "leitura",
   "promessa": "Lista os tipos de consulta (primeira consulta, retorno) que a agenda aceita.",
   "essencial": "Dá o idTipoMarcacao (primeira consulta ou retorno), que a marcação exige.",
   "depende_de": [
    {
     "capacidade": "horarios",
     "dado": "o idAgenda do horário escolhido"
    }
   ],
   "origem_soul": {
    "tabela": "TIP_MAR (tipos de marcação)",
    "tela": "Soul, tipos de marcação da agenda",
    "selo": "hipotese",
    "fonte": "perguntas-global-health.md (TIP_MAR, confiança média)"
   },
   "falha": {
    "vazio": "A agenda não tem tipo de consulta cadastrado; sem ele não há marcação.",
    "erro": "HTTP 500 quando chamada sem o idAgenda.",
    "fora_do_ar": "A homologação não respondeu no tempo limite; a marcação não fecha.",
    "bloqueado": "Sem horário livre não há idAgenda."
   },
   "pedido": {
    "issue": "#11",
    "titulo": "A Ana marca, remarca e cancela uma consulta de ponta a ponta",
    "enviado_em": null,
    "dias": null,
    "cobranca": null
   },
   "caminho_nome": "Consulta",
   "cor": "cinza",
   "ultimo_estado": {
    "estado": "bloqueado",
    "status": null,
    "resumo": null,
    "faltou": "sem horário livre (falta o idAgenda)",
    "data": "2026-12-01T14:03:41-03:00"
   }
  },
  "instrucoes_horario": {
   "id": "instrucoes_horario",
   "caminho": "consulta",
   "chamada": "GET /horarios/{id}/instrucoes",
   "tipo": "leitura",
   "promessa": "Devolve as instruções da consulta ou do exame naquele horário.",
   "essencial": "Responde se a consulta ou o exame pede preparo antes de marcar, com a instrução daquele horário.",
   "depende_de": [
    {
     "capacidade": "horarios",
     "dado": "o idHorario escolhido"
    },
    {
     "capacidade": "especialidades",
     "dado": "o idItemAgendamento da especialidade"
    },
    {
     "capacidade": "convenios",
     "dado": "o idConvenio escolhido"
    }
   ],
   "origem_soul": {
    "tabela": "Não identificada; candidatas: a orientação do item (ITEM_AGENDAMENTO) ou EXA_RX.DS_ORIENTACAO",
    "tela": "Não identificada",
    "selo": "hipotese",
    "fonte": "perguntas-global-health.md, pergunta 25"
   },
   "falha": {
    "vazio": "Sem instrução cadastrada para o horário.",
    "erro": "HTTP 500 com idHorario real (08/09/2026): defeito da Global Health, em aberto na pergunta 25.",
    "fora_do_ar": "A homologação não respondeu no tempo limite; a Ana não informa preparo.",
    "bloqueado": "Sem horário livre não há idHorario."
   },
   "pedido": null,
   "caminho_nome": "Consulta",
   "cor": "cinza",
   "ultimo_estado": {
    "estado": "bloqueado",
    "status": null,
    "resumo": null,
    "faltou": "sem horário livre (falta o idHorario)",
    "data": "2026-12-01T14:03:41-03:00"
   }
  },
  "anexos_exigidos": {
   "id": "anexos_exigidos",
   "caminho": "consulta",
   "chamada": "POST /anexos/agendamento",
   "tipo": "leitura",
   "promessa": "Diz quais arquivos o paciente precisa mandar para marcar (carteira, pedido médico).",
   "essencial": "Diz se o paciente precisa mandar carteirinha ou pedido médico antes de marcar, para a Ana pedir o arquivo na conversa.",
   "depende_de": [
    {
     "capacidade": "horarios",
     "dado": "o idHorario escolhido"
    },
    {
     "capacidade": "especialidades",
     "dado": "o idItemAgendamento da especialidade"
    },
    {
     "capacidade": "convenios",
     "dado": "o idConvenio escolhido"
    },
    {
     "capacidade": "planos",
     "dado": "o idPlano escolhido"
    }
   ],
   "origem_soul": {
    "tabela": "Configuração de anexos da Global Health; sem par conhecido no Soul",
    "tela": "Painel de Controle da Global Health",
    "selo": "hipotese",
    "fonte": "Contrato v1.10, pág. 8"
   },
   "falha": {
    "vazio": "Nenhum anexo exigido: a marcação segue sem arquivo.",
    "erro": "A Global Health recusou a consulta; com os quatro ids da cadeia, não é o esperado.",
    "fora_do_ar": "A homologação não respondeu no tempo limite; a Ana não sabe se precisa pedir arquivo.",
    "bloqueado": "Sem horário livre não há idHorario."
   },
   "pedido": {
    "issue": "#11",
    "titulo": "A Ana marca, remarca e cancela uma consulta de ponta a ponta",
    "enviado_em": null,
    "dias": null,
    "cobranca": null
   },
   "caminho_nome": "Consulta",
   "cor": "cinza",
   "ultimo_estado": {
    "estado": "bloqueado",
    "status": null,
    "resumo": null,
    "faltou": "sem horário livre (falta o idHorario)",
    "data": "2026-12-01T14:03:41-03:00"
   }
  },
  "agendar": {
   "id": "agendar",
   "caminho": "consulta",
   "chamada": "POST /horarios/agendar",
   "tipo": "escrita",
   "promessa": "Marca o horário para o paciente.",
   "essencial": "É o objetivo da Ana: marcar de verdade. Tudo antes dela serve para montar os ids que a marcação exige.",
   "depende_de": [
    {
     "capacidade": "pessoa_por_cpf",
     "dado": "o CPF do paciente com cadastro"
    },
    {
     "capacidade": "especialidades",
     "dado": "o idItemAgendamento da especialidade"
    },
    {
     "capacidade": "convenios",
     "dado": "o idConvenio escolhido"
    },
    {
     "capacidade": "planos",
     "dado": "o idPlano escolhido"
    },
    {
     "capacidade": "horarios",
     "dado": "o idHorario escolhido"
    },
    {
     "capacidade": "tipos_consulta",
     "dado": "o idTipoMarcacao"
    }
   ],
   "origem_soul": {
    "tabela": "IT_AGENDA_CENTRAL: marcar preenche o horário com paciente, item e convênio",
    "tela": "Soul, Cadastro de Agendas, aba Convênio (o vínculo que a marcação parece exigir)",
    "selo": "hipotese",
    "fonte": "dicionario-colunas.md (efetivação) e perguntas-global-health.md, pergunta 24"
   },
   "falha": {
    "vazio": "Escrita não devolve lista: o equivalente ao vazio é aceitar sem devolver o protocolo.",
    "erro": "HTTP 417 \"Não é possível agendar com o convênio escolhido\" com qualquer convênio (08/09/2026); a hipótese é falta do convênio na aba Convênio das agendas do Soul.",
    "fora_do_ar": "A homologação não respondeu no tempo limite; a Ana lista os agendamentos antes de tentar de novo, para não marcar duas vezes.",
    "bloqueado": "Escrita nunca roda pelo Mapa (ADR-0038); a prova é na bancada."
   },
   "pedido": {
    "issue": "#4",
    "titulo": "Perguntar ao TI do hospital: convênio nas agendas de Cardiologia (a marcação dá 417)",
    "enviado_em": "2026-11-16",
    "dias": 15,
    "cobranca": "Fala, tudo certo?\nPassando pra lembrar do pedido que mandei em 16/11:\nconvênio nas agendas de Cardiologia (a marcação dá 417).\nJá faz 15 dias. Conseguiu olhar?\nQualquer coisa me chama."
   },
   "caminho_nome": "Consulta",
   "cor": "vermelho",
   "ultimo_estado": {
    "estado": "erro",
    "status": 417,
    "resumo": null,
    "faltou": "Não é possível agendar com o convênio escolhido",
    "data": "2026-11-16T16:39"
   }
  },
  "exames": {
   "id": "exames",
   "caminho": "exame",
   "chamada": "GET /exames",
   "tipo": "leitura",
   "promessa": "Lista os exames publicados, pesquisando pelo texto digitado.",
   "essencial": "Abre a marcação de exame, com o idItemAgendamento do exame que a triagem e o preparo exigem.",
   "depende_de": [],
   "origem_soul": {
    "tabela": "ITEM_AGENDAMENTO (TP_ITEM I, imagem, ou L, laboratório) e EXA_RX",
    "tela": "Painel de Controle da Global Health, Agenda > Itens Agendamento",
    "selo": "hipotese",
    "fonte": "dicionario-colunas.md (ITEM_AGENDAMENTO e EXA_RX)"
   },
   "falha": {
    "vazio": "Nenhum exame publicado: falta cadastrar a agenda de exame no Soul e ligar no Painel, como era com a Cardiologia antes de 26/08/2026.",
    "erro": "A Global Health recusou a pesquisa; ela não depende de dado nosso, então é defeito ou token.",
    "fora_do_ar": "A homologação não respondeu no tempo limite; nenhuma marcação de exame começa.",
    "bloqueado": "Não fica bloqueada: é porta de entrada da cadeia do exame."
   },
   "pedido": {
    "issue": "#5",
    "titulo": "Perguntar ao TI do hospital: agenda de exame e agendas públicas no SoulMV de teste",
    "enviado_em": "2026-11-16",
    "dias": 15,
    "cobranca": "Fala, tudo certo?\nPassando pra lembrar do pedido que mandei em 16/11:\nagenda de exame e agendas públicas no SoulMV de teste.\nJá faz 15 dias. Conseguiu olhar?\nQualquer coisa me chama."
   },
   "caminho_nome": "Exame",
   "cor": "verde",
   "ultimo_estado": {
    "estado": "ok",
    "status": 200,
    "resumo": null,
    "faltou": null,
    "data": "2026-12-01T14:03:41-03:00"
   }
  },
  "perguntas_exame": {
   "id": "perguntas_exame",
   "caminho": "exame",
   "chamada": "GET /exames/perguntas",
   "tipo": "leitura",
   "promessa": "Lista as perguntas de triagem do exame; uma resposta pode impedir a marcação.",
   "essencial": "Faz a triagem do exame: uma resposta com impedeRealizacao S impede a marcação, e a Ana passa a conversa para humano.",
   "depende_de": [
    {
     "capacidade": "exames",
     "dado": "o idItemAgendamento do exame"
    },
    {
     "capacidade": "pessoa_por_cpf",
     "dado": "o CPF do paciente"
    }
   ],
   "origem_soul": {
    "tabela": "Não identificada no Soul",
    "tela": "Não identificada",
    "selo": "hipotese",
    "fonte": "Contrato v1.10, pág. 10"
   },
   "falha": {
    "vazio": "O exame não tem pergunta de triagem: a marcação segue.",
    "erro": "A Global Health recusou a busca; com exame publicado e CPF cadastrado, não é o esperado.",
    "fora_do_ar": "A homologação não respondeu no tempo limite; a Ana não marca exame sem a triagem.",
    "bloqueado": "Sem exame publicado, ou sem o paciente identificado pela busca por CPF."
   },
   "pedido": {
    "issue": "#5",
    "titulo": "Perguntar ao TI do hospital: agenda de exame e agendas públicas no SoulMV de teste",
    "enviado_em": "2026-11-16",
    "dias": 15,
    "cobranca": "Fala, tudo certo?\nPassando pra lembrar do pedido que mandei em 16/11:\nagenda de exame e agendas públicas no SoulMV de teste.\nJá faz 15 dias. Conseguiu olhar?\nQualquer coisa me chama."
   },
   "caminho_nome": "Exame",
   "cor": "amarelo",
   "ultimo_estado": {
    "estado": "vazio",
    "status": 200,
    "resumo": null,
    "faltou": "nenhuma pergunta de triagem",
    "data": "2026-12-01T14:03:41-03:00"
   }
  },
  "instrucao_geral_exame": {
   "id": "instrucao_geral_exame",
   "caminho": "exame",
   "chamada": "GET /exames/instrucaoGeral",
   "tipo": "leitura",
   "promessa": "Devolve o preparo geral do exame.",
   "essencial": "Dá o preparo do exame (jejum, por exemplo) para a Ana avisar antes de marcar.",
   "depende_de": [
    {
     "capacidade": "exames",
     "dado": "o idItemAgendamento do exame"
    }
   ],
   "origem_soul": {
    "tabela": "EXA_RX.DS_ORIENTACAO (o texto de preparo)",
    "tela": "Soul, cadastro do exame",
    "selo": "hipotese",
    "fonte": "dicionario-colunas.md (EXA_RX)"
   },
   "falha": {
    "vazio": "Sem instrução de preparo cadastrada para o exame.",
    "erro": "A Global Health recusou a busca; com exame publicado, não é o esperado.",
    "fora_do_ar": "A homologação não respondeu no tempo limite; a Ana não informa o preparo.",
    "bloqueado": "Sem exame publicado não há idItemAgendamento."
   },
   "pedido": {
    "issue": "#5",
    "titulo": "Perguntar ao TI do hospital: agenda de exame e agendas públicas no SoulMV de teste",
    "enviado_em": "2026-11-16",
    "dias": 15,
    "cobranca": "Fala, tudo certo?\nPassando pra lembrar do pedido que mandei em 16/11:\nagenda de exame e agendas públicas no SoulMV de teste.\nJá faz 15 dias. Conseguiu olhar?\nQualquer coisa me chama."
   },
   "caminho_nome": "Exame",
   "cor": "verde",
   "ultimo_estado": {
    "estado": "ok",
    "status": 200,
    "resumo": null,
    "faltou": null,
    "data": "2026-12-01T14:03:41-03:00"
   }
  },
  "enviar_anexo": {
   "id": "enviar_anexo",
   "caminho": "exame",
   "chamada": "POST /anexos/upload",
   "tipo": "escrita",
   "promessa": "Sobe um arquivo do paciente (imagem ou PDF) para a Global Health.",
   "essencial": "Leva o pedido médico ou a carteirinha que o paciente mandou no WhatsApp para a Global Health, quando o exame exige.",
   "depende_de": [
    {
     "capacidade": "anexos_exigidos",
     "dado": "o anexo exigido e o seu identificador"
    }
   ],
   "origem_soul": {
    "tabela": "Nenhuma no Soul: o arquivo vai para o armazenamento da Global Health (S3)",
    "tela": "Nenhuma",
    "selo": "hipotese",
    "fonte": "Contrato v1.10, pág. 9, e perguntas-global-health.md, pergunta 14"
   },
   "falha": {
    "vazio": "Escrita não devolve lista: o equivalente ao vazio é aceitar o arquivo sem devolver o identificador.",
    "erro": "Formato ou tamanho fora do aceito, ou uma URL de origem que a Global Health não consegue ler (pergunta 14).",
    "fora_do_ar": "A homologação não respondeu no tempo limite; a Ana não sabe se o arquivo subiu.",
    "bloqueado": "Escrita nunca roda pelo Mapa (ADR-0038); e exige um anexo exigido e uma URL pública."
   },
   "pedido": {
    "issue": "#5",
    "titulo": "Perguntar ao TI do hospital: agenda de exame e agendas públicas no SoulMV de teste",
    "enviado_em": "2026-11-16",
    "dias": 15,
    "cobranca": "Fala, tudo certo?\nPassando pra lembrar do pedido que mandei em 16/11:\nagenda de exame e agendas públicas no SoulMV de teste.\nJá faz 15 dias. Conseguiu olhar?\nQualquer coisa me chama."
   },
   "caminho_nome": "Exame",
   "cor": "cinza",
   "ultimo_estado": {
    "estado": "sem_registro",
    "status": null,
    "resumo": null,
    "faltou": null,
    "data": null
   }
  },
  "listar_agendamentos": {
   "id": "listar_agendamentos",
   "caminho": "gestao",
   "chamada": "GET /agendamentos",
   "tipo": "leitura",
   "promessa": "Lista os agendamentos ativos do paciente.",
   "essencial": "Deixa a Ana responder quando é a consulta do paciente e é o primeiro passo para remarcar ou cancelar; também confirma se uma marcação gravou depois de um tempo esgotado.",
   "depende_de": [
    {
     "capacidade": "pessoa_por_cpf",
     "dado": "o CPF do paciente"
    }
   ],
   "origem_soul": {
    "tabela": "IT_AGENDA_CENTRAL (os horários ainda por vir marcados para o paciente)",
    "tela": "Soul, agenda central",
    "selo": "hipotese",
    "fonte": "dicionario-colunas.md e perguntas-global-health.md, pergunta 7"
   },
   "falha": {
    "vazio": "Nenhum agendamento ativo; com o paciente-sonda é o esperado, porque nenhuma marcação fechou.",
    "erro": "HTTP 500 quando o tipoAgendamento vai em minúsculo: o valor exige caixa alta.",
    "fora_do_ar": "A homologação não respondeu no tempo limite; a Ana não diz ao paciente quando é a consulta.",
    "bloqueado": "Sem o paciente identificado pela busca por CPF."
   },
   "pedido": {
    "issue": "#11",
    "titulo": "A Ana marca, remarca e cancela uma consulta de ponta a ponta",
    "enviado_em": null,
    "dias": null,
    "cobranca": null
   },
   "caminho_nome": "Gestão",
   "cor": "amarelo",
   "ultimo_estado": {
    "estado": "vazio",
    "status": 200,
    "resumo": null,
    "faltou": "nenhum agendamento",
    "data": "2026-12-01T14:03:41-03:00"
   }
  },
  "detalhe_agendamento": {
   "id": "detalhe_agendamento",
   "caminho": "gestao",
   "chamada": "GET /agendamentos/{id}",
   "tipo": "leitura",
   "promessa": "Devolve os dados de um agendamento.",
   "essencial": "Mostra data, médico e status de uma marcação, para confirmar ao paciente ou conferir depois de um erro.",
   "depende_de": [
    {
     "capacidade": "listar_agendamentos",
     "dado": "o id do agendamento"
    }
   ],
   "origem_soul": {
    "tabela": "IT_AGENDA_CENTRAL (TP_SITUACAO e HR_AGENDA)",
    "tela": "Soul, agenda central",
    "selo": "hipotese",
    "fonte": "dicionario-colunas.md (IT_AGENDA_CENTRAL)"
   },
   "falha": {
    "vazio": "Agendamento não encontrado pelo id.",
    "erro": "A Global Health recusou a busca; com id que veio da lista, não é o esperado.",
    "fora_do_ar": "A homologação não respondeu no tempo limite; a Ana não confirma a marcação.",
    "bloqueado": "Sem agendamento na lista não há id para detalhar."
   },
   "pedido": {
    "issue": "#11",
    "titulo": "A Ana marca, remarca e cancela uma consulta de ponta a ponta",
    "enviado_em": null,
    "dias": null,
    "cobranca": null
   },
   "caminho_nome": "Gestão",
   "cor": "cinza",
   "ultimo_estado": {
    "estado": "bloqueado",
    "status": null,
    "resumo": null,
    "faltou": "sem agendamento para detalhar",
    "data": "2026-12-01T14:03:41-03:00"
   }
  },
  "reagendar": {
   "id": "reagendar",
   "caminho": "gestao",
   "chamada": "POST /horarios/reagendar",
   "tipo": "escrita",
   "promessa": "Troca o horário de um agendamento.",
   "essencial": "Troca o horário sem o paciente precisar ligar para a central.",
   "depende_de": [
    {
     "capacidade": "listar_agendamentos",
     "dado": "o id do agendamento"
    },
    {
     "capacidade": "horarios",
     "dado": "o novo idHorario"
    }
   ],
   "origem_soul": {
    "tabela": "IT_AGENDA_CENTRAL: libera um horário e preenche outro",
    "tela": "Soul, agenda central",
    "selo": "hipotese",
    "fonte": "dicionario-colunas.md (se a API usa o TP_SITUACAO ainda é a confirmar)"
   },
   "falha": {
    "vazio": "Escrita não devolve lista: o equivalente ao vazio é aceitar sem devolver o novo horário.",
    "erro": "A Global Health recusou; enquanto a marcação recusar todo convênio (pergunta 24), não há o que remarcar.",
    "fora_do_ar": "A homologação não respondeu no tempo limite; a Ana confere a lista antes de tentar de novo.",
    "bloqueado": "Escrita nunca roda pelo Mapa (ADR-0038); grava no Soul e fica para a bancada."
   },
   "pedido": {
    "issue": "#11",
    "titulo": "A Ana marca, remarca e cancela uma consulta de ponta a ponta",
    "enviado_em": null,
    "dias": null,
    "cobranca": null
   },
   "caminho_nome": "Gestão",
   "cor": "cinza",
   "ultimo_estado": {
    "estado": "sem_registro",
    "status": null,
    "resumo": null,
    "faltou": null,
    "data": null
   }
  },
  "cancelar": {
   "id": "cancelar",
   "caminho": "gestao",
   "chamada": "DELETE /agendamentos/{id}",
   "tipo": "escrita",
   "promessa": "Cancela um agendamento.",
   "essencial": "Libera o horário quando o paciente desiste, devolvendo a vaga para outro e reduzindo a falta.",
   "depende_de": [
    {
     "capacidade": "listar_agendamentos",
     "dado": "o id do agendamento"
    }
   ],
   "origem_soul": {
    "tabela": "IT_AGENDA_CENTRAL (TP_SITUACAO C, cancelado)",
    "tela": "Soul, agenda central",
    "selo": "hipotese",
    "fonte": "dicionario-colunas.md (cancelamento como TP_SITUACAO C, a confirmar)"
   },
   "falha": {
    "vazio": "Escrita não devolve lista: o equivalente ao vazio é aceitar sem confirmar o cancelamento.",
    "erro": "A Global Health recusou; com id que não veio da lista, é o esperado.",
    "fora_do_ar": "A homologação não respondeu no tempo limite; a Ana confere a lista para saber se cancelou.",
    "bloqueado": "Escrita nunca roda pelo Mapa (ADR-0038); grava no Soul e fica para a bancada."
   },
   "pedido": {
    "issue": "#11",
    "titulo": "A Ana marca, remarca e cancela uma consulta de ponta a ponta",
    "enviado_em": null,
    "dias": null,
    "cobranca": null
   },
   "caminho_nome": "Gestão",
   "cor": "cinza",
   "ultimo_estado": {
    "estado": "sem_registro",
    "status": null,
    "resumo": null,
    "faltou": null,
    "data": null
   }
  }
 },
 "estudos": [
  {
   "fonte": "ana/api-mv/cadeias-gh.md",
   "titulo": "Cadeias da API GH (homologação): as histórias encadeadas e o que cada uma prova",
   "texto": "> Documento de referência da aba **Global Health** do Ana OS (`os/index.html#global-health`, motor em `os/assets/cadeias-motor.js` desde o ADR-0030; a página original está em `os/arquivo/cadeias.html`). Uma cadeia é uma\n> sequência de chamadas em que a resposta de um elo alimenta o seguinte, contando uma história\n> real do hospital. Diferente da bancada (endpoint solto), a cadeia prova o encadeamento.\n> Ambiente: SOMENTE homologação (o endereço fica no `HOMOLOG` do `scripts/mapa-gh.py`, fora da página do Entendimento). Produção jamais."
  },
  {
   "fonte": "ana/api-mv/cadeias-gh.md",
   "titulo": "Por que cadeias",
   "texto": "Uma resposta 200 solta não prova nada: mock devolve 200. O que prova um sistema vivo é a\n**consequência encadeada**: o que eu crio num POST aparece no GET seguinte; o id que um GET\ndevolve é aceito pelo POST dependente; um dado incompleto é recusado com a regra de negócio\ncerta. As seis cadeias abaixo cobrem os **22 endpoints** do catálogo da API de agendamento\nWhatsApp (Mapa das APIs do Ana OS); os elos que a GH-19 seca aparecem como bloqueados e\ndestravam sozinhos quando a massa for publicada. Na página, cada elo executado expõe por\nclique o **payload enviado** (método, path, query, body) e a **resposta crua**; os dados\nmocados de escrita são regenerados aleatoriamente a cada execução (CPF, telefone, nascimento,\nsexo), sempre com o nome-prefixo `TESTE DEMO ANA VITTA`."
  },
  {
   "fonte": "ana/api-mv/cadeias-gh.md",
   "titulo": "Cadeia A: paciente novo chega pelo WhatsApp",
   "texto": "A prova de criação com releitura. Executável hoje, de ponta a ponta.\n\n| Elo | Chamada | O que prova |\n|---|---|---|\n| A1 | `GET /pessoas?cpf=<sintético>` | Fotografia do antes: 0 encontrados |\n| A2 | `POST /pessoas` (nome TESTE DEMO ANA VITTA) | A API aceita o cadastro e devolve o id na hora |\n| A3 | `GET /pessoas?cpf=<o mesmo>` | O cadastro que não existia segundos antes agora volta completo |\n| A4 | `GET /pessoas?telefone=<o mesmo>` | O caminho da Ana no WhatsApp: achar o paciente pelo número que conversa |\n| A5 | `GET /agendamentos?cpf=<o mesmo>&tipoAgendamento=CONSULTA` | Coerência: paciente novo tem histórico vazio (200 com lista vazia é o certo) |\n\nRegras da demo: CPF **sempre sintético** (gerado com dígito verificador válido, nunca real),\nnome sempre `TESTE DEMO ANA VITTA`. Não existe DELETE de pessoas na API: cada execução deixa\n1 cadastro de teste no banco SaaS da GH (inofensivo por definição; o sonda vive lá desde julho)."
  },
  {
   "fonte": "ana/api-mv/cadeias-gh.md",
   "titulo": "Cadeia B: paciente conhecido (o sonda)",
   "texto": "Persistência: o que foi criado há um mês continua lá.\n\n| Elo | Chamada | O que prova |\n|---|---|---|\n| B1 | `GET /pessoas?cpf=***` | O paciente-sonda (id 1681, criado 07/jul) volta íntegro |\n| B2 | `GET /carteiras?cpf=<sonda>` | 200 com lista vazia: nunca criamos carteira para ele (coerente) |\n| B3 | `GET /agendamentos?cpf=<sonda>` | 200 com lista vazia: nunca finalizamos agendamento (coerente) |"
  },
  {
   "fonte": "ana/api-mv/cadeias-gh.md",
   "titulo": "Cadeia C: convênio e carteiras (a árvore inteira, e a API validando)",
   "texto": "O fluxo certo: `GET /convenios` → `GET /convenios/{id}/planos` → `.../subPlanos` →\n`POST /carteiras` → `DELETE /carteiras/{id}`. Hoje a raiz está **seca** (GH-19), então os\nníveis da árvore ficam bloqueados e a cadeia prova que a API **valida de verdade**:\n\n| Elo | Chamada | Estado hoje |\n|---|---|---|\n| C1 | `GET /convenios` | 200 com lista vazia (massa não publicada: GH-19) |\n| C2 | `GET /convenios/{idConvenio}/planos` | Bloqueado: sem idConvenio real |\n| C3 | `GET .../planos/{idPlano}/subPlanos` | Bloqueado: sem idPlano real |\n| C4 | `POST /carteiras` deliberadamente incompleto | **HTTP 417** com a regra de negócio: `nrCarteira é obrigatório.` Um mock aceitaria qualquer coisa |\n| C5 | `DELETE /carteiras/{id}` | Bloqueado: sem carteira criada não há id para excluir |\n\nAchado de campo (06/ago/2026): o campo se chama **`nrCarteira`** (não `numeroCarteira`), e o\nformato de erro é o `{\"mensagens\":[{\"tipo\":\"ERROR\",...}]}` já visto no smoke de 07/jul.\n\nSegundo achado de validação (06/ago/2026, no `POST /pessoas`): **o nome não pode conter\nnúmeros** (HTTP 417 \"O nome da pessoa não pode conter números.\"). Por isso a variação dos\nnomes de teste da página usa o alfabeto fonético (TESTE DEMO ANA VITTA ALFA, BRAVO, ...),\nnunca sufixo numérico. Relevante para a Ana em produção: nome vindo do WhatsApp precisa de\nsanitização antes do cadastro."
  },
  {
   "fonte": "ana/api-mv/cadeias-gh.md",
   "titulo": "Cadeia D: agendar consulta (a vitrine, bloqueada no elo 1)",
   "texto": "O fluxo completo da documentação: especialidade → prestadores → convênio → horários →\ninstruções e tipo → finalização.\n\n| Elo | Chamada | Estado em 26/ago/2026 |\n|---|---|---|\n| D1 | `GET /consultas?pesquisa=CARDIOLOGIA` | **OK**: item `1843, Consulta Cardiologica`, `bloqueado: false` |\n| D2 | `GET /prestadores?idItemAgendamento=1843` | **OK**: 4 prestadores (21 Amanda, 51 Charles, 140 Norvandia, 160 Ricardo) |\n| D3 | `GET /convenios?idItemAgendamento=1843&size=100` | **OK**: 32 convênios, `Particular` no id 3 |\n| D3b | `GET /convenios/3/planos?idItemAgendamento=1843` | **OK**: Particular Apartamento (2), Particular Enfermaria (1) |\n| D4 | `GET /agendas/v2` com os **três** ids | **OK**: 4 horários, 3 agendas (990, 994, 1010), 2 dias (27 e 28/08) |\n| D5 | `GET /horarios/{id}/instrucoes` | Nunca exercitado; agora tem idHorario real para tentar |\n| D6 | `GET /consultas/tipos?idAgenda=1010` | Nunca exercitado; agora tem idAgenda real para tentar |\n| D7 | `POST /horarios/agendar` (a finalização) | Nunca roda da página; é onde a Prova no banco e a GH-18 vivem |\n\n**A cadeia D destravou em 26/ago/2026 (V31), e não foi a Global Health que destravou.** A agenda de\nCardiologia já estava cadastrada; o que faltava era o botão do médico ligado na tela\n`Agenda > Itens Agendamento` do Painel de Controle de homologação. Prova de que o botão é o mecanismo:\no D2 devolve exatamente os prestadores que estão ligados na tela, e nenhum dos desligados. Provado duas\nvezes no mesmo dia: com dois botões ligados a API devolvia 2 prestadores e 2 horários; o Pedro ligou\nNorvandia (140) e Ricardo (160) na tela e a API passou a devolver **4 prestadores, 4 horários, 3 agendas\ne 2 dias**, sem nenhuma outra mudança. Charles (51) segue publicado e **sem horário livre**: estar na\ntela publica o médico, ter horário depende da escala no SoulMV."
  },
  {
   "fonte": "ana/api-mv/cadeias-gh.md",
   "titulo": "O contrato do D4, medido a duro",
   "texto": "- `/agendas/v2` exige os **três** parâmetros: `idItemAgendamento`, `idConvenio` e `idPlano`. Faltando\n  qualquer um, HTTP 500 \"Erro interno\". Com o parâmetro presente mas **vazio**, 500 igual.\n- **Id inexistente NÃO dá erro.** `idConvenio=999` ou `idPlano=999` responde HTTP 200 com\n  `agendas: []`, indistinguível de \"sem horário livre\". A única defesa é nunca chamar com id que não\n  veio do elo anterior.\n- Opcionais que funcionam: `idPrestador` e `dataInicial`. A janela padrão é de 14 dias\n  (`diasPesquisados: 14`), com `dataPaginaSeguinte` para avançar.\n- Resposta aninhada: `agendas[]` → `prestadores[]` → `horarios[]`."
  },
  {
   "fonte": "ana/api-mv/cadeias-gh.md",
   "titulo": "O D3 responde cobertura, e isso virou decisão (ADR-0025)",
   "texto": "`GET /convenios` é escopado pelo item agendável, ou seja, pela especialidade:\n\n```\nidItemAgendamento=1843     -> 32 convênios\nidItemAgendamento=1        -> 0\nidItemAgendamento=1842     -> 0\nidItemAgendamento=999999   -> 0\n(sem o parâmetro)          -> 0\n```\n\nPor isso a Ana deixou de ler a tabela curada do app do hospital para responder cobertura de convênio:\na agenda online é a fonte, e as duas já divergiam (a tabela tinha Amil, Golden Cross e Hapvida, que a\nagenda de Cardiologia não tem). Ver `docs/adr/0025-cobertura-de-convenio-vem-da-agenda-online.md`."
  },
  {
   "fonte": "ana/api-mv/cadeias-gh.md",
   "titulo": "Cadeia E: agendar exame (triagem, instruções e anexos)",
   "texto": "O que o exame tem que a consulta não tem: triagem que pode **impedir** o agendamento\n(`impedeRealizacao = S` escala para humano), preparo, e anexos que sobem para o S3 da GH.\n\n| Elo | Chamada | Estado hoje |\n|---|---|---|\n| E1 | `GET /exames` | 200 com lista vazia (GH-19): sem `idExame`, nada a jusante |\n| E2 | `GET /exames/perguntas` | Bloqueado: exige idExame |\n| E3 | `GET /exames/instrucaoGeral` | Bloqueado: exige idExame |\n| E4 | `POST /anexos/agendamento` (anexos exigidos) | Bloqueado: exige o contexto do agendamento |\n| E5 | `POST /anexos/upload` | Bloqueado: escrita no SaaS GH, exige anexo exigido e URL pública |\n| E6 | `POST /horarios/agendar` | Nunca roda da página (finalização) |"
  },
  {
   "fonte": "ana/api-mv/cadeias-gh.md",
   "titulo": "Cadeia F: gerir o que foi agendado",
   "texto": "| Elo | Chamada | Estado hoje |\n|---|---|---|\n| F1 | `GET /agendamentos?cpf&tipoAgendamento=CONSULTA` | Roda ao vivo; enum exige CAIXA ALTA (minúsculo = 500) |\n| F2 | `GET /agendamentos/{id}` | Bloqueado: lista vazia, sem id para detalhar |\n| F3 | `POST /horarios/reagendar` | Nunca roda da página (finalização, grava no Oracle) |\n| F4 | `DELETE /agendamentos/{id}` (cancelar) | Nunca roda da página (finalização, grava no Oracle) |"
  },
  {
   "fonte": "ana/api-mv/cadeias-gh.md",
   "titulo": "Evidência empírica de 06/ago/2026 (rodada pela sessão, ao vivo)",
   "texto": "- Auth e leitura OK: sonda encontrada em ~640ms; `GET /agendamentos` 200.\n- Catálogo AINDA vazio: `/consultas`, `/exames`, `/convenios`, `/prestadores` com `conteudo: []`.\n- `/agendas/v2` e `/consultas/tipos` sem parâmetros de elo anterior: HTTP 500.\n- Cadeia A completa: CPF sintético *** criado como **id 1685** (`TESTE CADEIA ANA VITTA`),\n  relido por CPF e por telefone no segundo seguinte; agendamentos do novo vazios como esperado.\n- Cadeia C: 417 `nrCarteira é obrigatório.` ao POST incompleto.\n- Placar: 9 chamadas OK, 2 vazios esperados, 1 recusa correta, 1 cadeia bloqueada por pendência externa.\n- Pacientes de teste nossos na homolog: 1681 (sonda, 07/jul), 1685 (cadeia via sessão, 06/ago),\n  1686 (ensaio da página no Chrome, 06/ago) e 1688 (prova do fix do nome sem números, 06/ago)."
  },
  {
   "fonte": "ana/api-mv/cadeias-gh.md",
   "titulo": "Redesenho de 08/set/2026: elo a elo, com a conversa da Ana ao lado (ADR-0027)",
   "texto": "A página passou a responder \"como a Ana achou isso\" e não só \"funcionou\". Cada elo tem botão próprio\n(\"Rodar elo\"), o contexto da cadeia sobrevive entre cliques (o elo 4 só destrava com os três ids dos\nelos 1 a 3), a **entrada** lista cada campo com o valor, de qual elo veio e por quê, e a **saída**\nlista o que segue e para qual elo. A coluna direita de cada elo é a **conversa da Ana pareada**:\npaciente, ferramentas chamadas (selo de origem; \"não tem\" onde a Ana não pode chamar) e a mensagem\ndela, montada com a resposta real quando dá (a lista numerada do `/agendas/v2`). Elos \"só conversa\"\ncobrem o que sai da Global Health (preço na API do Hospital, handoff). Os quatro elos da Seção 2.3.1\nsão funções compartilhadas entre a Cadeia C (convênio pelo nome, ADR-0025) e a Cadeia D (particular)."
  },
  {
   "fonte": "ana/api-mv/cadeias-gh.md",
   "titulo": "A conversa real que a Cadeia D reproduz (Telegram, 08/set/2026, conversa 148 na plataforma)",
   "texto": "| Turno | Chamada | Entrada | Saída que seguiu |\n|---|---|---|---|\n| 11:31 | `consultar_precos_consultas` (API do Hospital) | `especialidade=Cardiologia` | R$ 380 |\n| 11:32 | `buscar_paciente_por_cpf` | CPF do Pedro | vazio (sem cadastro; a Ana seguiu) |\n| 11:33 | `consultar_especialidades_agenda` | `pesquisa=CARDIOLOGIA` | `id 1843` Consulta Cardiologica |\n| 11:33 | `consultar_convenios_agenda` | `idItemAgendamento=1843` (size 100) | 33 convênios; escolhido `Particular` id 3 |\n| 11:33 | `consultar_planos_convenio` | `idConvenio=3`, `idItemAgendamento=1843` | `Particular Apartamento` id 2 (o primeiro) |\n| 11:33 | `consultar_horarios_livres` | `1843`, `3`, `2` | 3 horários, janela 24/09 a 07/10 (14 dias, padrão da GH) |\n\nCinco chamadas à Global Health, uma à API do Hospital, uma nativa (`assign_label`), 21 segundos entre\na primeira e a última do turno de agenda. A janela de 14 dias não é escolha da Ana: a tool 9 não manda\ndata, a GH decide (`diasPesquisados: 14`, `dataPaginaSeguinte` para avançar). O plano id 2 é a regra\nda tool 14 (\"o primeiro da lista\"), não uma escolha do paciente."
  },
  {
   "fonte": "ana/api-mv/cadeias-gh.md",
   "titulo": "Estado dos endpoints em 08/set/2026 (medido pela página e por sonda direta)",
   "texto": "- `/consultas?pesquisa=CARDIOLOGIA`: OK, item 1843. `ORTOPEDIA`: vazio (só Cardiologia publicada).\n- `/prestadores?idItemAgendamento=1843`: 4 publicados (21 Amanda, 51 Charles, 140 Norvandia, 160 Ricardo).\n- `/convenios?idItemAgendamento=1843&size=100`: **33** (o registro de 26/ago dizia 32). Duas linhas com\n  `particular = true`: `Particular` (3) e `Funcionario` (46). A descrição da tool 13 fala \"a linha\" no singular.\n- `/convenios/3/planos`: Particular Apartamento (2, ordem 1), Particular Enfermaria (1). `subPlanos`: vazio.\n- `/agendas/v2` com os três ids: 3 horários (Norvandia 24/09 09:28 e 29/09 08:16; Amanda 25/09 08:56).\n- `/consultas/tipos?idAgenda=1772`: OK, CONSULTA SUBSEQUENTE (15) e PRIMEIRA CONSULTA (1). Primeira vez exercitado com id real.\n- `/horarios/44585/instrucoes`: **HTTP 500 com idHorario real** (\"Erro interno\"). Achado novo: endpoint quebrado\n  ou sem instrução cadastrada. Pergunta para a Global Health.\n- `/exames` (com e sem `pesquisa`): vazio. A agenda de exames está como a de Cardiologia estava antes de 26/ago:\n  falta cadastrar no Soul TST e ligar no Painel GH.\n- `/agendamentos?cpf=<sonda>&tipoAgendamento=CONSULTA`: vazio (nunca finalizamos)."
  },
  {
   "fonte": "ana/api-mv/cadeias-gh.md",
   "titulo": "Perguntas em aberto que a página deixa à mostra",
   "texto": "1. Por que a janela do `/agendas/v2` começa em 24/09 e não hoje? Antecedência mínima do Painel, ou primeiro dia com vaga? (GH)\n2. O `/horarios/{id}/instrucoes` deveria responder algo com id real? (GH)\n3. Plano padrão do particular: perguntar ao paciente (Apartamento ou Enfermaria) ou fixar? (programa; hoje \"o primeiro da lista\")\n4. Trocar na tool 13 \"a linha cujo campo particular é verdadeiro\" por \"a linha de nome Particular\" (Funcionario também tem a marca)."
  },
  {
   "fonte": "ana/api-mv/cadeias-gh.md",
   "titulo": "Prova da finalização, 08/set/2026: a API recusa agendar com qualquer convênio (HTTP 417)",
   "texto": "Ato deliberado, autorizado pelo Pedro na sessão de 08/set, rodado pelo proxy `/api/gh` do Ana OS (o\nmesmo caminho da Bancada), na homologação, com o paciente-sonda (***, id 1681). Primeira vez\nque o `POST /horarios/agendar` foi chamado neste programa.\n\nCadeia montada ao vivo antes da escrita: item 1843 → convênio Particular 3 → plano Apartamento 2 →\n`/agendas/v2` com 3 horários → `/consultas/tipos?idAgenda=1772` com PRIMEIRA CONSULTA (id 1).\nFoto do antes: `GET /agendamentos?cpf=<sonda>&tipoAgendamento=CONSULTA` vazio.\n\n| Tentativa | Convênio / plano | Horário | Resultado |\n|---|---|---|---|\n| 1 | Particular (3) / Apartamento (2) | 44585, Norvandia 24/09 09:28 | **417** \"Não é possível agendar com o convênio escolhido\" |\n| 2 | Particular (3) / Enfermaria (1) | 44585 | **417**, mesma mensagem |\n| 3 | Unimed Do Brasil (8) / Alfa (1), `nrCarteira` *** | 44585 | **417**, mesma mensagem |\n\nFoto do depois: lista continua vazia. Nada foi gravado. Não houve o que cancelar.\n\nO que isso diz: **todos os campos obrigatórios do body a cadeia já produz** (`cpf`, `idItemAgendamento`,\n`idConvenio`, `idPlano`, `idHorario`, `idTipoMarcacao`; `idSubPlano` nulo porque o Particular não tem;\n`nrCarteira` só para convênio; `respostas` e `anexos` só para exame). O bloqueio não é dado que falta,\né configuração do lado da Global Health ou do Soul: o `/agendas/v2` oferece o horário para o convênio e\no `/horarios/agendar` recusa o mesmo convênio. Hipótese principal, lida no tutorial oficial da MV (`tutorial-agenda-online-gh.pdf`, pág. 3): as agendas de\nCardiologia do Soul TST **não têm convênio na aba Convênio** do Cadastro de Agendas, e a flag \"Exibir agendas\nque não tem convênio associado\" do Backoffice GH faz o `/agendas/v2` mostrar horário mesmo assim; a finalização\nexige o vínculo e recusa. A correção é no Soul (analista de TI): adicionar PARTICULAR e UNIMED DO BRASIL na aba\nConvênio das agendas, com plano permitindo atendimento Ambulatorial e a empresa do hospital cadastrada no plano.\nVirou a pergunta 24 de `perguntas-global-health.md` e o Passo 0 de `prompt-agendamento-fim-a-fim.md`.\n\nArmadilha encontrada no mesmo dia: no Painel GH, dentro da agenda (Itens Agendamento > Consulta Cardiologica >\nagenda da Norvandia), a aba **\"Convênios e planos\" é uma lista de PROIBIDOS** (\"serão proibidos para esta agenda\").\nO Pedro adicionou Particular e Unimed ali achando que era o De/Para, e removeu em seguida. Essa lista precisa ficar vazia."
  },
  {
   "fonte": "ana/api-mv/perguntas-global-health.md",
   "titulo": "Perguntas técnicas: Global Health e TI do hospital",
   "texto": "> Frente 7 da pesquisa ultracode (03/jul/2026). Resultado da leitura integral da doc oficial da API (`doc_whatsapp_agendamento_1.10.pdf`, 16 páginas; o portal oficial apidocs.globalhealth.mv publica a mesma v1.10 como vigente em jul/2026), da validação do desenho das 7 tools (`docs/02`) contra a doc, e da pesquisa pública do modelo de dados MV (Soul MV/MV2000, esquema DBAMV) em queries reais de hospitais em produção no GitHub. **Nenhuma conexão com banco foi feita** (exploração SQL é a Trilha 1, em outra sessão)."
  },
  {
   "fonte": "ana/api-mv/perguntas-global-health.md",
   "titulo": "Sumário do que a validação encontrou",
   "texto": "1. A doc v1.10 cobre ~23 endpoints de agendamento eletivo. Autenticação por header `Token` estático, sem OAuth, sem expiração documentada. **O desenho das 7 tools está aderente: todos os endpoints usados existem e os parâmetros principais batem.** Foram encontradas 8 divergências/lacunas (abaixo), 1 grave.\n2. A doc é omissa em tudo que é operacional: nenhum código HTTP de erro, nenhum rate limit, timeout, política de token ou webhook. O único formato de erro documentado é `{\"sucesso\": false, \"mensagemErro\": \"...\"}` no `/horarios/agendar`.\n3. **Para o pós-atendimento a API não serve:** só expõe agendamentos ATIVOS (futuros) por CPF; nada de atendimento realizado, comparecimento, desfecho ou motivo de alta. O pós-atendimento nasce da leitura direta do Oracle (Trilha 1). Ponto de contato entre os dois mundos: `ATENDIME_GLOBAL_HEALTH` (lado MV) e o `protocolo`/`id` (lado GH).\n4. **Atenção ao nome da tabela de desfecho:** no MV clássico ela se chama **`MOT_ALT`** (colunas `CD_MOT_ALT`, `DS_MOT_ALT`, `TP_MOT_ALTA`, `SN_ATIVO`), não `MOTIVO_ALTA`, e `TP_MOT_ALTA = 'O'` identifica óbito (confirmado em queries de produção de outros hospitais MV). As queries da Trilha 1 no `roadmap/TODO.md` devem incluir os dois nomes."
  },
  {
   "fonte": "ana/api-mv/perguntas-global-health.md",
   "titulo": "Divergências do desenho das 7 tools vs doc v1.10 (corrigir no docs/02 antes de construir)",
   "texto": "| # | Gravidade | Divergência | Correção |\n|---|---|---|---|\n| D1 | **Grave** | O fluxo \"particular\" do T2 pula `GET /convenios` e chamaria `/agendas/v2` sem `idConvenio`/`idPlano`. A doc NÃO marca esses parâmetros como opcionais (ao contrário de `idSubPlano`, `idPrestador`, `dataInicial`), e \"particular\" é um convênio como outro qualquer, com id próprio e flag `particular: true` no `GET /convenios`. Comportamento sem `idConvenio` é indefinido. | SEMPRE resolver o convênio, inclusive particular (filtrar `particular == true` na lista) e passar `idConvenio`/`idPlano`. Perguntar o id do convênio particular do hospital (pergunta GH-17). |\n| D2 | Média | T2 aceita input `medico` mas o subfluxo nunca resolve nome → `idPrestador` (falta chamada a `GET /prestadores?pesquisa=&idItemAgendamento=`). | Incluir o passo, tratando 0 ou >1 resultados; usar `somentePrestadoresComHorario=true`. |\n| D3 | Média | T4 lê `idHorario` do ESTADO, mas nada grava o horário escolhido no ESTADO (o `mapa` guarda todos, ninguém persiste a escolha). `POST /anexos/agendamento` exige `idHorario`. | T3 grava `horarioEscolhido: {ordem, idHorario, idAgenda}` no `agendamento_estado` (ou T4 recebe `numero_escolhido` da IA). |\n| D4 | Média | `impedeRealizacao='N'` com `mensagem` não é tratado: a doc exige exibir a mensagem mesmo quando a alternativa NÃO impede (ex.: aviso de preparo). O desenho só trata o 'S'. | Concatenar as mensagens das alternativas 'N' escolhidas na resposta ao paciente. |\n| D5 | Baixa | `modoHorarios` ignorado. O default `UM_POR_TURNO` retorna 1 horário por turno por dia; quando o paciente pedir \"todos os horários de terça\", o T2 não tem como listar (`modoHorarios=TODOS` + `data=`). | Aceitar a limitação no MVP ou adicionar input `dia_especifico?`. |\n| D6 | Baixa | Campo `ordemChegada: true` no horário não tratado (provável agenda por ordem de chegada, sem hora fixa; semântica não documentada). | Sufixo \"(ordem de chegada)\" na lista após confirmar com a GH (pergunta GH-9). |\n| D7 | Baixa | Endpoints úteis não usados: `GET /carteiras?cpf=` (pré-preencher convênio/plano/carteirinha de paciente recorrente); `GET /agendamentos/{id}` com `status` (verificação pós-`ERRO_API`, resolve a idempotência do edge case 7); `GET /horarios/{id}/instrucoes` e `/exames/instrucaoGeral` (responder \"precisa de jejum?\" ANTES de efetivar). | Candidatos à v2 das tools; o `GET /agendamentos` como verificação pós-timeout deve entrar já no MVP. |\n| D8 | Informativa | `GET /pessoas?telefone=` existe e o telefone do WhatsApp já é input FIXO: lookup por telefone antes de pedir CPF reduziria fricção. | Manter CPF como confirmação de identidade (o telefone pode ser de terceiro); usar o lookup como atalho. |"
  },
  {
   "fonte": "ana/api-mv/perguntas-global-health.md",
   "titulo": "O que a doc NÃO responde (vira pergunta)",
   "texto": "Códigos HTTP de erro por endpoint; formato de erro geral (o `{sucesso, mensagemErro}` vale só para agendar?); rate limit; timeout; transacionalidade da corrida de horário; idempotência de retry; validade/rotação do token; ambiente de homologação (massa de teste? efeito real?); webhooks (mudança de status não é notificada); enumeração de `status` (só \"AGENDADO\" aparece); anexos (formatos, tamanho máximo, retenção no S3, URL de origem precisa ser pública?); LGPD (retenção de CPF/carteirinha/triagem/pedido médico no S3 da GH, região AWS, DPA); semântica de `ordemChegada`, `tpHorario` e `identificador` do anexo; filtro por unidade em `/agendas/v2` (não existe; client-side?); paciente sem CPF (recém-nascido, estrangeiro) e dependente menor; formato da resposta de `GET /pessoas` quando não encontra."
  },
  {
   "fonte": "ana/api-mv/perguntas-global-health.md",
   "titulo": "Perguntas para a Global Health",
   "texto": "**Bloco A: contrato de erro**\n1. Qual a tabela de códigos HTTP retornados por endpoint e o formato do body de erro fora do `/horarios/agendar`?\n2. O `{sucesso:false, mensagemErro}` é o único formato de erro de negócio? Há catálogo de `mensagemErro` (para rotear sem parsear texto livre)?\n3. Há rate limit? Qual o comportamento ao exceder (429? 503?)? Qual o limite de chamadas simultâneas que a API suporta (pico da Ana + eventual uso em massa)?\n4. Qual o tempo típico de resposta do `/agendas/v2` e do `/anexos/upload`? Há timeout do lado de vocês?\n\n**Bloco B: consistência e escrita**\n5. O `POST /horarios/agendar` é transacional contra o MV? Dois clientes disputando o mesmo `idHorario`: o segundo sempre recebe `sucesso:false`?\n6. Reenvio do mesmo POST após timeout de rede duplica o agendamento? Existe chave de idempotência ou dedupe por (cpf, idHorario)?\n7. Quais os valores possíveis de `status` do agendamento? `GET /agendamentos` lista o que exatamente (\"ativos\")?\n8. Cancelamentos/remarcações feitos pela central no MV aparecem via `GET /agendamentos`? Existe webhook ou plano de ter?\n9. O que significa `ordemChegada: true` num horário? E `tpHorario` (\"M\")? E o campo `identificador` do anexo?\n\n**Bloco C: ambiente, token, dados**\n10. O ambiente `dem.` roda contra qual base? Podemos agendar à vontade em homologação sem efeito real? Há massa de teste (CPFs, convênios, agendas)?\n11. Qual a política do token (expiração, rotação, escopo, IP allowlist)? Tokens separados homologação/produção? (Precisamos dos dois.)\n12. Qual a lista de convênios ativos na API para o São Matheus?\n13. O hospital usa sub-planos?\n14. Anexos: formatos aceitos, tamanho máximo, e a URL de origem precisa ser pública? (nossas URLs de mídia do Chatwoot podem ter token na query string)\n15. Retenção LGPD: por quanto tempo o arquivo fica no S3 de vocês? Em qual região AWS? Existe DPA/aditivo de tratamento de dados com o hospital?\n16. Como somos avisados de breaking changes da API? (a doc já está na v1.10, com 10 versões de mudanças)\n17. ~~`/agendas/v2` sem `idConvenio` é suportado (busca \"qualquer convênio\") ou é erro? Qual o id do convênio \"particular\" do São Matheus?~~ **RESPONDIDA ao vivo em 26/ago/2026 (homolog).** Não é suportado: `/agendas/v2` exige os TRÊS parâmetros (`idItemAgendamento`, `idConvenio`, `idPlano`); faltando qualquer um, HTTP 500 \"Erro interno\". Testado também com parâmetro vazio: 500 igual. O convênio Particular é o **id 3**, com os planos `Particular Apartamento` (2) e `Particular Enfermaria` (1). A correção D1 foi aplicada: a cadeia da Ana tem quatro elos.\n19. **Id inexistente não dá erro.** `/agendas/v2` com `idConvenio` ou `idPlano` que não existe responde HTTP 200 com `agendas: []`, indistinguível de \"sem horário livre\". Existe alguma forma de separar os dois casos? (hoje a defesa é nunca chamar com id que não veio do elo anterior)\n20. **O `idPlano` filtra a disponibilidade?** `GET /convenios/{id}/planos` devolve muitos planos por convênio real (Unimed Do Brasil: 10 na primeira página, com paginação). Nos testes de 26/ago, planos diferentes do mesmo convênio devolveram exatamente os mesmos horários, mas a base tinha uma agenda só. Se o plano importa, e o paciente não sabe o nome do plano dele, qual o comportamento correto? Existe um \"plano padrão\" ou uma chamada que dispense o plano?\n21. **De onde vem a lista de `GET /convenios`?** Ela é escopada por `idItemAgendamento` (sem o parâmetro, ou com id inexistente, volta vazia), o que faz dela a resposta de cobertura por especialidade. Confirmam essa leitura? A lista vem do cadastro do MV ou do De/Para do Painel de Controle? A aba De/Para da homologação está vazia e a API responde 32 convênios, o que sugere que o De/Para não é a origem.\n18. Pacientes sem CPF (recém-nascido, estrangeiro) e dependentes menores: como agendar?\n22. **`somentePrestadoresComHorario=true` em `GET /prestadores` estoura o tempo.** Medido em 26/ago/2026 na homolog: com o parâmetro, 60 segundos sem resposta em 5 de 5 tentativas; sem ele, o mesmo endpoint responde em menos de 1 segundo, com 4 registros. O parâmetro é usável em produção? Existe um limite de agendas ou de período que ele varre? (é útil para nós: evita oferecer profissional sem vaga)\n23. **O parâmetro `pesquisa` de `GET /prestadores` funciona?** Com `?pesquisa=CARDIOLOGIA` a resposta é sempre lista vazia, mesmo com 4 profissionais publicados na Cardiologia; com `?idItemAgendamento=1843` os 4 aparecem. O `pesquisa` está depreciado, espera outro formato, ou casa contra outro campo?\n24. **`POST /horarios/agendar` recusa TODO convênio com HTTP 417 \"Não é possível agendar com o convênio escolhido\".** Medido em 08/set/2026 na homolog, paciente de teste *** (id 1681), item 1843 (Consulta Cardiologica), horário 44585 (agenda 1772, listado livre pelo `/agendas/v2` para o mesmo convênio e plano), `idTipoMarcacao` 1 (PRIMEIRA CONSULTA, vindo do `/consultas/tipos?idAgenda=1772`). Três variações, mesma recusa: Particular (3) com plano Apartamento (2), Particular com plano Enfermaria (1), e Unimed Do Brasil (8) com plano Alfa (1) e `nrCarteira` preenchido. O `/agendas/v2` diz que o horário está livre para aquele convênio e plano, mas a finalização recusa. Hipótese nossa, pelo tutorial \"Disponibilização de agenda no ambiente Online\" (pág. 3): as agendas de teste não têm convênio na aba Convênio do Cadastro de Agendas do Soul, e a flag \"Exibir agendas que não tem convênio associado\" do Backoffice faz o horário aparecer mesmo assim; a finalização, porém, exige o vínculo. Confirmam? A finalização também exige que o paciente criado pela API exista no Soul? E a mensagem de recusa vem do Soul ou da própria GH?\n25. **`GET /horarios/{id}/instrucoes` devolve HTTP 500 \"Erro interno\" com `idHorario` real (44585, 08/set/2026).** É esperado quando a agenda não tem instrução cadastrada? Ou o endpoint espera outro parâmetro?"
  },
  {
   "fonte": "ana/api-mv/perguntas-global-health.md",
   "titulo": "Perguntas para o TI do hospital (esquemas MVBIKE e MVINTEGRA)",
   "texto": "**Bloco A: esquemas e acesso**\n1. A planilha das 6.553 tabelas foi extraída conectado com qual usuário? As tabelas pertencem a qual owner (`DBAMV`? `MVBIKE`? `MVINTEGRA`?)? (A instalação clássica do Soul MV usa `DBAMV` como dono das tabelas de negócio; confirmar se aqui é igual ou se há sinônimos.)\n2. O que exatamente são `MVBIKE` e `MVINTEGRA` nesta instalação: owners de tabelas, usuários de integração com grants, ou schemas de staging/réplica? \"MVBIKE\" é o nome correto (não seria MVBI, de BI)?\n3. Podemos ter um usuário Oracle SOMENTE LEITURA (select em tabelas específicas)? Com quais grants, em qual janela de uso, e via VPN?\n4. Existe réplica/DW para relatório (para as extrações diárias do pós-atendimento não pesarem no OLTP)? O Power BI (módulo SCMA) lê de onde?\n\n**Bloco B: as 8 tabelas de agendamento**\n5. `IT_AGENDA_CENTRAL`: confirmar colunas-chave: `CD_IT_AGENDA_CENTRAL` (PK), `CD_AGENDA_CENTRAL` (FK), `CD_PACIENTE`, `NM_PACIENTE`, `CD_ITEM_AGENDAMENTO`, `CD_CONVENIO`, `CD_TIP_MAR`, `TP_SITUACAO`, `SN_ATENDIDO`, `TP_PRESENCA_FALTA` (com `DH_PRESENCA_FALTA` e `CD_USUARIO_PRESENCA_FALTA`), `SN_ENCAIXE`, `CD_ATENDIMENTO`, `HR_AGENDA`. Quais os valores de `TP_SITUACAO` e de `TP_PRESENCA_FALTA`? (Nota: `SN_FALTA` parece ser coluna da `AGENDA_CENTRAL`, não da `IT_`; confirmar onde a falta é registrada.)\n6. `AGENDA_CENTRAL`: confirmar `CD_AGENDA_CENTRAL` (PK), `CD_ESCALA_CENTRAL`, `CD_PRESTADOR`, `CD_SETOR`, `DT_AGENDA`, `HR_INICIO`, `HR_FIM`.\n7. Qual campo diz que o paciente COMPARECEU (`SN_ATENDIDO = 'S'`? `TP_PRESENCA_FALTA`?), quem preenche (recepção? automático ao gerar atendimento?) e com que atraso? Qual o % de preenchimento real?\n8. `IT_AGENDA_CENTRAL.CD_ATENDIMENTO` é preenchido quando o agendado vira atendimento? É a ponte agendamento → `ATENDIME`?\n9. `EXA_RX` é o catálogo de exames de imagem? A realização está em `PED_RX`/`ITPED_RX` (`DT_REALIZADO`)? O pós-atendimento de exame deve olhar `ITPED_RX.DT_REALIZADO` ou o `ATENDIME`?\n10. `PACIENTE`: quais campos de telefone celular estão efetivamente preenchidos (`NR_CELULAR`? `NR_DDD_CELULAR`? tabela `CONTATO_PACIENTE`?) e com que qualidade (% preenchido, formato)? O CPF está em qual coluna (`NR_CPF`?) e com que % de preenchimento? Há flag de consentimento de contato?\n\n**Bloco C: desfecho / motivo de alta (crítico para o pós-atendimento)**\n11. A tabela de motivos de alta aqui é `MOT_ALT` (`CD_MOT_ALT`, `DS_MOT_ALT`, `TP_MOT_ALTA`, `SN_ATIVO`) como no MV clássico? Ela não apareceu no dicionário destilado: existe com outro owner/nome?\n12. `ATENDIME`: confirmar `CD_ATENDIMENTO`, `CD_PACIENTE`, `DT_ATENDIMENTO`, `HR_ATENDIMENTO`, `TP_ATENDIMENTO`, `DT_ALTA`, `HR_ALTA`, `CD_MOT_ALT`, `SN_OBITO`, `CD_SETOR_OBITO`, `CD_CONVENIO`, `CD_ESPECIALID`, `CD_PRESTADOR`.\n13. Quais os valores de `TP_ATENDIMENTO` em uso no hospital? (Esperado por evidência pública: 'I' internação, 'A' ambulatorial, 'U' urgência, 'E' externo; 'H' existe em algumas instalações com significado variável, às vezes home care.) Qual identifica o pronto-socorro?\n14. Precisamos do dump completo da tabela de motivos de alta (código, descrição, tipo) para configurar as EXCLUSÕES do disparo (óbito = `TP_MOT_ALTA = 'O'`? evasão? transferência? alta a pedido?).\n15. Além de `MOT_ALT`, o óbito está sinalizado em `ATENDIME.SN_OBITO` e/ou `PACIENTE_OBITO`? Qual é a fonte de verdade para NUNCA contatar paciente falecido (inclusive óbito em atendimento POSTERIOR ao que dispararia a pesquisa)?\n16. `ATENDIME_GLOBAL_HEALTH`: quais colunas tem (mapeia `CD_ATENDIMENTO` para o id/protocolo da GH?), qual rotina a popula, e serve para conciliar o agendado via WhatsApp com o atendimento real?\n17. Volumetria: quantos atendimentos/dia por `TP_ATENDIMENTO` e quantos agendamentos/dia na central? (dimensiona os 25 a 35 mil disparos/mês do briefing)\n\n**Bloco D: operação**\n18. Há rotina batch que fecha/atualiza atendimentos com atraso (ex.: alta lançada no dia seguinte)? Qual o atraso típico entre alta real e `DT_ALTA` no banco?\n19. Podemos criar VIEWS de leitura próprias (ex.: `V_POS_ATENDIMENTO_ELETIVO`) num schema separado, mantidas pelo TI?\n20. O termo de atendimento assinado no balcão hoje menciona contato posterior por WhatsApp para pesquisa? (conecta com a pré-condição LGPD do pós-atendimento)"
  },
  {
   "fonte": "ana/api-mv/perguntas-global-health.md",
   "titulo": "Hipóteses de modelo de dados para a Trilha 1 (com nível de confiança)",
   "texto": "Legenda: ALTA = coluna vista em query real de instalação MV em produção (fonte pública); MÉDIA = vista em view/artefato correlato; BAIXA = convenção de nomes.\n\n**`ATENDIME`:** `CD_ATENDIMENTO` PK, `CD_PACIENTE` FK, `DT_ATENDIMENTO`/`HR_ATENDIMENTO`, `DT_ALTA`/`HR_ALTA`, `CD_MOT_ALT` FK, `SN_OBITO` ('S'/'N'), `CD_SETOR_OBITO`, `CD_CONVENIO`, `CD_ESPECIALID` (todas ALTA); `TP_ATENDIMENTO` com 'I'/'A'/'U'/'E' (ALTA) e 'H' variável por instalação (MÉDIA); `CD_PRESTADOR` (MÉDIA).\n\n**`MOT_ALT`:** `CD_MOT_ALT` PK, `DS_MOT_ALT`, `TP_MOT_ALTA` ('O' = óbito, usado em query de mortalidade de hospital MV em produção), `SN_ATIVO` (todas ALTA).\n\n**`PACIENTE`:** `CD_PACIENTE` PK, `NM_PACIENTE`, `DT_NASCIMENTO`, `TP_SEXO`, `NR_FONE` (ALTA); `NR_DDD_CELULAR`/`NR_CELULAR` (MÉDIA, podem estar em `CONTATO_PACIENTE`); `NR_CPF` (BAIXA, confirmar).\n\n**`AGENDA_CENTRAL`:** `CD_AGENDA_CENTRAL` PK, `CD_ESCALA_CENTRAL` FK, `CD_PRESTADOR`, `CD_SETOR`, `DT_AGENDA`, `HR_INICIO`/`HR_FIM` (ALTA); `SN_FALTA` parece morar aqui (MÉDIA).\n\n**`IT_AGENDA_CENTRAL`:** `CD_IT_AGENDA_CENTRAL` PK, `CD_AGENDA_CENTRAL` FK, `CD_PACIENTE`, `CD_CONVENIO`, `CD_ITEM_AGENDAMENTO` (ALTA); `HR_AGENDA`, `CD_TIP_MAR`, `TP_SITUACAO`, `SN_ATENDIDO`, `TP_PRESENCA_FALTA` + `DH_PRESENCA_FALTA` + `CD_USUARIO_PRESENCA_FALTA`, `SN_ENCAIXE`, `CD_ATENDIMENTO` (ponte para ATENDIME), `NR_ID_ENVIO_SMS` (MÉDIA-ALTA, via view `VDIC_RECEPCAO_AGENDA`).\n\n**Outras:** `TIP_MAR` (tipos de marcação; hipótese de mapear 1:1 com o `idTipoMarcacao` da API, MÉDIA); `PED_RX`/`ITPED_RX` (`DT_REALIZADO` = realização do exame de imagem, ALTA); `PACIENTE_OBITO` (terceiro sinal de óbito, existência confirmada no dicionário do hospital); `SETOR`, `CONVENIO`/`CON_PLA`, `SAME` (ALTA); `ATENDIME_GLOBAL_HEALTH` (estrutura desconhecida, zero evidência pública: pergunta TI-16)."
  },
  {
   "fonte": "ana/api-mv/perguntas-global-health.md",
   "titulo": "Consulta-hipótese do pós-atendimento eletivo (validar na Trilha 1)",
   "texto": "```sql\n-- HIPOTESE (validar nomes/valores na Trilha 1; nao executar nesta sessao)\nSELECT iac.cd_it_agenda_central,\n       iac.cd_paciente,\n       p.nm_paciente,\n       p.nr_fone,               -- + celular (validar coluna)\n       ac.dt_agenda,\n       iac.hr_agenda,\n       ac.cd_prestador,\n       iac.sn_atendido,\n       iac.cd_atendimento,\n       a.dt_alta,\n       ma.cd_mot_alt, ma.ds_mot_alt, ma.tp_mot_alta\nFROM   it_agenda_central iac\nJOIN   agenda_central ac  ON ac.cd_agenda_central = iac.cd_agenda_central\nJOIN   paciente p         ON p.cd_paciente = iac.cd_paciente\nLEFT JOIN atendime a      ON a.cd_atendimento = iac.cd_atendimento\nLEFT JOIN mot_alt ma      ON ma.cd_mot_alt = a.cd_mot_alt\nWHERE  TRUNC(ac.dt_agenda) = TRUNC(SYSDATE - 1)\n  AND  iac.sn_atendido = 'S'\n-- Exclusao dura de obito, por 3 sinais redundantes:\n  AND NOT (a.sn_obito = 'S' OR ma.tp_mot_alta = 'O')\n  AND iac.cd_paciente NOT IN (SELECT cd_paciente FROM paciente_obito)\n  AND NOT EXISTS (SELECT 1 FROM atendime a2\n                  WHERE a2.cd_paciente = iac.cd_paciente AND a2.sn_obito = 'S');\n```\n\nRiscos conhecidos da hipótese: `CD_ATENDIMENTO` pode não ser preenchido em todos os fluxos (fallback: casar `ATENDIME` por paciente + data + setor); `SN_ATENDIDO` depende da disciplina da recepção (medir % preenchido); valores de `TP_SITUACAO` desconhecidos; presença/nome de `MOT_ALT` na instalação local a confirmar."
  },
  {
   "fonte": "ana/api-mv/perguntas-global-health.md",
   "titulo": "Fontes públicas do modelo MV (acesso 03/jul/2026)",
   "texto": "- github.com/ronaldooracle/SQL-PARA-RELATORIOS-MV2000I-E-SOULMV (ATENDIME)\n- github.com/WilliamSlackBros/EstudosCmdsSql NOT EXISTS.sql (colunas de ATENDIME)\n- github.com/AmorimEureka/prj_gestao_a_vista stg_mot_alt.sql + schema.yml (MOT_ALT completo; stg_atendime com sn_obito)\n- github.com/jefflima11/Projects-in-PL-SQL-and-SQL mix.sql (TP_MOT_ALTA='O'; TP_ATENDIMENTO)\n- github.com/AmorimEureka/querys_oracle (query de mortalidade com SN_OBITO/CD_SETOR_OBITO; view VDIC_RECEPCAO_AGENDA com as colunas do SCMA)\n- github.com/jcicero/scriptsmv agenda_scma.sql (AGENDA_CENTRAL/IT_AGENDA_CENTRAL; INSERTs reais)\n- github.com/emmanuelrhad/ReportMV (relatórios SAME: pacientes agendados, óbitos)\n- github.com/hersonpc/monitoramento-os-ses-go (view ambulatorial ATENDIME/MOT_ALT/IT_MARCACAO/TIP_MAR)\n- github.com/Reniwtz/SQL-MVSoul-e-MV2000 (PED_RX/ITPED_RX/EXA_RX com DT_REALIZADO)\n- mv.com.br/solucao/global-health e apidocs.globalhealth.mv (institucional; doc v1.10 vigente)\n- MVBIKE/MVINTEGRA: **nenhuma evidência pública encontrada**; tratado como pergunta ao TI (bloco A)."
  }
 ],
 "falta_cadastrar": [
  {
   "capacidade": "convenios",
   "o_que": "O convênio na aba Convênio do Cadastro de Agendas.",
   "onde": "SoulMV"
  },
  {
   "capacidade": "agendar",
   "o_que": "PARTICULAR e UNIMED DO BRASIL na aba Convênio das agendas (a marcação dá 417 sem eles).",
   "onde": "SoulMV"
  }
 ]
};
