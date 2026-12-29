# Calendários para assinar (loterias.ics e loteca.ics)

Assinado pelos clientes no celular: erro aqui aparece no calendário de todo mundo.

- `loterias.ics` ("Lotérica da Avenida"): todas as loterias, com a Loteca. Assina-se no lotoavenida.com.br.
- `loteca.ics` ("Bolão Loteca"): só a Loteca. Assina-se no bolaoloteca.com.br.
- Os dois ficam na raiz e são GERADOS por `python3 calendario/gera.py`. Não editar na mão. Os endereços não podem mudar: quem assinou perde as atualizações.
- Todo mês, com o PDF novo do cronograma da Caixa: `python3 calendario/importa_cronograma.py arquivo.pdf` (grava `loterias.json`), acrescentar as apurações da Loteca em `loteca.json` e rodar `gera.py`. Quando faltam menos de 4 dias de sorteios, o robô falha de propósito e o GitHub manda e-mail.
- Fonte da Loteca: `calendario/loteca.json`. Ao editar, mudar também `atualizado` (horário de Brasília).
- `concursos`: `limite` é o limite de apostas da Caixa naquele concurso. O calendário mostra o bolão fechando 15 minutos antes. O limite muda a cada concurso: nunca repetir o anterior nem deduzir.
- `apuracoes`: dias previstos no cronograma da Caixa, sem número de concurso. As versões de 15/12 e 23/12/2026 trazem os mesmos dias (11, 18 e 25/01/2027), mas numeram diferente, e a de 23/12 põe o 1292 no dia 07/01, antes do limite de apostas dele (09/01, 15h). Por isso 07/01 e os números ficaram de fora.
- Robô `.github/workflows/calendario-loteca.yml`: uma vez por dia lê o `dados.json` do bolaoloteca.com.br e traz o limite do concurso novo (`fechamento` + 15 minutos, ou `proximo` com `confirmado: true` e hora). As apurações de fevereiro em diante entram à mão, com o cronograma da Caixa.

## Lua cheia (uso pessoal do Vila)

`/lua/` tem o calendário da lua cheia de 2027. Não ligar em nenhuma página nem pôr no sitemap (pedido de 29/12/2026).
