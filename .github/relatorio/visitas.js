// Visitas da semana, lidas do Cloudflare Web Analytics. SÓ LEITURA.
// Rodar na ferramenta "execute" do conector do Cloudflare (cole este arquivo inteiro em "code").
// Devolve o conteúdo do visitas.json que o pdf.py recebe em --visitas.
// Lê de 6 em 6 horas de propósito: janela longa volta como amostra de 10 em 10 e site pequeno aparece com zero.
// São páginas abertas (não pessoas), dos 7 dias completos antes de hoje, no horário de Brasília.
async () => {
  const H = 3600e3, BR = 3 * H, dia = (t) => new Date(t - BR).toISOString().slice(0, 10);
  const fim = Date.parse(dia(Date.now()) + "T03:00:00Z"), ini = fim - 7 * 24 * H;
  const lista = await cloudflare.request({ method: "GET", path: `/accounts/${accountId}/rum/site_info/list`, query: { per_page: 100 } });
  const nome = {}, sites = {};
  for (const s of lista.result) {
    const d = (s.host || s.ruleset?.zone_name || "").replace(/^www\./, "");
    if (d) { nome[s.site_tag] = d; sites[d] = 0; }
  }
  const q = `query($a:String!,$x:Time!,$y:Time!){viewer{accounts(filter:{accountTag:$a}){
    v:rumPageloadEventsAdaptiveGroups(limit:1000,filter:{datetime_geq:$x,datetime_lt:$y}){count avg{sampleInterval} dimensions{siteTag}}}}}`;
  let amostra = false;
  for (let t = ini; t < fim; t += 6 * H) {
    const r = await cloudflare.request({ method: "POST", path: "/graphql", body: { query: q, variables: { a: accountId, x: new Date(t).toISOString(), y: new Date(t + 6 * H).toISOString() } } });
    if (r.errors?.length) throw new Error(r.errors[0].message);
    for (const g of r.data.viewer.accounts[0].v) {
      const d = nome[g.dimensions.siteTag];
      if (!d) continue;
      sites[d] += g.count;
      if (g.avg.sampleInterval > 1) amostra = true;
    }
  }
  return { de: dia(ini), ate: dia(fim - 1), amostra, sites };
}
