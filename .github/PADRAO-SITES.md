# Padrão dos nossos sites

Como todo site do Lucas é feito, publicado e mantido. Vale para site novo e para revisão de site antigo. Versão de 19/12/2026.

## Jeito de trabalhar
- Português do Brasil, respostas curtas, em lista (nunca tabela): ele lê no iPhone 11.
- Autonomia para decidir e fazer. Perguntar só o que muda o resultado e não dá para descobrir sozinho.
- Antes de pedir qualquer coisa a ele, conferir o que já está registrado (repositórios, planilha Coisas Importantes, Drive).
- Nunca digitar senha, nunca pedir chave no chat. Segredo é ele quem cola (GitHub Secrets, Cloudflare, Apps Script).
- Pagamento e compra de domínio são sempre com ele.

## Onde fica cada coisa
- Código: GitHub, conta `mercadoapplebrasil`, um repositório público por site, GitHub Pages na branch `main`, pasta raiz.
- Domínio: Registro.br (R$ 40 por ano). DNS no Cloudflare, conta com os servidores `dolly.ns.cloudflare.com` e `zac.ns.cloudflare.com`.
- Arquivos de marca e relatórios: Google Drive, pasta DESENVOLVEDOR › SITES, uma pasta por site.
- Prazos, pedidos e protocolos de domínio: planilha "Coisas Importantes do Vila".
- Robô vigia e relatório semanal: repositório `lotoavenida`, em `.github/workflows/vigia.yml` e `.github/relatorio/`.

## Colocar um site novo no ar
O Claude não consegue criar repositório, ligar o GitHub Pages nem mexer no DNS. A ordem é:
1. Lucas cria o repositório público e vazio na conta `mercadoapplebrasil`, com o nome do domínio sem o `.com.br`.
2. Claude sobe os arquivos, já com o arquivo `CNAME` do domínio.
3. Lucas liga o Pages: Settings › Pages › Deploy from a branch › `main` e `/ (root)` › Save.
4. Claude entrega um arquivo de DNS por domínio para importar no Cloudflare: 4 registros A (185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153) e CNAME `www` para `mercadoapplebrasil.github.io.`
5. Lucas importa no Cloudflare desmarcando "Proxy imported DNS records" (tudo em "Somente DNS") e troca os servidores DNS no Registro.br.
6. Depois de propagar (cerca de 2 horas), Lucas marca Enforce HTTPS em Settings › Pages.
7. Claude inclui o site no vigia (`vigia.yml`) e no relatório semanal (`.github/relatorio/config.json`) e anota na planilha Coisas Importantes.

## O que toda página tem
- Modo claro como padrão e modo escuro com botão; a escolha fica guardada no aparelho.
- Menu de três listras (☰) no topo, igual ao da Lotérica da Avenida, com as seções, Compartilhar e o tema.
- Botão de atualizar no topo (no modo app da Tela de Início a página não atualiza sozinha).
- Botão de compartilhar (no modo app não dá para compartilhar pelo Safari).
- Horário de Brasília no topo nos sites de informação.
- Seções com expandir e ocultar.
- A explicação do que é o site fica no fim da página, nunca no topo.
- Rodapé pequeno, com link de Privacidade e "Site feito pela JC Mídia".
- Página `/privacidade/` em linguagem simples e verdadeira para o que o site faz.
- Favicon, ícones (32, 180, 192 e 512), `manifest.webmanifest` e cor da barra do navegador nos dois temas.
- Descrição do site e imagem de compartilhamento `og.jpg` de 1200×630 com a identidade do site.
- Identidade própria: logo em SVG, cores e fontes. Logo e ícone também vão para a pasta do site no Drive.
- Cartões padronizados "Outros sites nossos" quando o assunto tem a ver (mesmo formato em todos, com o logo de cada site).
- Notificações pelo sistema próprio (projeto Apps Script "Avisos Bolão Loteca", `sw.js` e `aviso.json`), com a palavra "notificações" e a opção dentro do menu. Site novo precisa ser cadastrado no script.
- Sons curtos da interface iguais aos da Lotérica da Avenida e botão de som padrão onde houver áudio.
- Contador de visitas do Cloudflare Web Analytics (sem cookie), citado na página de Privacidade.
- Cadastro no Google Search Console quando o site for lançado.

## Regras de conteúdo
- Só entra informação com fonte. Escrever com as próprias palavras, com o nome do veículo e o link.
- Futebol: veículos conhecidos (Santos oficial, ge, ESPN, Gazeta Esportiva, Lance, A Tribuna, UOL, Estadão, Folha, Terra, CNN Brasil, Itatiaia, TMC, CBF, FPF, Conmebol). Sem escudo de clube.
- Governo e política: só fontes oficiais, tom neutro, o mesmo tratamento para todos, sem opinião. Nunca imitar site ou símbolo oficial.
- Bets: sem link para casa de aposta, sem odds, sem dado pessoal.
- Loteria e link de indicação: sempre identificados ("Link de indicação", "Parceiro do site") e com "18+".
- Loja: escrever "Garantia Apple" (nunca "1 ano"); prazo de entrega "2 a 6 dias úteis"; sem data limite de pedido.
- Texto escrito por inteligência artificial é avisado na própria página.

## Automação
- O que é mecânico roda em robô do GitHub Actions, que não gasta o limite de uso do Claude. Tarefa agendada do Claude só para o que exige pesquisa, no máximo uma vez por dia por site.
- Post diário de blog: `tools/post.py` no repositório do blog. Ele lê as notícias já conferidas de outro site nosso, pede o texto à API (segredo `ANTHROPIC_API_KEY`, colado pelo Lucas), confere o formato e publica. Os links de fonte nunca vêm do modelo. Sem novidade, não publica.
- Todo site automático entra na checagem de atualização do vigia (avisa se ficar mais de 3 dias parado).
- Relatório semanal dos sites: toda sexta às 1h31, em PDF, na pasta DESENVOLVEDOR › Relatórios semanais dos sites.

## Beta e lançamento
- Beta: selo BETA, `robots.txt` bloqueando e `meta noindex`. Nenhum site antigo aponta para o beta.
- Lançamento, só quando ele mandar: tirar as travas, criar `sitemap.xml`, cadastrar no Search Console, ligar os cartões nos sites parceiros e marcar a versão 1.0 com a data.

## Antes de publicar qualquer mudança
- `git pull --rebase` antes de editar e antes do push. Nada de comando destrutivo no git.
- Abrir a página em 375 e 414 px de largura: nada cortado, sem rolagem lateral, nome do site inteiro no topo.
- Testar no claro e no escuro, o menu, os botões do topo e cada seção.
- Zero erro de JavaScript e nenhuma imagem quebrada.
- Depois do push, conferir se a publicação do GitHub Pages terminou com sucesso.
- Dizer com clareza o que foi testado e o que não deu para testar.
