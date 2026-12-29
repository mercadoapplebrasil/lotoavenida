#!/usr/bin/env python3
"""Monta o PDF do relatório semanal dos sites (roda na sessão do Claude, não no GitHub).

Uso (tudo de uma vez, como faz a tarefa agendada de sexta):
    python3 pdf.py --coletar --tarefas tarefas.json --saida "Relatório dos sites - 2026-12-25.pdf"
--coletar dispara o workflow relatorio.yml no repositório lotoavenida (precisa do gh com acesso),
espera terminar, lê o resultado no log e guarda em dados.json ao lado do PDF.
Para refazer o PDF de uma coleta já feita: --dados dados.json em vez de --coletar.

tarefas.json é a lista das tarefas agendadas do Claude, tirada do list_triggers:
    [{"nome": "...", "cron": "CRON_TZ=America/Sao_Paulo 7 8 * * *", "ativa": true,
      "ultima_status": "SUCCEEDED" | "FAILED" | "ABANDONED" | "", "ultima_quando": "ISO", "ultima_motivo": "..."}]
Só entram as tarefas cujo nome tem uma das palavras de "tarefas" em config.json.

--visitas visitas.json (opcional): páginas abertas na semana, tiradas do Cloudflare com o visitas.js:
    {"de": "AAAA-MM-DD", "ate": "AAAA-MM-DD", "amostra": false, "sites": {"dominio.com.br": 85}}
Sem esse arquivo o relatório sai igual, só sem as visitas.

O PDF sai em A4, com o texto crescendo para ocupar a página inteira (regra do Lucas), listas em vez
de tabelas e o nome "Lucas". Precisa do Google Chrome (google-chrome) para imprimir o HTML.
No fim imprime um RESUMO curto em texto, para a mensagem da tarefa.
"""
import argparse
import base64
import datetime as dt
import gzip
import html
import json
import os
import re
import shutil
import subprocess
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(AQUI, "config.json"), encoding="utf-8"))
REPO_COLETA = CFG["dono"] + "/lotoavenida"
BR = dt.timezone(dt.timedelta(hours=-3))
DIAS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
e = html.escape


# ---------------------------------------------------------------- coleta pelo GitHub

