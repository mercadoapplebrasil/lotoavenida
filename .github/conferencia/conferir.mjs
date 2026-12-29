// Confere os sites do Vila página por página, num Chrome de verdade, na largura do iPhone 11.
// Só lê: não preenche formulário, não envia nada e não conta como visita (o contador é bloqueado).
// Uso: node conferir.mjs                      confere os sites no ar
//      node conferir.mjs --local PASTA        confere clones em PASTA/<repo> (para testar antes de publicar)
//      node conferir.mjs --site goldopeixe    só um site
import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const arg = n => { const i = process.argv.indexOf(n); return i > 0 ? process.argv[i + 1] : null; };
const LOCAL = arg("--local"), SO = arg("--site");
const MAX_PAGINAS = 90;
const UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36";
const POR_SCRIPT = new Set(["notificacoes", "compartilhar", "tema", "topo", "top"]);   // botões do menu: quem abre é o extras.js, não uma âncora
const NAO_ABRIR = /\/(adm|fonte|novo|tools|scripts)(\/|$)/;           // painéis e rascunhos
const BLOQUEAR = /cloudflareinsights\.com|\/cdn-cgi\/rum|script\.google(usercontent)?\.com|onesignal/;
const TIPOS = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".json": "application/json", ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp", ".ico": "image/x-icon", ".mp3": "audio/mpeg", ".woff2": "font/woff2", ".webmanifest": "application/manifest+json", ".xml": "application/xml", ".ics": "text/calendar", ".txt": "text/plain" };

const cfg = JSON.parse(fs.readFileSync(path.join(AQUI, "../relatorio/config.json"), "utf8"));
const sites = cfg.sites.filter(s => !SO || s.repo.toLowerCase() === SO.toLowerCase());
const porHost = new Map(cfg.sites.flatMap(s => [[s.dominio, s], ["www." + s.dominio, s]]));
const espera = ms => new Promise(r => setTimeout(r, ms));

function arquivoLocal(u) {                                           // imita o GitHub Pages
  const s = porHost.get(u.hostname), raiz = path.resolve(LOCAL, s.repo);
  let p = path.join(raiz, decodeURIComponent(u.pathname));
  if (!p.startsWith(raiz)) return null;
  if (fs.existsSync(p) && fs.statSync(p).isDirectory()) p = path.join(p, "index.html");
  if (!fs.existsSync(p) && fs.existsSync(p + ".html")) p += ".html";
  return fs.existsSync(p) ? p : null;
}

const vistos = new Map();                                            // endereço -> status (0 = não respondeu)
async function status(url) {
  const u = new URL(url); u.hash = "";
  if (LOCAL && porHost.has(u.hostname)) return arquivoLocal(u) ? 200 : 404;
  if (!vistos.has(u.href)) vistos.set(u.href, (async () => {
    for (let t = 0; t < 3; t++) {
      try {
        const r = await fetch(u.href, { headers: { "user-agent": UA, "accept-language": "pt-BR,pt;q=0.9", accept: "text/html,*/*" }, redirect: "follow", signal: AbortSignal.timeout(25000) });
        r.body?.cancel().catch(() => {});
        if (r.status < 500) return r.status;
        if (t === 2) return r.status;
      } catch (e) { if (t === 2) return 0; }
      await espera(2500 * (t + 1));
    }
  })());
  return vistos.get(u.href);
}

async function doSitemap(s) {
  try {
    const u = new URL("/sitemap.xml", s.url);
    const xml = LOCAL ? fs.readFileSync(arquivoLocal(u), "utf8") : await (await fetch(u, { signal: AbortSignal.timeout(25000) })).text();
    return [...xml.matchAll(/<loc>\s*([^<\s]+)\s*<\/loc>/g)].map(m => m[1].replace(/&amp;/g, "&"));
  } catch { return []; }
}

