# Relatório semanal dos sites

Toda sexta às 1h31 (Brasília) a tarefa agendada do Claude **"Relatório semanal dos sites"** gera um PDF com a situação de todos os sites do Lucas e salva no Google Drive, na pasta **DESENVOLVEDOR › Relatórios semanais dos sites**.

## Como funciona

1. A tarefa monta o `tarefas.json` com as tarefas agendadas do Claude (tiradas do list_triggers).
2. Se a tarefa tiver o conector do Cloudflare, roda o `visitas.js` na ferramenta `execute` dele (só leitura) e grava o resultado em `visitas.json`. Sem o conector, pula este passo e o relatório sai sem as visitas.
3. `python3 pdf.py --coletar --tarefas tarefas.json --visitas visitas.json --saida "Relatório dos sites - AAAA-MM-DD.pdf"` (sem `--visitas` quando não houver o arquivo):
   - dispara o workflow `relatorio.yml` deste repositório, que roda o `coleta.py` no GitHub (testa cada site, lê os commits e robôs da semana de cada repositório e o vencimento dos domínios no Registro.br);
   - lê o resultado no log (pedaços `RELATORIO_PARTE`), monta o HTML e imprime o PDF com o Google Chrome.
4. A tarefa sobe o PDF no Drive e manda um resumo curto.

A coleta roda no GitHub porque a sessão do Claude não consegue abrir os sites nem o Registro.br direto.

## O que o PDF traz

- Página 1: números da semana, "Precisa de atenção" (site fora do ar, site automático parado, domínio a renovar ou a pagar, robô falhando, tarefa que não rodou) e um cartão por site, com as visitas da semana, quando lidas (páginas abertas, 7 dias completos, Cloudflare Web Analytics).
- Página 2: todos os domínios (vencimento e o que fazer) e os robôs do GitHub e as tarefas do Claude.
- Página 3: o que mudou em cada site na semana.

Regras do Lucas para PDF: página inteira, sem sobra em branco (o texto cresce sozinho até encher a página), listas em vez de tabelas e o nome "Lucas".

## Para mudar

- Site novo, domínio novo ou decisão sobre domínio (renovar, pagar, decidir, deixar expirar): edite `config.json`.
- Tarefa do Claude que deve aparecer: acrescente uma palavra do nome dela em `"tarefas"` no `config.json`.
