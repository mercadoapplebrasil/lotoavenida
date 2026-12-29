# Calendário da Loteca (loteca.ics)

Assinado pelos clientes no celular: erro aqui aparece no calendário de todo mundo.

- `loteca.ics` (na raiz) é GERADO por `python3 calendario/gera.py`. Não editar na mão. O endereço não pode mudar: quem assinou perde as atualizações.
- Fonte: `calendario/loteca.json`. Ao editar, mudar também `atualizado` (horário de Brasília).
- `concursos`: `limite` é o limite de apostas da Caixa naquele concurso. O calendário mostra o bolão fechando 15 minutos antes. O limite muda a cada concurso: nunca repetir o anterior nem deduzir.
- `apuracoes`: dias previstos no cronograma da Caixa, sem número de concurso. As versões de 15/12 e 23/12/2026 trazem os mesmos dias (11, 18 e 25/01/2027), mas numeram diferente, e a de 23/12 põe o 1292 no dia 07/01, antes do limite de apostas dele (09/01, 15h). Por isso 07/01 e os números ficaram de fora.
- Robô `.github/workflows/calendario-loteca.yml`: uma vez por dia lê o `dados.json` do bolaoloteca.com.br e traz o limite do concurso novo (`fechamento` + 15 minutos, ou `proximo` com `confirmado: true` e hora). As apurações de fevereiro em diante entram à mão, com o cronograma da Caixa.
