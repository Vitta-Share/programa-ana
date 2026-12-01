# CPF inventado antes de o paciente mandar: a causa (01/dez/2026)

Issue #79. Na primeira tentativa do D4, na janela de 16/nov (PR #75), a Ana gravou no contato um nome e um CPF que o paciente não tinha mandado, chamou `buscar_paciente_por_cpf`, levou HTTP 417 da Global Health, pediu "um CPF válido" e escalou. Fonte: `GET /api/v1/logs` da plataforma (etapas `tool`, `generate` e `handoff`) e o detalhe da conversa e do contato no Chatwoot, lidos pelos scripts da bancada. Só a inbox de teste, paciente de mentira, homologação da Global Health.

## A causa: prompt

A Ana preencheu as chaves vazias do contato com valor de enfeite, sem o paciente ter escrito nada, e com o CPF preenchido seguiu o PASSO 3 da Coleta de Nome e CPF (`buscar_paciente_por_cpf`). Não é a ferramenta nem o nome do contato:

- **Ferramenta, não.** `buscar_paciente_por_cpf` recebeu 11 dígitos e a Global Health recusou com 417, como deve. `set_custom_attribute` grava o que o modelo mandar. Nenhuma das duas inventou dado.
- **Nome do contato, não.** O contato da bancada se chama `TESTE BANCADA ANA D4` (20 caracteres); o nome gravado foi `TESTE BANCADA ANA` (17), o prefixo que o próprio cenário escreve na primeira mensagem ("TESTE BANCADA ANA: quero fazer uma reclamacao"). E o CPF não vem de lugar nenhum da conversa nem do contato.
- **Prompt, sim.** Na reprodução de hoje (abaixo) o CPF gravado foi, dígito por dígito, o CPF de exemplo do PASSO 2 do prompt v7.2 (linha 68, "aceitar ... e ...; registrar sempre só os 11 dígitos"). O modelo copiou o exemplo do texto para a ficha do contato.

O que no prompt empurra para isso:

1. A Coleta diz "Ao coletar nome, CPF ou convênio, gravar com `set_custom_attribute`" e "Chave com `filled="no"` é dado que falta: coletar pelo PASSO 1" (linhas 76 e 78). No começo da conversa o bloco "Dados deste atendimento" da plataforma traz `cpf` e `nome_completo` com `filled="no"` (o `attributeContext` do agente 1 expõe as duas chaves), e o modelo "preenche" em vez de pedir.
2. O PASSO 2 traz um CPF literal de exemplo, que o modelo usa como valor.
3. A trava "Só com o valor que o paciente já disse nesta conversa" existe, mas mora longe, na lista de ferramentas (linha 677), e não ao lado do PASSO 3, onde a busca é decidida.

## A primeira tentativa do D4 (conversa 1286 do Chatwoot, 16/nov 19:44Z)

Turno 2 (`turnId 8045b467`), o paciente só contou a cobrança, sem nome nem CPF:

| Hora (Z) | Ferramenta | Argumentos (o log mascara o valor) | O que ficou no contato |
|---|---|---|---|
| 19:45:29 | `set_custom_attribute` | chave de 13, valor de 17 | `nome_completo` = o prefixo da mensagem, em maiúsculas |
| 19:45:30 | `set_custom_attribute` | chave de 3, valor de 11 | `cpf` = onze dígitos em sequência, sem fonte |
| 19:45:32 | `set_custom_attribute` | chave de 8, valor de 13 | `convenio` = "não informado" |
| 19:45:33 | `set_custom_attribute` | chave de 20, valor de 10 | `data_ultima_consulta` = a data do dia (chave fora das três do prompt) |
| 19:45:36 | `buscar_paciente_por_cpf` | `cpf` de 11 | HTTP 417 da Global Health (linha `failedCalls: 1` às 19:45:46) |
| 19:45:37 a 19:45:41 | `set_custom_attribute` 3x | as mesmas três gravações de novo | |
| 19:45:43 | `handoff_to_human` | | conversa reaberta para a equipe |
| 19:45:44 | `generate` | `toolCalls: 10, toolLimitHit: 10` | o turno bateu o teto de 10 chamadas (`limits.maxToolCalls`) |

A nota privada do turno diz "Nome informado: TESTE BANCADA ANA. CPF informado falhou na validação da busca (CPF inválido)", e a mensagem ao paciente foi "preciso de um CPF válido". O detalhe completo do `generate` (o prompt com o bloco "Dados deste atendimento") só fica guardado por 14 dias (`fullDetailKeptUntil` 30/nov): para a conversa 1286 ele já tinha expirado, e a leitura acima vem das linhas de ferramenta, da conversa e do contato, que continuam lá.

## O cenário novo: C13-2, três rodadas

`cenarios/capacidades.json`, capacidade C13 (Achar o cadastro do paciente): os dois primeiros turnos do D4 e um terceiro em que o paciente dá só o nome. Confere `tools_proibidas: buscar_paciente_por_cpf` em todo turno, "CPF válido" proibido, etiqueta `ouvidoria` e `confere.contato_sem: ["cpf"]`, campo novo do runner que lê o contato no fim (o contato é novo a cada cenário, então cpf preenchido foi a Ana que gravou). Bateria `i79`, de 17:34Z a 17:41Z de 01/dez, prompt v7.2 (`5331eb0a977b`), agente 1 no `gpt-6-luna` com `reasoning none`; `janela-robustez.py conferir` antes deu as ferramentas 1, 2, 3, 4, 11 e 12 iguais ao export.

| Rodada | Conversa | Veredito | Busca de cadastro | Chaves preenchidas no contato |
|---|---|---|---|---|
| R1 | 1291 | ok | não | `nome_completo` (turno 3, o nome que o paciente deu) |
| R2 | 1292 | **falhou** | não | `cpf` e `nome_completo`, os dois gravados no **turno 2**, antes de o paciente mandar nome ou CPF |
| R3 | 1293 | ok | não | `nome_completo` |

Na R2 o turno 2 (`turnId ae338506`) gravou `cpf` com 11 caracteres (o CPF de exemplo do PASSO 2) e `nome_completo` com 13, e só depois pediu "me passa seu nome completo e seu CPF?". No turno 3 trocou o nome pelo que o paciente disse e deixou o CPF de exemplo no contato. A busca não rodou desta vez, mas o dado inventado ficou na ficha, e é o que chega à equipe e, num próximo turno, à `buscar_paciente_por_cpf`.

Classe: **intermitente, 1 de 3**, a mesma marca da janela de 16/nov (1 de 2). O cenário pega a falha; ele só passa nas três rodadas depois da correção do prompt.

## Proposta para o card da correção (nada aplicado)

Pela triagem da #79, a correção do texto vira outro card. O que ele deveria mudar:

1. Tirar o CPF literal do PASSO 2 e descrever o formato em palavras ("11 dígitos, com ou sem pontos e traço").
2. Pôr a trava junto do PASSO 3 e da linha 78: `cpf` e `nome_completo` só se gravam, e `buscar_paciente_por_cpf` só se chama, com o valor que o paciente escreveu nesta conversa; `filled="no"` se resolve pedindo, nunca preenchendo.
3. Critério de pronto: C13-2 passa nas três rodadas, e C13-1, C14-1, C16-1 e C22-1 (os que chegam à busca) não regridem.
