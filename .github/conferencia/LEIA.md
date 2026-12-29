# Conferência semanal dos sites

Robô do GitHub (`.github/workflows/conferencia.yml`), todo domingo de manhã. Abre as páginas dos sites da lista `../relatorio/config.json` num Chrome na largura do iPhone 11.

- **Erro** (a execução falha e o GitHub manda e-mail): página que não abre, link quebrado entre os nossos sites, arquivo ou imagem que falta, erro de JavaScript, página que rola para o lado, página sem título.
- **Atenção** (só no resumo da execução): link para fora que deu 404 ou 410, imagem sem descrição, página sem descrição para o Google, botão que leva a uma seção que não existe.
- Site novo: basta entrar no `config.json` do relatório.
- Testar antes de publicar: `node conferir.mjs --local PASTA`, com os clones em `PASTA/<repo>`. Só um site: `--site <repo>`.
- Não abre `/adm/`, não envia formulário e bloqueia o contador de visitas, para não inflar os números.
