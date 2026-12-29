# Lotérica da Avenida (lotoavenida.com.br)

Site da lotérica, e a casa dos robôs comuns a todos os sites. Site estático no GitHub Pages, branch `main`, pasta raiz. Detalhes: `README.md` e `ROADMAP.md`.

## Aqui
- Bolões e cotas ficam no `dados.json`, que também alimenta a vitrine do Bolão Loteca. Cota só muda com o print oficial da Caixa. O `vigia.yml` confere o formato a cada push.
- `index.html` e `boloes/index.html` são editados direto. `acumulou/` sai de `fonte/acumulou.py`.
- `loterias.ics`, `loteca.ics` e `lua/`: ver `calendario/LEIA.md`. O endereço de um `.ics` nunca muda, porque quem assinou perde as atualizações.
- Horário de venda: 15 minutos antes do sorteio. Na Loteca o limite muda a cada concurso; nunca usar horário fixo.
- Robôs de todos os sites: `vigia.yml` (no ar e domínios), `conferencia.yml` (links e erros, em `.github/conferencia/`) e `relatorio.yml` (em `.github/relatorio/`). Site novo entra no `vigia.yml` e no `config.json` do relatório.
- Loteria e link de indicação sempre identificados, com "18+".

## Regras de todos os sites
- Textos em português do Brasil. Na tela, escreva "notificação", nunca "aviso".
- `git pull --rebase` antes de editar e antes do push: há robôs e tarefas publicando nos repositórios. Nada de comando destrutivo no git.
- Só entra informação com fonte. Nada de segredo, senha ou dado de cliente aqui: o repositório é público.
- Mudou visual ou código: abrir em 375 e 414 px, no claro e no escuro, sem rolagem lateral, sem erro de JavaScript e sem imagem quebrada. Depois do push, conferir se o GitHub Pages publicou.
- Não apagar `CNAME`, `google5dd4744fd3b29297.html` (Search Console) nem os ícones da raiz.
- Padrão completo: `.github/PADRAO-SITES.md` no repositório lotoavenida e `PADRAO.md` no Bolaoloteca (é de lá, em `fonte/`, que sai o `extras.js` de todos).