def gh(*args, texto=False):
    r = subprocess.run(["gh", "api", *args], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise SystemExit(f"gh api {' '.join(args)} falhou: {r.stderr.strip()[:300]}")
    return r.stdout if texto else json.loads(r.stdout)


def coletar():
    inicio = dt.datetime.now(dt.timezone.utc) - dt.timedelta(seconds=20)
    gh("-X", "POST", f"repos/{REPO_COLETA}/actions/workflows/relatorio.yml/dispatches", "-f", "ref=main", texto=True)
    run = None
    for _ in range(60):  # até ~8 minutos
        time.sleep(8)
        runs = gh(f"repos/{REPO_COLETA}/actions/workflows/relatorio.yml/runs?event=workflow_dispatch&per_page=5")["workflow_runs"]
        novos = [r for r in runs if dt.datetime.fromisoformat(r["created_at"].replace("Z", "+00:00")) >= inicio]
        if novos and novos[0]["status"] == "completed":
            run = novos[0]
            break
    if not run:
        raise SystemExit("a coleta no GitHub não terminou em 8 minutos")
    if run["conclusion"] != "success":
        raise SystemExit(f"a coleta no GitHub terminou com '{run['conclusion']}': {run['html_url']}")
    job = gh(f"repos/{REPO_COLETA}/actions/runs/{run['id']}/jobs")["jobs"][0]
    log = gh(f"repos/{REPO_COLETA}/actions/jobs/{job['id']}/logs", texto=True)
    partes = {}
    for m in re.finditer(r"RELATORIO_PARTE (\d+)/(\d+) ([A-Za-z0-9+/=]+)", log):
        partes[int(m.group(1))] = (int(m.group(2)), m.group(3))
    if not partes:
        raise SystemExit("não achei o resultado da coleta no log do GitHub")
    total = next(iter(partes.values()))[0]
    if sorted(partes) != list(range(1, total + 1)):
        raise SystemExit("o resultado da coleta veio incompleto no log")
    bruto = "".join(partes[i][1] for i in range(1, total + 1))
    dados = json.loads(gzip.decompress(base64.b64decode(bruto)).decode("utf-8"))
    dados["coleta_url"] = run["html_url"]
    return dados


# ---------------------------------------------------------------- datas e textos

def quando(iso):
    if not iso:
        return None
    return dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(BR)


def dm(d):
    return f"{d.day:02d}/{d.month:02d}"


def dmy(d):
    return f"{d.day:02d}/{d.month:02d}/{d.year}"


def hm(d):
    return f"{d.hour}h{d.minute:02d}"


def plural(n, um, varios):
    return f"{n} {um if n == 1 else varios}"


def corta(t, n=92):
    t = " ".join(str(t).split())
    return t if len(t) <= n else t[: n - 1].rstrip(" ,;:-") + "…"


def cron_txt(expr):
    partes = (expr or "").replace("CRON_TZ=America/Sao_Paulo", "").split()
    if len(partes) != 5:
        return expr or ""
    mi, ho, dia, mes, sem = partes
    horas = " e ".join(f"{int(h)}h{int(mi):02d}" for h in ho.split(",")) if mi.isdigit() else ho
    nomes = {"0": "domingo", "1": "segunda", "2": "terça", "3": "quarta", "4": "quinta", "5": "sexta", "6": "sábado", "7": "domingo"}
    if sem == "*":
        dias = "todo dia"
    elif sem == "1-5":
        dias = "seg a sex"
    elif sem in nomes:
        dias = ("todo " if sem in ("0", "6", "7") else "toda ") + nomes[sem]
    else:
        dias = " e ".join(nomes.get(x, x)[:3] for x in sem.split(","))
    return f"{dias}, {horas}"


def proxima_sexta(d):
    falta = (4 - d.weekday()) % 7 or 7
    return d + dt.timedelta(days=falta)


def le_visitas(arq):
    """visitas.json conferido, ou None se não veio."""
    if not arq:
        return None
    v = json.load(open(arq, encoding="utf-8"))
    if not (isinstance(v.get("sites"), dict) and v["sites"] and all(isinstance(n, int) and n >= 0 for n in v["sites"].values())):
        raise SystemExit("visitas.json fora do formato (veja o começo do pdf.py)")
    dt.date.fromisoformat(v["de"]), dt.date.fromisoformat(v["ate"])
    return v


def milhar(n):
    return f"{n:,}".replace(",", ".")


# ---------------------------------------------------------------- análise

def analisa(dados, tarefas):
    agora = quando(dados["gerado"])
    preco = CFG.get("preco_dominio", 40)
    atencao = []  # (ordem, nível, texto)

    sites = dados["sites"]
    ativos = [s for s in sites if not s.get("pausa")]
    no_ar = [s for s in ativos if s.get("no_ar")]
    for s in ativos:
        if not s.get("no_ar"):
            atencao.append((0, "vermelho", f"{s['nome']} ({s['dominio']}) fora do ar: {s.get('erro') or 'sem resposta'}."))
        if s.get("atualizado_erro"):
            atencao.append((1, "amarelo", f"{s['nome']}: {s['atualizado_erro']}."))
        elif s.get("dias_sem_atualizar") is not None and s["dias_sem_atualizar"] > s.get("limite", 3):
            atencao.append((1, "vermelho", f"{s['nome']} sem atualizar há {s['dias_sem_atualizar']} dias (última: {dm(dt.date.fromisoformat(s['atualizado']))})."))
    for s in sites:
        if s.get("pausa") and not s.get("no_ar"):
            atencao.append((3, "amarelo", f"{s['nome']} (em pausa) não mostrou a página de pausa: {s.get('erro') or 'sem resposta'}."))

    doms = dados["dominios"]
    decidir = [d for d in doms if d["grupo"] == "decidir" and d.get("pagamento_pendente")]
    for d in doms:
        if d.get("situacao") and d["grupo"] in ("renovar", "pagar"):
            atencao.append((2, "amarelo", f"{d['dominio']}: {d['situacao']}."))
            continue
        dias = d.get("dias")
        if d.get("pagamento_pendente") and d["grupo"] == "renovar":
            atencao.append((2, "amarelo", f"O pagamento de {d['dominio']} ainda não aparece no Registro.br (pedido de {dm(dt.date.fromisoformat(d['registro']))}) · R$ {preco}."))
            continue
        if d["grupo"] == "renovar" and dias is not None and dias <= 60:
            nivel = "vermelho" if dias <= 15 else "amarelo"
            atencao.append((1 if dias <= 15 else 2, nivel,
                            f"Renovar {d['dominio']} até {dmy(dt.date.fromisoformat(d['expira']))} ({plural(dias, 'dia', 'dias')}) · R$ {preco}."))
        if d["grupo"] == "pagar" and d.get("pagamento_pendente"):
            atencao.append((2, "amarelo", f"Pagar {d['dominio']} no Registro.br (pedido de {dm(dt.date.fromisoformat(d['registro']))}) · R$ {preco}."))
        if d["grupo"] == "deixar" and dias is not None and 0 <= dias <= 30 and not d.get("pagamento_pendente"):
            atencao.append((6, "cinza", f"{d['dominio']} expira em {dm(dt.date.fromisoformat(d['expira']))}: decidido deixar expirar, não precisa fazer nada."))
    if decidir:
        nomes = ", ".join(d["dominio"].replace(".com.br", "") for d in decidir)
        atencao.append((2, "amarelo", f"Decidir se paga {plural(len(decidir), 'domínio', 'domínios')} da liberação ({nomes}) · R$ {preco} cada."))

    robos_total = robos_falhas = 0
    for nome, r in dados["repos"].items():
        if r.get("erro"):
            atencao.append((4, "amarelo", f"Não consegui ler o repositório {nome} no GitHub: {r['erro']}."))
        for w, info in r["robos"].items():
            robos_total += info["total"]
            robos_falhas += info["falhas"]
            if info["falhas"]:
                rotulo = "Publicação do site" if w == "pages build and deployment" else f"Robô \"{w}\""
                if info["ultima_conclusao"] in ("failure", "timed_out", "startup_failure"):
                    atencao.append((1, "vermelho", f"{rotulo} ({nome}) está falhando: {plural(info['falhas'], 'falha', 'falhas')} na semana, inclusive a última."))
                else:
                    atencao.append((5, "cinza", f"{rotulo} ({nome}) falhou {plural(info['falhas'], 'vez', 'vezes')} na semana e já voltou a funcionar."))

    chaves = CFG.get("tarefas", [])
    tarefas_sites = [t for t in tarefas if t.get("ativa", True) and any(k.lower() in t.get("nome", "").lower() for k in chaves)]
    for t in tarefas_sites:
        st = (t.get("ultima_status") or "").upper()
        if "FAILED" in st or "ABANDONED" in st:
            motivo = motivo_txt(t.get("ultima_motivo"))
            q = quando(t.get("ultima_quando"))
            atencao.append((3, "amarelo", f"Tarefa \"{t['nome']}\" não rodou na última vez" + (f" ({dm(q)})" if q else "") + (f": {motivo}." if motivo else ".")))

    atencao.sort(key=lambda x: x[0])
    commits = sum(len(r["commits"]) for r in dados["repos"].values())
    com_mudanca = sum(1 for r in dados["repos"].values() if r["commits"])
    pendentes = [d for d in doms if d.get("pagamento_pendente") and d["grupo"] != "deixar"]
    futuros = sorted((d for d in doms if d["grupo"] == "renovar" and d.get("dias") is not None), key=lambda d: d["dias"])
    return {
        "agora": agora, "desde": quando(dados["desde"]), "atencao": atencao, "ativos": ativos, "no_ar": no_ar,
        "commits": commits, "com_mudanca": com_mudanca, "robos_total": robos_total, "robos_falhas": robos_falhas,
        "pendentes": pendentes, "proximo_venc": futuros[0] if futuros else None, "tarefas": tarefas_sites,
    }


def motivo_txt(m):
    m = (m or "").upper()
    if not m or m.endswith("UNSPECIFIED"):
        return ""
    if "USAGE_LIMIT" in m:
        return "limite de uso do Claude"
    return m.replace("ROUTINE_RUN_FAILURE_REASON_", "").replace("_", " ").lower()


# ---------------------------------------------------------------- HTML

CSS = """
:root{--verde:#15803d;--verdeF:#dcfce7;--amarelo:#a16207;--amareloF:#fef3c7;--vermelho:#b91c1c;--vermelhoF:#fee2e2;--cinza:#4b5563;--cinzaF:#eef0f3;--linha:#e3e6ea;--tx:#111827;--ap:#4b5563;--fundo:#0f172a}
@page{size:A4;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{font-family:Inter,"Helvetica Neue",Arial,sans-serif;color:var(--tx);font-variant-numeric:tabular-nums}
.pg{width:210mm;height:297mm;padding:10mm 11mm 7mm;display:flex;flex-direction:column;overflow:hidden;break-after:page;page-break-after:always}
.pg:last-child{break-after:auto;page-break-after:auto}
.cx{--s:1;flex:none;display:flex;flex-direction:column;gap:calc(3.4mm*var(--s));font-size:calc(10pt*var(--s));line-height:1.3}
.rod{margin-top:auto;padding-top:2mm;border-top:.3mm solid var(--linha);font-size:7.5pt;color:var(--ap);display:flex;justify-content:space-between;gap:4mm}
.topo{background:var(--fundo);color:#fff;border-radius:calc(3mm*var(--s));padding:calc(4.6mm*var(--s)) calc(5.5mm*var(--s))}
.topo h1{font-size:calc(23pt*var(--s));font-weight:800;letter-spacing:-.02em;line-height:1.05}
.topo p{font-size:calc(10.5pt*var(--s));opacity:.86;margin-top:calc(1.6mm*var(--s))}
.mini{display:flex;justify-content:space-between;align-items:baseline;border-bottom:.4mm solid var(--fundo);padding-bottom:calc(1.6mm*var(--s))}
.mini b{font-size:calc(12pt*var(--s));font-weight:800}
.mini span{font-size:calc(9pt*var(--s));color:var(--ap)}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:calc(2.4mm*var(--s))}
.kpis.k5{grid-template-columns:repeat(5,1fr)}.k5 .kpi b{font-size:calc(16pt*var(--s))}
.kpi{border:.3mm solid var(--linha);border-radius:calc(2.6mm*var(--s));padding:calc(2.8mm*var(--s)) calc(3mm*var(--s))}
.kpi i{display:block;font-style:normal;font-size:calc(8pt*var(--s));color:var(--ap);text-transform:uppercase;letter-spacing:.04em;font-weight:600}
.kpi b{display:block;font-size:calc(18pt*var(--s));font-weight:800;line-height:1.1;margin-top:calc(1mm*var(--s))}
.kpi span{display:block;font-size:calc(8.5pt*var(--s));color:var(--ap);margin-top:calc(.6mm*var(--s))}
h2{font-size:calc(13.5pt*var(--s));font-weight:800;letter-spacing:-.01em;margin-bottom:calc(1.6mm*var(--s))}
h2 small{font-size:calc(9pt*var(--s));font-weight:500;color:var(--ap);margin-left:calc(2mm*var(--s))}
ul{list-style:none}
.av li{display:flex;gap:calc(2.2mm*var(--s));align-items:baseline;padding:calc(1.3mm*var(--s)) 0;border-bottom:.2mm solid var(--linha)}
.av li:last-child{border-bottom:0}
.pt{flex:none;width:calc(2.6mm*var(--s));height:calc(2.6mm*var(--s));border-radius:50%;position:relative;top:calc(.2mm*var(--s))}
.vermelho .pt{background:var(--vermelho)}.amarelo .pt{background:#d97706}.cinza .pt{background:#9ca3af}.verde .pt{background:var(--verde)}
.grade{display:grid;grid-template-columns:1fr 1fr;gap:calc(2.4mm*var(--s))}
.card{border:.3mm solid var(--linha);border-radius:calc(2.6mm*var(--s));padding:calc(2.4mm*var(--s)) calc(3mm*var(--s))}
.l1{display:flex;justify-content:space-between;align-items:center;gap:2mm}
.card b{font-size:calc(11pt*var(--s));font-weight:700}
.card .d{color:var(--ap);font-size:calc(8.5pt*var(--s))}
.card .in{font-size:calc(9pt*var(--s));margin-top:calc(1mm*var(--s))}
.chip{font-size:calc(7.8pt*var(--s));font-weight:700;padding:calc(.5mm*var(--s)) calc(2mm*var(--s));border-radius:99px;white-space:nowrap}
.chip.verde{background:var(--verdeF);color:var(--verde)}.chip.amarelo{background:var(--amareloF);color:var(--amarelo)}
.chip.vermelho{background:var(--vermelhoF);color:var(--vermelho)}.chip.cinza{background:var(--cinzaF);color:var(--cinza)}
.lista li{display:flex;justify-content:space-between;gap:calc(3mm*var(--s));align-items:center;padding:calc(1.25mm*var(--s)) 0;border-bottom:.2mm solid var(--linha)}
.lista li:last-child{border-bottom:0}
.lista.duas{column-count:2;column-gap:calc(6mm*var(--s))}
.lista.duas li{break-inside:avoid;-webkit-column-break-inside:avoid}
.lista.duas li:last-child{border-bottom:.2mm solid var(--linha)}
.lista .t{flex:1;min-width:0}
.lista small{display:block;color:var(--ap);font-size:calc(8.5pt*var(--s))}
.muda{display:grid;grid-template-columns:1fr 1fr;gap:calc(2.4mm*var(--s))}
.muda .card ul{margin-top:calc(1mm*var(--s))}
.muda .card li{font-size:calc(8.6pt*var(--s));padding:calc(.7mm*var(--s)) 0;border-top:.2mm solid var(--linha);color:#1f2937}
.muda .card li span{color:var(--ap)}
.nota{font-size:calc(8.5pt*var(--s));color:var(--ap)}
"""

AJUSTA = """
function ajusta(){
  document.querySelectorAll('.pg').forEach(function(pg){
    var cx=pg.querySelector('.cx'), rod=pg.querySelector('.rod'), cs=getComputedStyle(pg);
    var disp=pg.clientHeight-parseFloat(cs.paddingTop)-parseFloat(cs.paddingBottom)-(rod?rod.offsetHeight:0)-8;
    cx.style.height='auto'; cx.style.justifyContent='flex-start';
    var lo=0.5, hi=1.8;
    for(var i=0;i<26;i++){var m=(lo+hi)/2; cx.style.setProperty('--s',m); if(cx.scrollHeight<=disp) lo=m; else hi=m;}
    cx.style.setProperty('--s',lo); cx.style.height=disp+'px'; cx.style.justifyContent='space-between';
  });
  document.body.setAttribute('data-pronto','1');
}
if(document.fonts&&document.fonts.ready){document.fonts.ready.then(ajusta);}else{ajusta();}
"""


def chip(nivel, texto):
    return f'<span class="chip {nivel}">{e(texto)}</span>'


def pagina(conteudo, rodape_esq, n, total):
    return (f'<section class="pg"><div class="cx">{conteudo}</div>'
            f'<div class="rod"><span>{e(rodape_esq)}</span><span>Página {n} de {total}</span></div></section>')


def monta_html(dados, a, visitas=None):
    agora, desde = a["agora"], a["desde"]
    titulo_data = f"{DIAS[agora.weekday()].capitalize()}, {agora.day} de {MESES[agora.month - 1]} de {agora.year} · {hm(agora)}"
    semana = f"semana de {dm(desde)} a {dm(agora)}"
    prox = proxima_sexta(agora.date())
    rodape = f"Relatório automático · toda sexta às 1h31 · próximo: {DIAS[4]}, {dmy(prox)} · fontes: teste de cada site, GitHub{', Cloudflare' if visitas else ''} e Registro.br"

    # ---- página 1: resumo, atenção e sites
    pausados = [s for s in dados["sites"] if s.get("pausa")]
    k1 = f'{len(a["no_ar"])} de {len(a["ativos"])}'
    k1s = ("todos no ar" if len(a["no_ar"]) == len(a["ativos"]) else "tem site fora do ar") + (f" · {plural(len(pausados), 'em pausa', 'em pausa')}" if pausados else "")
    pv = a["proximo_venc"]
    k4 = plural(len(a["pendentes"]), "a pagar", "a pagar") if a["pendentes"] else "Em dia"
    k4s = f"próximo vencimento: {pv['dominio'].replace('.com.br', '')} em {dm(dt.date.fromisoformat(pv['expira']))}" if pv else ""
    k5 = ""
    if visitas:
        nossos = {s["dominio"] for s in dados["sites"]}
        total = sum(n for d, n in visitas["sites"].items() if d in nossos)
        periodo = f'de {dm(dt.date.fromisoformat(visitas["de"]))} a {dm(dt.date.fromisoformat(visitas["ate"]))}'
        k5 = (f'<div class="kpi"><i>Visitas</i><b>{milhar(total)}</b><span>páginas abertas {periodo}'
              + (" (estimativa)" if visitas.get("amostra") else "") + "</span></div>")
    kpis = (f'<div class="kpis{" k5" if k5 else ""}">'
            f'<div class="kpi"><i>Sites no ar</i><b>{e(k1)}</b><span>{e(k1s)}</span></div>'
            f'{k5}'
            f'<div class="kpi"><i>Mudanças publicadas</i><b>{a["commits"]}</b><span>em {plural(a["com_mudanca"], "site", "sites")} na semana</span></div>'
            f'<div class="kpi"><i>Robôs do GitHub</i><b>{a["robos_total"]}</b><span>execuções · {plural(a["robos_falhas"], "falha", "falhas")}</span></div>'
            f'<div class="kpi"><i>Domínios</i><b>{e(k4)}</b><span>{e(k4s)}</span></div></div>')
    if a["atencao"]:
        itens = "".join(f'<li class="{n}"><span class="pt"></span><span>{e(t)}</span></li>' for _, n, t in a["atencao"])
    else:
        itens = '<li class="verde"><span class="pt"></span><span>Nada pendente esta semana: todos os sites no ar, robôs em dia e domínios em ordem.</span></li>'
    atencao = f'<div><h2>Precisa de atenção</h2><ul class="av">{itens}</ul></div>'

    cards = []
    for s in dados["sites"]:
        r = dados["repos"].get(s["repo"], {})
        if s.get("pausa"):
            st = chip("cinza", "Em pausa") if s.get("no_ar") else chip("amarelo", "Pausa sem resposta")
        elif s.get("no_ar"):
            st = chip("verde", "No ar")
        else:
            st = chip("vermelho", "Fora do ar")
        linhas = []
        if s.get("atualizado"):
            d = dt.date.fromisoformat(s["atualizado"])
            dias = s.get("dias_sem_atualizar", 0)
            linhas.append(f"Atualizado em {dm(d)}" + (" (hoje)" if dias == 0 else " (ontem)" if dias == 1 else f" (há {dias} dias)"))
        elif r.get("ultimo_commit"):
            linhas.append(f"Última mudança: {dm(quando(r['ultimo_commit']['data']))}")
        info = plural(len(r.get("commits", [])), "mudança", "mudanças") + " na semana"
        if s.get("segundos") is not None:
            info += f" · abre em {str(s['segundos']).replace('.', ',')} s"
        linhas.append(info)
        if visitas and not s.get("pausa"):
            n = visitas["sites"].get(s["dominio"])
            linhas.append("Sem contador de visitas" if n is None else plural(n, "página aberta", "páginas abertas") + " na semana" if n < 1000 else f"{milhar(n)} páginas abertas na semana")
        if s.get("erro") and not s.get("no_ar"):
            linhas.append(s["erro"])
        cards.append(f'<div class="card"><div class="l1"><b>{e(s["nome"])}</b>{st}</div>'
                     f'<div class="d">{e(s["dominio"])} · {e(s.get("tipo") or "")}</div>'
                     + "".join(f'<div class="in">{e(x)}</div>' for x in linhas) + "</div>")
    sites = f'<div><h2>Os sites<small>{len(dados["sites"])} no total</small></h2><div class="grade">{"".join(cards)}</div></div>'
    topo = (f'<div class="topo"><h1>Relatório semanal dos sites</h1>'
            f'<p>{e(titulo_data)} · {e(semana)} · Lucas</p></div>')
    p1 = topo + kpis + atencao + sites

    # ---- página 2: domínios e robôs
    preco = CFG.get("preco_dominio", 40)
    ordem_grupo = {"pagar": 0, "decidir": 1, "renovar": 2, "deixar": 3}
    def chave(d):
        acao = 0 if (d.get("pagamento_pendente") and d["grupo"] != "deixar") or (d["grupo"] == "renovar" and (d.get("dias") or 999) <= 60) else 1
        return (acao, d.get("dias") if d.get("dias") is not None else 9999, ordem_grupo[d["grupo"]])
    linhas = []
    for d in sorted(dados["dominios"], key=chave):
        nota = d.get("nota")
        if d.get("situacao"):
            sub, c = d["situacao"], chip("cinza", "Livre" if d["situacao"] == "não registrado" else "Sem resposta")
        elif d.get("pagamento_pendente"):
            sub = f"pedido em {dmy(dt.date.fromisoformat(d['registro']))}, pagamento ainda não caiu"
            c = {"pagar": chip("amarelo", f"Pagar · R$ {preco}"), "decidir": chip("amarelo", f"Decidir · R$ {preco}"),
                 "deixar": chip("cinza", "Não pagar (decidido)"), "renovar": chip("amarelo", f"Pagar · R$ {preco}")}[d["grupo"]]
        else:
            venc = dt.date.fromisoformat(d["expira"])
            dias = d.get("dias")
            sub = f"vence em {dmy(venc)} ({plural(dias, 'dia', 'dias')})" if dias is not None and dias >= 0 else f"venceu em {dmy(venc)}"
            if d["grupo"] == "deixar":
                c = chip("cinza", "Vai expirar (decidido)")
            elif d["grupo"] == "renovar" and dias is not None and dias <= 60:
                c = chip("vermelho" if dias <= 15 else "amarelo", f"Renovar · R$ {preco}")
            else:
                c = chip("verde", "Pago")
        if nota:
            sub += f" · {nota}"
        linhas.append(f'<li><span class="t"><b>{e(d["dominio"])}</b><small>{e(sub)}</small></span>{c}</li>')
    total_pagar = len(a["pendentes"]) * preco
    dom_titulo = f'Domínios<small>{len(dados["dominios"])} no Registro.br' + (f' · R$ {total_pagar} em pedidos a pagar' if total_pagar else '') + '</small>'
    dominios = f'<div><h2>{dom_titulo}</h2><ul class="lista duas">{"".join(linhas)}</ul></div>'

    robos = []
    pub_total = pub_falhas = 0
    for nome, r in sorted(dados["repos"].items()):
        for w, info in sorted(r["robos"].items()):
            if w == "pages build and deployment":
                pub_total += info["total"]
                pub_falhas += info["falhas"]
                continue
            q = quando(info["ultima"])
            ok = info["ultima_conclusao"] == "success"
            c = chip("verde", "Em dia") if ok and not info["falhas"] else chip("cinza", "Voltou") if ok else chip("vermelho", "Falhando") if info["ultima_conclusao"] in ("failure", "timed_out", "startup_failure") else chip("cinza", str(info["ultima_conclusao"] or "rodando"))
            robos.append(f'<li><span class="t"><b>{e(w)}</b><small>{e(nome)} · {plural(info["total"], "execução", "execuções")}, {plural(info["falhas"], "falha", "falhas")} · última: {dm(q)} às {hm(q)}</small></span>{c}</li>')
    if pub_total:
        c = chip("verde", "Em dia") if not pub_falhas else chip("amarelo", plural(pub_falhas, "falha", "falhas"))
        robos.insert(0, f'<li><span class="t"><b>Publicação dos sites (GitHub Pages)</b><small>{plural(pub_total, "publicação", "publicações")} na semana, em todos os sites</small></span>{c}</li>')
    for t in a["tarefas"]:
        st = (t.get("ultima_status") or "").upper()
        q = quando(t.get("ultima_quando"))
        if "SUCCEEDED" in st:
            c, sub = chip("verde", "Rodou"), f"última: {dm(q)} às {hm(q)}" if q else "rodou"
        elif "FAILED" in st or "ABANDONED" in st:
            motivo = motivo_txt(t.get("ultima_motivo"))
            c, sub = chip("amarelo", "Não rodou"), (f"última tentativa: {dm(q)} às {hm(q)}" if q else "última tentativa") + (f" · {motivo}" if motivo else "")
        else:
            c, sub = chip("cinza", "Ainda não rodou"), "primeira execução pendente"
        robos.append(f'<li><span class="t"><b>{e(t["nome"])}</b><small>Tarefa do Claude · {e(cron_txt(t.get("cron")))} · {e(sub)}</small></span>{c}</li>')
    robos_html = f'<div><h2>Robôs e tarefas automáticas<small>últimos 7 dias</small></h2><ul class="lista duas">{"".join(robos)}</ul></div>'
    mini = f'<div class="mini"><b>Relatório semanal dos sites</b><span>{e(dmy(agora))} · {e(semana)}</span></div>'
    p2 = mini + dominios + robos_html

    # ---- página 3: o que mudou na semana
    blocos = []
    for s in dados["sites"]:
        r = dados["repos"].get(s["repo"], {})
        cs = sorted(r.get("commits", []), key=lambda c: c["data"], reverse=True)
        if not cs:
            continue
        vistos, itens = set(), []
        for c in cs:
            msg = corta(c["msg"])
            if msg in vistos:
                continue
            vistos.add(msg)
            itens.append(f'<li><span>{dm(quando(c["data"]))}</span> · {e(msg)}</li>')
            if len(itens) == 5:
                break
        blocos.append(f'<div class="card"><div class="l1"><b>{e(s["nome"])}</b>{chip("cinza", plural(len(cs), "mudança", "mudanças"))}</div><ul>{"".join(itens)}</ul></div>')
    sem = [s["nome"] for s in dados["sites"] if not dados["repos"].get(s["repo"], {}).get("commits")]
    muda = f'<div><h2>O que mudou na semana<small>as mudanças mais recentes de cada site</small></h2><div class="muda">{"".join(blocos)}</div></div>'
    if sem:
        muda += f'<p class="nota">Sem mudanças na semana: {e(", ".join(sem))}.</p>'
    p3 = mini + muda

    paginas = [p1, p2, p3] if blocos else [p1, p2]
    corpo = "".join(pagina(p, rodape, i, len(paginas)) for i, p in enumerate(paginas, 1))
    return (f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>Relatório semanal dos sites · {e(dmy(agora))}</title>'
            f'<style>{CSS}</style></head><body>{corpo}<script>{AJUSTA}</script></body></html>')


def imprime_pdf(arq_html, arq_pdf):
    chrome = next((c for c in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser") if shutil.which(c)), None)
    if not chrome:
        raise SystemExit("não achei o Google Chrome para gerar o PDF")
    cmd = [chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
           "--disable-extensions", "--hide-scrollbars", "--no-pdf-header-footer", "--print-to-pdf-no-header",
           "--run-all-compositor-stages-before-draw", "--virtual-time-budget=10000",
           f"--print-to-pdf={arq_pdf}", "file://" + os.path.abspath(arq_html)]
    subprocess.run(cmd, capture_output=True, timeout=180)
    if not os.path.isfile(arq_pdf) or open(arq_pdf, "rb").read(5) != b"%PDF-":
        raise SystemExit("o Chrome não gerou o PDF")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--coletar", action="store_true")
    ap.add_argument("--dados")
    ap.add_argument("--tarefas")
    ap.add_argument("--visitas")
    ap.add_argument("--saida", required=True)
    args = ap.parse_args()
    pasta = os.path.dirname(os.path.abspath(args.saida))
    visitas = le_visitas(args.visitas)
    if args.coletar:
        dados = coletar()
        json.dump(dados, open(os.path.join(pasta, "dados.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    elif args.dados:
        dados = json.load(open(args.dados, encoding="utf-8"))
    else:
        raise SystemExit("use --coletar ou --dados")
    tarefas = json.load(open(args.tarefas, encoding="utf-8")) if args.tarefas else []
    a = analisa(dados, tarefas)
    arq_html = os.path.join(pasta, "relatorio.html")
    open(arq_html, "w", encoding="utf-8").write(monta_html(dados, a, visitas))
    imprime_pdf(arq_html, args.saida)

    print("RESUMO")
    print(f"- Sites no ar: {len(a['no_ar'])} de {len(a['ativos'])}")
    print(f"- Mudanças publicadas na semana: {a['commits']} (em {a['com_mudanca']} sites)")
    print(f"- Robôs do GitHub: {a['robos_total']} execuções, {a['robos_falhas']} falhas")
    if visitas:
        nossos = {s["dominio"]: s["nome"] for s in dados["sites"]}
        tops = sorted(((n, nossos[d]) for d, n in visitas["sites"].items() if d in nossos), reverse=True)
        print(f"- Visitas na semana: {milhar(sum(n for n, _ in tops))} páginas abertas" + (" (estimativa)" if visitas.get("amostra") else "")
              + "; mais vistos: " + ", ".join(f"{nome} {milhar(n)}" for n, nome in tops[:3]))
    else:
        print("- Visitas: não lidas nesta rodada")
    for _, nivel, texto in a["atencao"]:
        if nivel != "cinza":
            print(f"- {texto}")
    print(f"PDF: {os.path.abspath(args.saida)}")


if __name__ == "__main__":
    main()
