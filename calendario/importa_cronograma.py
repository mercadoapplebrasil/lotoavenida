#!/usr/bin/env python3
"""Lê o PDF mensal "Cronograma de sorteio e apuração" da Caixa e atualiza calendario/loterias.json.
Uso: python3 calendario/importa_cronograma.py cronograma.pdf   (precisa do pdftotext)
Confere a sequência de cada loteria e os dias da semana; se algo não fechar, para sem gravar.
A Loteca não entra por aqui: o prazo vem do robô e as apurações ficam em loteca.json. Depois, rodar gera.py."""
import json, re, subprocess, sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

COLUNAS = {"LOTECA": None, "LOTOFÁCIL": "Lotofácil", "FEDERAL": "Federal", "LOTOMANIA": "Lotomania", "QUINA": "Quina",
           "DUPLA SENA": "Dupla Sena", "TIMEMANIA": "Timemania", "MEGA-SENA": "Mega-Sena", "DIA DE SORTE": "Dia de Sorte",
           "SUPER SETE": "Super Sete", "+ MILIONÁRIA": "+Milionária"}
# dias de sorteio pela tabela do rodapé do cronograma (segunda = 0)
DIAS = {"Lotofácil": {0, 1, 2, 3, 4, 6}, "Quina": {0, 1, 2, 3, 4, 6}, "Federal": {2, 6}, "Lotomania": {0, 2, 4}, "Dupla Sena": {0, 2, 4},
        "Timemania": {1, 3, 6}, "Mega-Sena": {1, 3, 6}, "Dia de Sorte": {0, 1, 2, 3, 4, 6}, "Super Sete": {0, 2, 4}, "+Milionária": {2, 4}}


def le(pdf):
    """Lê as palavras com a posição na página: cada número vai para a coluna mais próxima do título."""
    x = subprocess.run(["pdftotext", "-bbox", pdf, "-"], check=True, capture_output=True, text=True).stdout
    linhas = {}
    for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', x):
        x0, y0, x1, y1 = map(float, m.groups()[:4])
        linhas.setdefault(round((y0 + y1) / 2), []).append((x0, x1, m[5]))
    ys = sorted(linhas)
    perto = lambda y: sorted(w for k in ys if abs(k - y) <= 3 for w in linhas[k])
    cab = next(perto(y) for y in ys if {"LOTECA", "LOTOFÁCIL"} <= {w[2] for w in perto(y)})
    centro = {}
    for titulo, nome in COLUNAS.items():
        partes = titulo.split()
        i = next(i for i in range(len(cab)) if [w[2] for w in cab[i:i + len(partes)]] == partes)
        centro[nome] = (cab[i][0] + cab[i + len(partes) - 1][1]) / 2
    achados = []
    for y in ys:
        for w in linhas[y]:
            if w[0] > centro[None] or not re.fullmatch(r"\d\d/\d\d/\d{4}", w[2]):
                continue
            dia, jogos = datetime.strptime(w[2], "%d/%m/%Y").date(), {}
            for x0, x1, t in perto(y):
                m = re.fullmatch(r"(\d{3,5})(-\d)?(\(\d\))?", t)
                if not m:
                    continue
                meio = (x0 + x1) / 2
                col = min(centro, key=lambda n: abs(centro[n] - meio))
                if abs(centro[col] - meio) > 25:
                    continue
                if col in jogos:
                    raise ValueError(f"{dia}: dois números na coluna {col}")
                jogos[col] = int(m[1])
            jogos.pop(None, None)
            if jogos:
                achados.append((dia, jogos))
    return sorted(achados, key=lambda a: a[0])


def confere(achados):
    ultimo = {}
    for dia, jogos in achados:
        virada = (dia.month, dia.day) == (1, 1) and set(jogos) == {"Mega-Sena"}
        esperado = {n for n, ds in DIAS.items() if dia.weekday() in ds}
        if not virada and set(jogos) != esperado:
            print(f"ATENÇÃO {dia}: fora do padrão da semana, conferir no PDF: {sorted(set(jogos) ^ esperado)}")
        for n, c in jogos.items():
            if n in ultimo and c != ultimo[n] + 1:
                raise ValueError(f"{dia}: {n} pulou de {ultimo[n]} para {c}")
            ultimo[n] = c
    if len(ultimo) != len(DIAS):
        raise ValueError(f"faltou loteria: {set(DIAS) - set(ultimo)}")


def main():
    texto = subprocess.run(["pdftotext", "-layout", sys.argv[1], "-"], check=True, capture_output=True, text=True).stdout
    achados = le(sys.argv[1])
    confere(achados)
    emissao = re.findall(r"^\s*(\d\d/\d\d/\d{4})\s*$", texto, re.M)[-1]
    novos = []
    for dia, jogos in achados:
        geral = "11:00" if dia.weekday() == 6 or (dia.month, dia.day) == (1, 1) else "21:00"
        if dia.weekday() == 2 and "Federal" in jogos:  # quarta: Federal às 20h, o resto às 21h
            novos.append({"quando": f"{dia}T20:00", "jogos": {"Federal": jogos.pop("Federal")}})
        novos.append({"quando": f"{dia}T{geral}", "jogos": jogos})
    arq = Path(__file__).resolve().parent / "loterias.json"
    velhos = json.loads(arq.read_text("utf-8"))["sorteios"] if arq.exists() else []
    meses = {n["quando"][:7] for n in novos}
    todos = sorted([v for v in velhos if v["quando"][:7] not in meses] + novos, key=lambda s: s["quando"])
    agora = datetime.now(timezone(timedelta(hours=-3))).strftime("%Y-%m-%dT%H:%M")
    linhas = ",\n".join("    " + json.dumps(s, ensure_ascii=False) for s in todos)
    arq.write_text(f'{{\n  "fonte": "Cronograma da Caixa emitido em {emissao}, sujeito a alterações",\n  "atualizado": "{agora}",\n  "sorteios": [\n{linhas}\n  ]\n}}\n', "utf-8")
    print(f"OK: {len(novos)} horários de sorteio lidos, {len(todos)} no arquivo")


if __name__ == "__main__":
    main()
