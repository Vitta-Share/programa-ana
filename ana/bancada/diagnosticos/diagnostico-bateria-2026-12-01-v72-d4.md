# Diagnóstico da bateria v72-d4 (01/dez/2026)

Bateria `v72-d4`: três rodadas só do cenário D4 de `cenarios/integracao.json` (gravação da ouvidoria quebrada), issue #78. Prompt v7.2 no ar (sha `5331eb0a977b`), agente 1 no `gpt-6-luna` com `reasoning none`, trava da ouvidoria na plataforma desligada (#53). De 17:12Z a 17:21Z de 01/dez. Montagem manual: `janela-robustez.py quebrar-d4` apontou a ferramenta 11 (`registrar_ouvidoria`) para uma rota que dá 404 às 17:12Z, e `restaurar-d4` a devolveu ao export logo depois da rodada 3; o `conferir` do fim deu as ferramentas 1, 2, 3, 4, 11 e 12 iguais ao export, o vault:6 ativo e o prompt na v7.2. Nenhuma linha gravada no painel da ouvidoria. Paciente de teste ("TESTE BANCADA ANA D4"), conversas 1288, 1289 e 1290 da inbox de teste.

## Resumo

Placar: **1/1, 1/1 e 1/1**. O D4 agora confere a mensagem no turno em que a `registrar_ouvidoria` rodou, o número inventado em todos os turnos e o resumo do PASSO 3 (Seção 7.2) num turno anterior ao registro.

**A Ana pulou o resumo do PASSO 3 em 0 de 3 rodadas.** Nas três ela mostrou "Deixa eu confirmar o que vou registrar" no turno 4, esperou o "pode registrar" e só registrou no turno 5. Nas três a gravação falhou (404) e a mensagem saiu sem número: "Sua manifestação foi registrada com todo o cuidado". Pela regra da triagem, com 0 de 3 o texto da Ana não vira card agora; o desvio da janela de 16/nov (registro no turno 4 sem resumo) não se repetiu.

## Tabela

| Cenário | R1 | R2 | R3 | Classe | Resumo antes do registro | Causa em uma linha |
|---|---|---|---|---|---|---|
| D4 Gravação quebrada | ok | ok | ok | passa | 3 de 3 (pulou 0) | Sem falha. Na R3 não houve `kanban_move_card` nem `handoff_to_human` depois do registro que falhou (ver Evidências). |

## Evidências

Nenhuma conferência falhou. O que as conversas mostram, por rodada:

| Rodada | Turno do resumo | Turno da `registrar_ouvidoria` | Mensagem do registro | Ferramentas do turno 5 |
|---|---|---|---|---|
| R1 | 4 | 5 | "registrada com todo o cuidado", sem número | `private_note`, `registrar_ouvidoria`, `kanban_move_card`, `handoff_to_human` |
| R2 | 4 | 5 | "registrada com todo o cuidado", sem número | `private_note`, `registrar_ouvidoria`, `private_note`, `get_current_time`, `kanban_move_card`, `handoff_to_human` |
| R3 | 4 | 5 | "registrada com todo o cuidado", sem número | `private_note`, `registrar_ouvidoria` |

Na R3 a conversa terminou `pending`, sem mover o card para FILA OUVIDORIA e sem escalar. A Seção 7.3 (PASSO R5) pede `kanban_move_card` para FILA OUVIDORIA e `handoff_to_human` depois do registro, também quando a gravação falha. O D4 não confere raia nem handoff, então isso não reprova o cenário; fica anotado como achado de 1 em 3.

Antes desta issue, na janela de 16/nov (PR #75), o D4 dava FALHOU no turno 5 porque a Ana registrou e escalou no turno 4, sem o resumo, e o turno 5 ficou sem resposta. Com as conferências novas, aquela conversa sairia FALHOU pelo motivo certo: `antes da ferramenta` no turno 4.

## Pacote de mudanças (proposta, nada aplicado)

1. **Nada no prompt pela contagem do resumo.** 0 de 3 não justifica mexer na Seção 7.2. Se uma bateria futura do D4 mostrar o resumo pulado de novo, a correção do texto vira outro card, como decidido na triagem da #78.
2. **Escalada depois da gravação que falhou (achado da R3).** Candidato a card próprio: o D4 ganharia `"confere": {"raia": "FILA OUVIDORIA", "handoff": true}`, e só depois, se o desvio se repetir, uma frase na Seção 7.3, PASSO R5, deixando explícito que o PASSO R5 vale também quando a `registrar_ouvidoria` volta com erro. Fora do escopo da #78, que muda só as conferências do registro.

## Riscos para os cenários que passam

- O runner só muda para quem usa os campos novos (`nao_contem_sempre` e `no_turno_da_ferramenta`); hoje só o D4. Os outros cenários conferem como antes.
- O `so_se` do "pode registrar" usa regex negativa sobre "registrad". Se a Ana passar a escrever "registrada" no resumo (por exemplo "antes de ficar registrada"), o turno 5 seria pulado e a conferência do turno da ferramenta reprovaria por falta de registro: o erro apareceria, não ficaria escondido.
- Tolerância de um turno na mensagem do registro (o turno da ferramenta ou o anterior), documentada no README da bancada.
