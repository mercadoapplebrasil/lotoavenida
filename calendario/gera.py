#!/usr/bin/env python3
"""Gera loteca.ics (calendário da Loteca para assinar) a partir de calendario/loteca.json.
Com --busca, antes traz do bolaoloteca.com.br o limite de apostas do concurso novo.
Confere tudo antes de gravar; se algo não fechar, para com erro e não muda nada. Ver LEIA.md."""
import json, re, sys, urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

AQUI = Path(__file__).resolve().parent
BRT = timezone(timedelta(hours=-3))
ORIGEM = "https://bolaoloteca.com.br/dados.json"
ANTES = timedelta(minutes=15)  # a compra do bolão fecha 15 min antes do limite da Caixa


def hora(t):
    return f"{t.hour}h{t.minute:02d}" if t.minute else f"{t.hour}h"


def do_site(j):
    """{concurso: limite} do que o bolaoloteca já confirmou."""
    achados = {}
    if j.get("fechamento"):
        achados[j["concurso"]] = datetime.fromisoformat(j["fechamento"]).astimezone(BRT) + ANTES
    p = j.get("proximo") or {}
    m = re.fullmatch(r"(\d{1,2})h(\d{2})?", p.get("hora") or "")
    if p.get("confirmado") is True and p.get("previsao") and m:
        achados[p["concurso"]] = datetime.fromisoformat(p["previsao"]).replace(hour=int(m[1]), minute=int(m[2] or 0), tzinfo=BRT)
    return achados


def junta(d, achados, agora):
    """Põe os limites que ainda não passaram. Devolve True se algo mudou."""
    atuais, mudou = {c["concurso"]: c for c in d["concursos"]}, False
    for n, lim in achados.items():
        if type(n) is not int or not agora < lim < agora + timedelta(days=45):
            continue
        txt = lim.strftime("%Y-%m-%dT%H:%M")
        if atuais.get(n, {}).get("limite") != txt:
            atuais[n], mudou = {"concurso": n, "limite": txt}, True
    if mudou:
        d["concursos"] = [atuais[n] for n in sorted(atuais)]
        d["atualizado"] = agora.strftime("%Y-%m-%dT%H:%M")
    return mudou


def confere(d):
    datetime.fromisoformat(d["atualizado"])
    if not d["concursos"]:
        raise ValueError("lista de concursos vazia")
    ns = [c["concurso"] for c in d["concursos"]]
    ls = [datetime.fromisoformat(c["limite"]) for c in d["concursos"]]
    if ns != sorted(set(ns)) or ls != sorted(set(ls)):
        raise ValueError(f"concursos repetidos ou fora de ordem: {ns}")
    if any(not 8 <= x.hour <= 23 for x in ls):
        raise ValueError("horário de limite estranho")
    if len(set(d["apuracoes"])) != len(d["apuracoes"]):
        raise ValueError("apuração repetida")


def esc(t):
    return t.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def dobra(linha):
    """Linha de no máximo 75 bytes, como pede o formato, sem cortar letra acentuada."""
    partes, atual, tam = [], "", 0
    for c in linha:
        n = len(c.encode())
        if tam + n > 74:
            partes.append(atual)
            atual, tam = " ", 1
        atual, tam = atual + c, tam + n
    return "\r\n".join(partes + [atual])


def utc(dt):
    return dt.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def ics(d):
    selo = utc(datetime.fromisoformat(d["atualizado"]).replace(tzinfo=BRT))
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Loterica da Avenida//Loteca//PT-BR", "CALSCALE:GREGORIAN",
         "METHOD:PUBLISH", "NAME:Loteca", "X-WR-CALNAME:Loteca", "X-WR-TIMEZONE:America/Sao_Paulo",
         "X-WR-CALDESC:" + esc("Prazos da Loteca, por Lotérica da Avenida, Pirassununga/SP. Proibido para menores de 18 anos."),
         "REFRESH-INTERVAL;VALUE=DURATION:PT12H", "X-PUBLISHED-TTL:PT12H"]

    def evento(uid, datas, nome, texto, url):
        L.extend(["BEGIN:VEVENT", f"UID:{uid}@lotoavenida.com.br", f"DTSTAMP:{selo}", f"LAST-MODIFIED:{selo}", *datas,
                  "SUMMARY:" + esc(nome), "DESCRIPTION:" + esc(texto), "URL:" + url, "TRANSP:TRANSPARENT", "END:VEVENT"])

    for c in d["concursos"]:
        lim = datetime.fromisoformat(c["limite"]).replace(tzinfo=BRT)
        fim = lim - ANTES
        texto = (f"A compra do bolão da Lotérica da Avenida vai até {hora(fim)}. A Caixa encerra as apostas às {hora(lim)}. "
                 "Horários de Brasília, sujeitos a mudança pela Caixa.\n"
                 + ("No balcão, a lotérica atende no sábado das 8h às 12h.\n" if lim.weekday() == 5 else "")
                 + "Veja o bolão: https://bolaoloteca.com.br/\nProibido para menores de 18 anos.")
        evento(f"loteca-{c['concurso']}", [f"DTSTART:{utc(fim)}", f"DTEND:{utc(lim)}"],
               f"Loteca {c['concurso']}: bolão até {hora(fim)}, apostas até {hora(lim)}", texto, "https://bolaoloteca.com.br/")
    for x in d["apuracoes"]:
        dia = date.fromisoformat(x)
        evento(f"loteca-apuracao-{x}", [f"DTSTART;VALUE=DATE:{dia:%Y%m%d}", f"DTEND;VALUE=DATE:{dia + timedelta(days=1):%Y%m%d}"],
               "Loteca: apuração prevista",
               "Dia previsto no cronograma da Caixa, sujeito a alterações. O número do concurso e o prazo para apostar entram aqui quando forem confirmados.\n"
               "Proibido para menores de 18 anos.", "https://lotoavenida.com.br/")
    return "\r\n".join(map(dobra, L + ["END:VCALENDAR"])) + "\r\n"


def main():
    arq = AQUI / "loteca.json"
    d = json.loads(arq.read_text("utf-8"))
    mudou = False
    if "--busca" in sys.argv:
        pedido = urllib.request.Request(ORIGEM, headers={"User-Agent": "calendario-loteca"})
        with urllib.request.urlopen(pedido, timeout=30) as r:
            mudou = junta(d, do_site(json.load(r)), datetime.now(BRT))
    confere(d)
    cal = ics(d)
    if mudou:
        linhas = ",\n".join("    " + json.dumps(c) for c in d["concursos"])
        arq.write_text('{\n  "atualizado": %s,\n  "concursos": [\n%s\n  ],\n  "apuracoes": %s\n}\n'
                       % (json.dumps(d["atualizado"]), linhas, json.dumps(d["apuracoes"])), "utf-8")
    (AQUI.parent / "loteca.ics").write_bytes(cal.encode())
    print(f"OK: {len(d['concursos'])} concursos e {len(d['apuracoes'])} apurações no loteca.ics" + (" (mudou)" if mudou else ""))


if __name__ == "__main__":
    main()
