#!/usr/bin/env python3
"""Coleta do relatório semanal dos sites. Roda no GitHub Actions (workflow relatorio.yml).

Junta o que só dá para ver de fora da sessão do Claude:
- se cada site responde e mostra o texto certo (e o tempo de resposta);
- quando os sites automáticos (Gol do Peixe, Folhinha, BetTrack) se atualizaram pela última vez;
- o que mudou em cada repositório nos últimos 7 dias (commits) e como foram os robôs (Actions);
- o vencimento de cada domínio no Registro.br (RDAP) e se o pagamento de um pedido novo ainda não caiu.

A lista de sites e domínios fica em config.json, na mesma pasta.
O resultado sai no log em pedaços "RELATORIO_PARTE i/N <base64>" (JSON compactado com gzip):
quem monta o PDF é o pdf.py, na sessão do Claude, que junta os pedaços.
"""
import base64
import datetime as dt
import gzip
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(AQUI, "config.json"), encoding="utf-8"))
DONO = CFG["dono"]
BR = dt.timezone(dt.timedelta(hours=-3))
AGORA = dt.datetime.now(BR)
DESDE = AGORA - dt.timedelta(days=7)
TOKEN = os.environ.get("GH_TOKEN", "")
UA = {"User-Agent": "relatorio-dos-sites (mercadoapplebrasil)"}
MESES = {m: i + 1 for i, m in enumerate(
    "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split())}


def baixa(url, headers=None, timeout=30):
    h = dict(UA)
    h.update(headers or {})
    t0 = time.time()
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout) as r:
        return r.status, r.read(), time.time() - t0


def gh(caminho):
    h = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if TOKEN:
        h["Authorization"] = "Bearer " + TOKEN
    return json.loads(baixa("https://api.github.com" + caminho, h)[1])


def data_atualizacao(regra, html):
    m = re.search(regra["padrao"], html)
    if not m:
        return None
    a, b, c = m.groups()
    if regra["ordem"] == "dmy":
        return dt.date(int(c), int(b), int(a))
    if regra["ordem"] == "ymd":
        return dt.date(int(a), int(b), int(c))
    return dt.date(int(c), MESES[b], int(a))


def confere_site(s):
    item = {k: s.get(k) for k in ("nome", "dominio", "url", "repo", "tipo")}
    item["pausa"] = bool(s.get("pausa"))
    for tentativa in range(3):
        try:
            codigo, corpo, seg = baixa(s["url"])
            html = corpo.decode("utf-8", "replace")
            item.update(codigo=codigo, segundos=round(seg, 2), texto_ok=s["texto"] in html, erro=None)
            item["no_ar"] = codigo == 200 and item["texto_ok"]
            if not item["texto_ok"]:
                item["erro"] = "no ar, mas sem o texto esperado"
            if s.get("atualiza"):
                d = data_atualizacao(s["atualiza"], html)
                if d:
                    item["atualizado"] = d.isoformat()
                    item["dias_sem_atualizar"] = (AGORA.date() - d).days
                    item["limite"] = s["atualiza"].get("limite", 3)
                else:
                    item["atualizado_erro"] = "não achei a data da última atualização na página"
            return item
        except urllib.error.HTTPError as e:
            item.update(codigo=e.code, no_ar=False, erro=f"respondeu {e.code}")
            if e.code < 500:
                return item
        except Exception as e:  # sem resposta, DNS, tempo esgotado
            item.update(codigo=None, no_ar=False, erro=str(e)[:120])
        time.sleep(8)
    return item


def repo(nome):
    r = {"commits": [], "robos": {}, "ultimo_commit": None, "erro": None}
    try:
        desde = DESDE.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        for c in gh(f"/repos/{DONO}/{nome}/commits?since={desde}&per_page=100"):
            r["commits"].append({"data": c["commit"]["committer"]["date"],
                                 "msg": c["commit"]["message"].split("\n")[0][:160]})
        ult = gh(f"/repos/{DONO}/{nome}/commits?per_page=1")
        if ult:
            r["ultimo_commit"] = {"data": ult[0]["commit"]["committer"]["date"],
                                  "msg": ult[0]["commit"]["message"].split("\n")[0][:160]}
        filtro = urllib.parse.quote(">=" + DESDE.date().isoformat())
        for pagina in range(1, 6):
            runs = gh(f"/repos/{DONO}/{nome}/actions/runs?created={filtro}&per_page=100&page={pagina}").get("workflow_runs", [])
            for run in runs:
                if run["name"] in CFG.get("robos_ignorar", []):
                    continue
                w = r["robos"].setdefault(run["name"], {"total": 0, "ok": 0, "falhas": 0, "ultima": None,
                                                         "ultima_conclusao": None, "falhas_quando": []})
                w["total"] += 1
                conclusao = run.get("conclusion")
                if conclusao == "success":
                    w["ok"] += 1
                elif conclusao in ("failure", "timed_out", "startup_failure"):
                    w["falhas"] += 1
                    w["falhas_quando"].append(run["created_at"])
                if w["ultima"] is None or run["created_at"] > w["ultima"]:
                    w["ultima"] = run["created_at"]
                    w["ultima_conclusao"] = conclusao or run.get("status")
            if len(runs) < 100:
                break
    except Exception as e:
        r["erro"] = str(e)[:160]
    return r


def dominio(nome, grupo):
    item = {"dominio": nome + ".com.br", "grupo": grupo, "nota": CFG.get("notas", {}).get(nome)}
    try:
        _, corpo, _ = baixa(f"https://rdap.registro.br/domain/{nome}.com.br", {"Accept": "application/rdap+json"})
        j = json.loads(corpo)
        ev = {e.get("eventAction"): (e.get("eventDate") or "")[:10] for e in j.get("events", [])}
        item.update(registro=ev.get("registration"), expira=ev.get("expiration"), status=j.get("status", []))
        if item["registro"] and item["expira"]:
            item["pagamento_pendente"] = item["expira"] <= item["registro"]
            item["dias"] = (dt.date.fromisoformat(item["expira"]) - AGORA.date()).days
    except urllib.error.HTTPError as e:
        item["situacao"] = "não registrado" if e.code == 404 else f"Registro.br respondeu {e.code}"
    except Exception as e:
        item["situacao"] = "sem resposta do Registro.br: " + str(e)[:80]
    return item


def main():
    sites = [confere_site(s) for s in CFG["sites"]]
    repos = {nome: repo(nome) for nome in sorted({s["repo"] for s in CFG["sites"]})}
    dominios = [dominio(n, g) for g, nomes in CFG["dominios"].items() for n in nomes]
    saida = {"gerado": AGORA.isoformat(timespec="minutes"), "desde": DESDE.isoformat(timespec="minutes"),
             "sites": sites, "repos": repos, "dominios": dominios}

    # Resumo legível no log (para quem abrir o Actions)
    for s in sites:
        print(("ok   " if s.get("no_ar") else "ERRO ") + f"{s['dominio']} {s.get('segundos', '-')}s {s.get('erro') or ''}"
              + (f" atualizado {s['atualizado']}" if s.get("atualizado") else ""))
    for nome, r in repos.items():
        falhas = sum(w["falhas"] for w in r["robos"].values())
        print(f"repo {nome}: {len(r['commits'])} commits na semana, {falhas} falhas de robô {r['erro'] or ''}")
    for d in dominios:
        print(f"dominio {d['dominio']} [{d['grupo']}] expira {d.get('expira')} pendente={d.get('pagamento_pendente')} {d.get('situacao') or ''}")

    bruto = base64.b64encode(gzip.compress(json.dumps(saida, ensure_ascii=False).encode("utf-8"))).decode()
    partes = [bruto[i:i + 3000] for i in range(0, len(bruto), 3000)]
    for i, p in enumerate(partes, 1):
        print(f"RELATORIO_PARTE {i}/{len(partes)} {p}")


if __name__ == "__main__":
    main()
