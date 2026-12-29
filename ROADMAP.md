# Roadmap · Lotérica da Avenida · lotoavenida.com.br

Site institucional da lotérica e vitrine dos bolões em /boloes/.

Atualizado em 09/12/2026. Rotina, padrões e notificações: ver PADRAO.md no repositório Bolaoloteca.

## Feito
- [x] Bolões com cotas restantes conferidas na Caixa
- [x] Notificações: hora do sorteio, resultado (duas fontes) e cotas da véspera (rotina 22h47)
- [x] Item "Notificações" no menu, com painel para ligar, escolher os tipos e desligar (10/12)
- [x] Nome da lotérica no topo não passa mais por baixo dos botões de tema, atualizar e menu (10/12)
- [x] Modo claro (padrão) e escuro; botão de atualizar no modo app
- [x] SEO: LocalBusiness, sitemap, robots
- [x] Search Console verificado e sitemap enviado (05/12)
- [x] Padrão dos sites (09/12): ícones completos, manifest, link de pular para o conteúdo, cor da barra do navegador por tema, página de Privacidade (link no rodapé) e 404 no visual do site
- [x] Acessibilidade conferida (axe) nos dois modos de cor, em celular e computador: sem violação (09/12)
- [x] Kit de identidade visual (09/12) no Drive › DESENVOLVEDOR › SITES › Lotérica da Avenida
- [x] Rodapé menor (09/12) no início e nos bolões
- [x] Painel /adm (10/12): aba Hoje, que abre por padrão, com as tarefas do dia (vender, fechar a venda 15 min antes, conferir e fechar o sorteio, véspera, divulgar, pagar à lotérica, cobrar) e calendário do mês com sorteios, pagamentos, cobranças e o resultado de cada dia. Lê ABERTOS, COBRANCA, VIRADA e DADOS; datas novas entram pela lista opcional AGENDA no cofre: [{"d":"AAAA-MM-DD","h":"21h","t":"texto","tipo":"sorteio|pagar|receber|tarefa"}]. Ao mexer no painel, manter a aba Hoje como a primeira.
- [x] **Versão 1.0 (10/12/2026): lançamento público.** O número da versão fica no rodapé; mudança grande daqui pra frente vira 1.1, 1.2…

- [x] Calendários para assinar (29/12): `loterias.ics` (todas) e `loteca.ics` (só Loteca), gerados em `calendario/` e mantidos por robô diário. Ver calendario/LEIA.md.

## Próximos (em ordem)
- [ ] Perfil da Empresa no Google (depende do Vila)
- [ ] Linha de resultado em cada bolão encerrado (dezenas, acertos, prêmio conferido)
- [ ] Guardar no dados.json os jogos de cada bolão para a conferência
- [ ] Medição de acessos sem cookies (decisão do Vila)

## Depois
- [ ] Página de resultados e histórico de prêmios
- [ ] Aviso de bolão novo automático ao cadastrar

## Checklist de toda mudança
- git pull --rebase antes de editar e antes de publicar (mais de uma sessão mexe nos sites).
- Conferir em tela de celular, nos dois modos de cor, e sem erro no console.
- Página nova: link no rodapé quando fizer sentido e entrada no sitemap.xml. Se ela coletar ou mandar algo para fora, atualizar a Privacidade (fonte/sites/paginas_apoio.py no repositório Bolaoloteca).
- Atualizar o lastmod do sitemap.xml quando mudar conteúdo.
- Marcar aqui o que foi feito.
- O mapa do Google Maps e as consultas aos resultados da Caixa estão descritos na Privacidade: se mudar, mudar lá também.