async function confereSite(nav, s) {
  const erros = new Set(), atencao = new Set(), externos = new Map();
  const ctx = await nav.newContext({ viewport: { width: 375, height: 812 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true, locale: "pt-BR", timezoneId: "America/Sao_Paulo", serviceWorkers: "block" });
  await ctx.route("**/*", r => {
    const q = r.request(), u = new URL(q.url());
    if (BLOQUEAR.test(q.url()) || !["GET", "HEAD"].includes(q.method())) return r.abort();
    if (LOCAL && porHost.has(u.hostname)) {
      const f = arquivoLocal(u);
      return f ? r.fulfill({ body: fs.readFileSync(f), contentType: TIPOS[path.extname(f).toLowerCase()] || "application/octet-stream" }) : r.fulfill({ status: 404, body: "" });
    }
    return r.continue();
  });
  const doSite = u => porHost.get(u.hostname) === s;
  const chave = u => { const x = new URL(u); x.hash = ""; x.search = ""; x.pathname = x.pathname.replace(/index\.html$/, ""); return x.href; };
  const fila = [...new Set([s.url, ...await doSitemap(s)].map(chave))], abertas = new Set();
  const ancoras = [], ids = new Map(), internos = new Map();
  while (fila.length && abertas.size < MAX_PAGINAS) {
    const url = fila.shift();
    if (abertas.has(url)) continue;
    abertas.add(url);
    const onde = new URL(url).pathname;
    let pg, resp;
    const js = new Set(), faltou = new Set();
    for (let t = 0; t < 2; t++) {                                   // segunda chance: falha passageira não vira e-mail
      js.clear(); faltou.clear();
      pg = await ctx.newPage();
      pg.on("pageerror", e => js.add(String(e.message).split("\n")[0].slice(0, 160)));
      pg.on("response", r => { try { const u = new URL(r.url()); if (porHost.has(u.hostname) && r.status() >= 400 && r.request().resourceType() !== "document") faltou.add(`${u.pathname} (${r.status()})`); } catch {} });
      try { resp = await pg.goto(url, { waitUntil: "load", timeout: 45000 }); await pg.waitForTimeout(1200); } catch (e) { resp = null; }
      if (resp?.ok() && !js.size && !faltou.size) break;
      if (t === 0) { await pg.close(); await espera(LOCAL ? 0 : 4000); }
    }
    if (!resp?.ok()) { erros.add(`${onde}: a página não abriu (${resp ? resp.status() : "sem resposta"})`); await pg.close(); continue; }
    for (const e of js) erros.add(`${onde}: erro de JavaScript: ${e}`);
    for (const e of faltou) erros.add(`${onde}: arquivo que falta: ${e}`);
    const d = await pg.evaluate(async () => {
      const img = [...document.images];
      img.forEach(i => { i.loading = "eager"; });
      await Promise.race([Promise.all(img.map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))), new Promise(r => setTimeout(r, 8000))]);
      return {
        links: [...document.querySelectorAll("a[href]")].map(a => ({ h: a.href, t: (a.textContent || a.getAttribute("aria-label") || "").trim().replace(/\s+/g, " ").slice(0, 60) })),
        ids: [...document.querySelectorAll("[id],a[name]")].map(e => e.id || e.name),
        img: img.filter(i => i.currentSrc && i.complete && !i.naturalWidth).map(i => i.currentSrc.slice(0, 200)),
        semAlt: img.filter(i => !i.hasAttribute("alt")).length,
        largura: document.documentElement.scrollWidth - document.documentElement.clientWidth,
        titulo: document.title.trim(),
        desc: document.querySelector('meta[name="description"]')?.content.trim() || "",
        noindex: /noindex/.test(document.querySelector('meta[name="robots"]')?.content || ""),
      };
    }).catch(e => null);
    await pg.close();
    if (!d) { atencao.add(`${onde}: não consegui ler a página`); continue; }
    ids.set(url, new Set(d.ids));
    for (const i of d.img) { const h = (() => { try { return new URL(i).hostname; } catch { return ""; } })(); (porHost.has(h) || i.startsWith("data:") ? erros : atencao).add(`${onde}: imagem que não abre: ${i.slice(0, 120)}`); }
    if (d.largura > 1) erros.add(`${onde}: a página rola para o lado no iPhone (${d.largura}px a mais)`);
    if (!d.titulo) erros.add(`${onde}: sem título`);
    if (!d.desc && !d.noindex) atencao.add(`${onde}: sem descrição para o Google`);
    if (d.semAlt) atencao.add(`${onde}: ${d.semAlt} imagem(ns) sem descrição (alt)`);
    for (const l of d.links) {
      let u; try { u = new URL(l.h); } catch { erros.add(`${onde}: endereço inválido em "${l.t}": ${l.h}`); continue; }
      if (!/^https?:$/.test(u.protocol)) continue;
      if (doSite(u)) {
        const k = chave(u);
        if (!internos.has(k)) internos.set(k, `${onde} ("${l.t}")`);
        if (u.hash.length > 1 && !/[=/!]/.test(u.hash)) ancoras.push({ k, id: decodeURIComponent(u.hash.slice(1)), onde, t: l.t });
        const pagina = !/\.[a-z0-9]{2,12}$/i.test(u.pathname) || /\.html$/.test(u.pathname);
        if (pagina && !NAO_ABRIR.test(u.pathname) && !abertas.has(k) && !fila.includes(k)) fila.push(k);
      } else if (!externos.has(u.href)) externos.set(u.href, `${onde} ("${l.t}")`);
    }
  }
  if (fila.length) atencao.add(`parei em ${MAX_PAGINAS} páginas; faltaram ${fila.length}`);
  for (const [k, onde] of internos) if (!abertas.has(k)) { const c = await status(k); if (c >= 400 || c === 0) erros.add(`link quebrado (${c || "sem resposta"}): ${k}, em ${onde}`); }
  for (const a of ancoras) if (ids.has(a.k) && !ids.get(a.k).has(a.id) && !POR_SCRIPT.has(a.id)) atencao.add(`${a.onde}: "${a.t}" leva a #${a.id}, que não existe na página`);
  await ctx.close();
  // Links para fora: só 404, 410 e domínio que sumiu. Muitos sites recusam robô (403, 429), e isso não é link quebrado.
  const ext = [...externos]; let i = 0;
  await Promise.all(Array.from({ length: 6 }, async () => {
    while (i < ext.length) {
      const [h, onde] = ext[i++];
      if (LOCAL && !porHost.has(new URL(h).hostname)) continue;
      const c = await status(h);
      if (c === 404 || c === 410) (porHost.has(new URL(h).hostname) ? erros : atencao).add(`link para fora quebrado (${c}): ${h}, em ${onde}`);
    }
  }));
  return { s, paginas: abertas.size, externos: ext.length, erros: [...erros], atencao: [...atencao] };
}

