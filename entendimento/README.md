# Entendimento da Global Health (página da Vercel)

A página do Pedro para entender a API da Global Health (ADR-0038, PRD #89). Duas abas:

- **Mapa**: as Cadeias A a F, cada nó com a cor da última Execução e a ficha no hover. Clicar num nó leva à seção do prompt que chama a ferramenta dele.
- **Prompt**: o prompt compilado da Ana, com a versão no topo e o sumário ao lado. As seções da P6 aparecem em cinza. Cada ferramenta citada leva ao nó dela no Mapa.

No ar em:

https://entendimento-gh-ana.vercel.app

Projeto da Vercel `entendimento-gh-ana`, separado do Retrato. Sem indexação (`noindex` na página e no cabeçalho). A página mostra a última Execução gravada; o teste ao vivo fica só no PedroOS.

## Para atualizar

Da raiz do repositório, dois comandos:

```bash
python3 entendimento/gerar.py
cd entendimento && vercel deploy --prod
```

O primeiro lê o `mapa` e o `prompt` do `ana/api-mv/scripts/mapa-gh.py` (só leitura, nada fala com a Global Health) e grava `dados/`. Ele recusa gravar se achar CPF, token ou endereço de ambiente. Comite os dados junto: o teste `tools/test_entendimento.py` confere os arquivos publicados.

Na primeira vez numa máquina nova, ligue a pasta ao projeto antes de publicar: `cd entendimento && vercel link --project entendimento-gh-ana`.
