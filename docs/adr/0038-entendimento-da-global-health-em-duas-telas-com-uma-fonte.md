---
status: accepted
date: 2026-12-01
---

# O Entendimento da Global Health: duas telas, uma fonte, token só no Mac

## Contexto

As issues que dependem da Global Health (#4, #5, #10, #11, #73, PRD #28) param em três pedidos ao TI enviados em 16/nov/2026 e num erro 500 sem dono. O Pedro quer entender a API parte por parte: cada capacidade do contrato v1.10, se está verde ou vermelha agora, por que a Ana precisa dela, em que seção do prompt ela entra, de onde o dado nasce no SoulMV e o que pedir para resolver o vermelho. Quer isso na Documentação da Ana no PedroOS, com teste ao vivo, e também num link da Vercel com design próprio. Junto, uma aba Prompt com sumário navegável, ligada ao desenho da API.

O PedroOS já tinha a sub-aba "Global Health" (o Mapa, com Testar agora, Rodar tudo e Histórico), alimentada pelo `ana/api-mv/scripts/mapa-gh.py`, que lê o token da homologação no `.env` e recusa escrita e produção.

## Decisão

1. **A sub-aba que existe cresce.** Ela passa a se chamar "Entendimento da Global Health"; o Mapa da Global Health é o desenho dentro dela (Cadeias A a F com setas, cada nó com a cor da última Execução e uma ficha no hover).
2. **Uma fonte de conteúdo.** Os textos novos de cada capacidade (por que é essencial, do que depende, seção do prompt, origem no SoulMV com selo provado ou hipótese, por que falha) entram no `ana/api-mv/mapa-gh.json`. O PedroOS e a Vercel leem dele; nenhuma tela guarda texto próprio.
3. **Escrita nunca roda pela tela.** Agendar, remarcar, cancelar, cadastrar e carteiras ficam cinza com o motivo; continuam atos da bancada (ADR-0027).
4. **Só o Rodar tudo grava.** O Rodar a cadeia e o teste de uma capacidade mostram e não gravam Execução.
5. **O token não sai do Mac.** A página da Vercel mostra o estado da última Execução, com a data, e diz "teste ao vivo: só no PedroOS". Ela é do Pedro (sem indexação, com a trava do Retrato contra CPF, token e URL de ambiente), mora em `entendimento/`, num projeto Vercel separado do Retrato.
6. **O pedido a terceiro vem da issue.** O nó vermelho ou amarelo mostra a data do envio que a seção Comunicação da issue registra e uma cobrança curta pronta para copiar. Vermelho sem issue mostra "falta abrir pedido".
7. **A aba Prompt mostra o `ana/prompt/prompt-compilado.md`**, com a versão carimbada; as seções `@gated:P6` aparecem cinza, legíveis, com o selo "desligada até a P6". Cada ferramenta citada leva ao nó dela no Mapa, e cada nó leva à seção do prompt.

## Alternativas

- **Uma sub-aba nova ao lado da atual.** Duas verdades sobre a mesma API.
- **Função na Vercel com o token da homologação**, para os botões funcionarem lá também. Põe um segredo na internet para um ganho que o PedroOS já dá.
- **Liberar escrita na homologação com o nome TESTE DEMO.** Uma finalização grava no Soul; fica na bancada, com prova no banco.
- **A página da Vercel aberta ao TI e ao diretor.** Exporia o prompt inteiro; mostrar ao hospital é outra decisão.

## Consequências

- O `mapa-gh.json` cresce e passa a ser também texto de leitura: a curadoria das 24 capacidades vira uma fatia própria.
- O `mapa-gh.py` ganha o uso por cadeia, sem gravar no Histórico.
- O trabalho atravessa dois repositórios: o PRD mora na Ana e as fatias do PedroOS viram issues no repositório dele, ligadas ao PRD.
- A página da Vercel envelhece entre publicações; a data da Execução fica sempre à vista.