const nav = await chromium.launch(process.env.CI ? { channel: "chrome" } : {});
const linhas = ["# Conferência dos sites", ""], total = { erros: 0, atencao: 0, paginas: 0 };
const feitos = [], lista = [...sites]; let prox = 0;
await Promise.all(Array.from({ length: 4 }, async () => {            // 4 sites por vez
  while (prox < lista.length) {
    const n = prox++, s = lista[n];
    try { feitos[n] = await confereSite(nav, s); } catch (e) { feitos[n] = { s, paginas: 0, externos: 0, erros: [`a conferência parou: ${String(e).slice(0, 200)}`], atencao: [] }; }
  }
}));
for (const r of feitos) {
  total.erros += r.erros.length; total.atencao += r.atencao.length; total.paginas += r.paginas;
  linhas.push(`## ${r.erros.length ? "❌" : r.atencao.length ? "⚠️" : "✅"} ${r.s.nome}`, `${r.paginas} páginas e ${r.externos} links para fora`, ...r.erros.map(e => `- ERRO: ${e}`), ...r.atencao.map(e => `- Atenção: ${e}`), "");
}
await nav.close();
linhas.splice(1, 0, "", `${total.paginas} páginas em ${sites.length} sites. ${total.erros} erro(s) e ${total.atencao} ponto(s) de atenção.`);
console.log(linhas.join("\n"));
if (process.env.GITHUB_STEP_SUMMARY) fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, linhas.join("\n"));
process.exit(total.erros ? 1 : 0);
