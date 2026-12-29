#!/usr/bin/env python3
"""Gera os calendários para assinar: loteca.ics (só Loteca, de loteca.json) e loterias.ics
(todas as loterias, de loterias.json e loteca.json). Com --busca, antes traz do bolaoloteca.com.br o limite de apostas do concurso novo.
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


def ics(nome, descricao, eventos):
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:-//Loterica da Avenida//{nome}//PT-BR", "CALSCALE:GREGORIAN",
         "METHOD:PUBLISH", "NAME:" + esc(nome), "X-WR-CALNAME:" + esc(nome), "X-WR-TIMEZONE:America/Sao_Paulo",
         "X-WR-CALDESC:" + esc(descricao + " Proibido para menores de 18 anos."),
         "REFRESH-INTERVAL;VALUE=DURATION:PT12H", "X-PUBLISHED-TTL:PT12H"]
    for e in eventos:
        L += e
    return "\r\n".join(map(dobra, L + ["END:VCALENDAR"])) + "\r\n"


def evento(selo, uid, datas, nome, texto, url):
    return ["BEGIN:VEVENT", f"UID:{uid}@lotoavenida.com.br", f"DTSTAMP:{selo}", f"LAST-MODIFIED:{selo}", *datas,
            "SUMMARY:" + esc(nome), "DESCRIPTION:" + esc(texto + "\nProibido para menores de 18 anos."), "URL:" + url,
            "TRANSP:TRANSPARENT", "END:VEVENT"]


def selo(d):
    return utc(datetime.fromisoformat(d["atualizado"]).replace(tzinfo=BRT))


def da_loteca(d):
    L, sl = [], selo(d)
    for c in d["concursos"]:
        lim = datetime.fromisoformat(c["limite"]).replace(tzinfo=BRT)
        fim = lim - ANTES
        texto = (f"A compra do bolão da Lotérica da Avenida vai até {hora(fim)}. A Caixa encerra as apostas às {hora(lim)}. "
                 "Horários de Brasília, sujeitos a mudança pela Caixa.\n"
                 + ("No balcão, a lotérica atende no sábado das 8h às 12h.\n" if lim.weekday() == 5 else "")
                 + "Veja o bolão: https://bolaoloteca.com.br/")
        L.append(evento(sl, f"loteca-{c['concurso']}", [f"DTSTART:{utc(fim)}", f"DTEND:{utc(lim)}"],
                        f"Loteca {c['concurso']}: bolão até {hora(fim)}, apostas até {hora(lim)}", texto, "https://bolaoloteca.com.br/"))
    for x in d["apuracoes"]:
        dia = date.fromisoformat(x)
        L.append(evento(sl, f"loteca-apuracao-{x}", [f"DTSTART;VALUE=DATE:{dia:%Y%m%d}", f"DTEND;VALUE=DATE:{dia + timedelta(days=1):%Y%m%d}"],
                        "Loteca: apuração prevista",
                        "Dia previsto no cronograma da Caixa, sujeito a alterações. O número do concurso e o prazo para apostar entram aqui quando forem confirmados.",
                        "https://bolaoloteca.com.br/"))
    return L


ORDEM = ["Mega-Sena", "+Milionária", "Quina", "Lotofácil", "Timemania", "Dupla Sena", "Dia de Sorte", "Lotomania", "Super Sete", "Federal"]


def dos_sorteios(d):
    L, vistos = [], set()
    for s in d["sorteios"]:
        q = datetime.fromisoformat(s["quando"]).replace(tzinfo=BRT)
        jogos = sorted(s["jogos"].items(), key=lambda j: ORDEM.index(j[0]))  # loteria desconhecida dá erro
        if s["quando"] in vistos or not jogos or q.hour not in (11, 20, 21):
            raise ValueError(f"sorteio estranho: {s}")
        vistos.add(s["quando"])
        nomes = ["Loteria Federal" if n == "Federal" else n for n, _ in jogos]
        nome = nomes[0] if len(nomes) == 1 else ", ".join(nomes[:-1]) + " e " + nomes[-1]
        lista = "\n".join(f"{n}: {'extração' if n == 'Loteria Federal' else 'concurso'} {c}" for n, (_, c) in zip(nomes, jogos))
        prazo = f"A Caixa encerra as apostas às {hora(q - timedelta(hours=1))}, uma hora antes do sorteio."
        if (q.month, q.day) == (1, 1):
            nome = "Mega da Virada"
            prazo = "Apostas até 22h de 31/12. Bolão pela internet até 9h de 1º de janeiro."
        L.append(evento(selo(d), "sorteio-" + q.strftime("%Y-%m-%d-%H"), [f"DTSTART:{utc(q)}", f"DTEND:{utc(q + timedelta(minutes=30))}"], nome,
                        f"Sorteio às {hora(q)}.\n{lista}\n{prazo} Horários de Brasília, sujeitos a alterações pela Caixa.\n"
                        "Bolões abertos: https://lotoavenida.com.br/boloes/", "https://lotoavenida.com.br/boloes/"))
    return L


def acabando(agora):
    """Erro quando faltam menos de 4 dias de sorteios: o GitHub manda e-mail e alguém importa o cronograma novo."""
    fim = json.loads((AQUI / "loterias.json").read_text("utf-8"))["sorteios"][-1]["quando"]
    if datetime.fromisoformat(fim).replace(tzinfo=BRT) - agora < timedelta(days=4):
        sys.exit(f"ERRO: os sorteios do calendário acabam em {fim[8:10]}/{fim[5:7]}. Falta importar o cronograma novo da Caixa (ver calendario/LEIA.md).")
    print("Cronograma em dia")


def main():
    if "--acabando" in sys.argv:
        return acabando(datetime.now(BRT))
    arq = AQUI / "loteca.json"
    d = json.loads(arq.read_text("utf-8"))
    mudou = False
    if "--busca" in sys.argv:
        pedido = urllib.request.Request(ORIGEM, headers={"User-Agent": "calendario-loteca"})
        with urllib.request.urlopen(pedido, timeout=30) as r:
            mudou = junta(d, do_site(json.load(r)), datetime.now(BRT))
    confere(d)
    todas = json.loads((AQUI / "loterias.json").read_text("utf-8"))
    so_loteca, sorteios = da_loteca(d), dos_sorteios(todas)
    arquivos = {
        "loteca.ics": ics("Bolão Loteca", "Prazos da Loteca, por Lotérica da Avenida, Pirassununga/SP.", so_loteca),
        "loterias.ics": ics("Lotérica da Avenida", "Sorteios de todas as loterias da Caixa, com a Loteca, por Lotérica da Avenida, Pirassununga/SP.", sorteios + so_loteca),
    }
    if mudou:
        linhas = ",\n".join("    " + json.dumps(c) for c in d["concursos"])
        arq.write_text('{\n  "atualizado": %s,\n  "concursos": [\n%s\n  ],\n  "apuracoes": %s\n}\n'
                       % (json.dumps(d["atualizado"]), linhas, json.dumps(d["apuracoes"])), "utf-8")
    for nome, cal in arquivos.items():
        (AQUI.parent / nome).write_bytes(cal.encode())
    print(f"OK: {len(so_loteca)} eventos no loteca.ics e {len(sorteios) + len(so_loteca)} no loterias.ics" + (" (mudou)" if mudou else ""))


if __name__ == "__main__":
    main()
