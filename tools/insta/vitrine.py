"""Vitrine dos bolões abertos (stories 1080x1920) a partir do dados.json do site.

Uso:  python3 vitrine.py dados.json pasta_saida [regulares|virada]
- regulares (padrão): bolões de "boloes" com cota on-line e venda ainda aberta
  (sorteio − 15 min no futuro). 3 por story. Sem bolão aberto: não gera nada.
- virada: bolões de "virada.boloes" com cota. 4 por story.
Saída: vitrine_1.jpg, vitrine_2.jpg ... e imprime o que entrou em cada uma.
Regras: nunca mostrar dezenas nem quantas cotas restam; mostrar formato,
total de cotas e valor da cota. Botão só lotoavenida.com.br.
"""
import sys, os, json, datetime as dt, html as H
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from gerar import foto  # noqa: E402

e = H.escape
NOME = {'mega': 'Mega-Sena', 'quina': 'Quina', 'loteca': 'Loteca', 'milionaria': '+Milionária',
        'dupla': 'Dupla Sena', 'timemania': 'Timemania', 'lotofacil': 'Lotofácil',
        'lotomania': 'Lotomania', 'diadesorte': 'Dia de Sorte', 'supersete': 'Super Sete', 'federal': 'Federal'}
COR = {'mega': '#178A47', 'quina': '#6A3FB5', 'loteca': '#C8102E', 'milionaria': '#2B56C6',
       'dupla': '#C52F3A', 'timemania': '#2E8B57', 'lotofacil': '#A8237A', 'lotomania': '#E4712E',
       'diadesorte': '#C69200', 'supersete': '#79A72A', 'federal': '#104B9B'}
DIAS = ['segunda', 'terça', 'quarta', 'quinta', 'sexta', 'sábado', 'domingo']
TZ = dt.timezone(dt.timedelta(hours=-3))
LOGO = ('<svg viewBox="0 0 100 100" width="118" height="118"><circle cx="50" cy="50" r="48" fill="#fff" stroke="#0c2361" stroke-width="3"/>'
        '<g transform="rotate(-20 50 50)"><ellipse cx="50" cy="29" rx="12" ry="20" fill="#163a8f"/><ellipse cx="50" cy="71" rx="12" ry="20" fill="#163a8f"/>'
        '<ellipse cx="29" cy="50" rx="20" ry="12" fill="#ec7a3c"/><ellipse cx="71" cy="50" rx="20" ry="12" fill="#ec7a3c"/></g><circle cx="50" cy="50" r="7" fill="#fff"/></svg>')

CSS = '''*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1920px;overflow:hidden;font-family:Inter;position:relative;background:#FFF7EA;color:#0c2361}
.D{font-family:'Inter Display';font-weight:900}
.brand{position:absolute;top:150px;left:0;right:0;display:flex;justify-content:center;align-items:center;gap:20px}
.b1,.b2{font-size:52px;line-height:1.02}.b2{color:#ec7a3c}
.main{position:absolute;left:60px;right:60px;top:320px;bottom:360px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.tag{display:inline-block;background:#ec7a3c;color:#fff;border-radius:999px;padding:14px 38px;font-size:44px;font-weight:800;letter-spacing:4px}
.card{width:100%;background:#fff;border-radius:36px;box-shadow:0 8px 0 rgba(12,35,97,.12);margin-top:20px;overflow:hidden;text-align:left}
.ch{color:#fff;font-family:'Inter Display';font-weight:900;font-size:40px;padding:14px 32px}
.cb{padding:18px 32px 22px}
.pr{font-family:'Inter Display';font-weight:900;font-size:58px;line-height:1.05}
.ln{font-size:34px;font-weight:600;margin-top:6px}
.ft{display:flex;justify-content:space-between;align-items:flex-end;margin-top:12px;gap:16px}
.ft .f{font-size:34px;font-weight:600}
.ft .v{text-align:right}.ft .v small{display:block;font-size:26px;font-weight:800;letter-spacing:3px;color:#ec7a3c}
.ft .v b{font-family:'Inter Display';font-weight:900;font-size:60px;color:#ec7a3c;white-space:nowrap}
.cta{position:absolute;left:0;right:0;bottom:200px;text-align:center}
.cta span{display:inline-block;background:#ec7a3c;color:#fff;border-radius:34px;padding:28px 56px;font-size:64px;font-family:'Inter Display';font-weight:900;box-shadow:0 10px 0 rgba(0,0,0,.2)}
.foot{position:absolute;left:0;right:0;bottom:80px;text-align:center;font-size:34px;font-weight:700;opacity:.85}
'''


def pagina(corpo):
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>'
            f'<div class="brand">{LOGO}<div class="D"><div class="b1">LOTÉRICA</div><div class="b2">DA AVENIDA</div></div></div>'
            f'<div class="main">{corpo}</div><div class="cta"><span>lotoavenida.com.br</span></div>'
            '<div class="foot">Av. 6 de Agosto, 14 · Pirassununga/SP · +18</div></body></html>')


def quando_txt(iso, agora):
    q = dt.datetime.fromisoformat(iso)
    dia = 'hoje' if q.date() == agora.date() else ('amanhã' if q.date() == agora.date() + dt.timedelta(days=1)
                                                   else f'{DIAS[q.weekday()]}, {q:%d/%m}')
    return f'{dia}, às {q.hour}h' + (f'{q.minute:02d}' if q.minute else '')


def regulares(D, agora):
    ab = []
    for b in D.get('boloes', []):
        if b.get('restam', 0) <= 0:
            continue
        if dt.datetime.fromisoformat(b['quando']) - dt.timedelta(minutes=15) <= agora:
            continue
        ab.append(b)
    ab.sort(key=lambda b: (b['quando'], b['lot']))
    pags = []
    for i in range(0, len(ab), 3):
        cards = ''
        for b in ab[i:i + 3]:
            cor = COR.get(b['lot'], '#163a8f')
            cards += (f'<div class="card"><div class="ch" style="background:{cor}">{e(NOME.get(b["lot"], b["lot"]))} · CONCURSO {e(str(b["concurso"]))}</div>'
                      f'<div class="cb"><div class="pr">{e(b.get("premio", ""))}</div>'
                      f'<div class="ln">{"Apostas até" if b["lot"] == "loteca" else "Sorteio"} {e(quando_txt(b["quando"], agora))}</div>'
                      f'<div class="ft"><div class="f">{e(b["formato"])}<br>{b["cotas"]} cotas</div>'
                      f'<div class="v"><small>COTA</small><b>{e(b["valor"])}</b></div></div></div></div>')
        corpo = '<div class="tag">BOLÕES ABERTOS</div><div class="D" style="font-size:70px;line-height:1.05;margin-top:16px">Compre sua cota <span style="color:#ec7a3c">on-line</span></div>' + cards
        pags.append((corpo, [b.get('id') for b in ab[i:i + 3]]))
    return pags


def virada(D):
    num = lambda v: float(v.replace('R$', '').replace('.', '').replace(',', '.').strip())
    ab = sorted([b for b in D.get('virada', {}).get('boloes', []) if b.get('restam', 0) > 0], key=lambda b: num(b['valor']))
    premio = D.get('virada', {}).get('premio', 'R$ 1 bilhão')
    pags = []
    for i in range(0, len(ab), 4):
        cards = ''
        for b in ab[i:i + 4]:
            nome = b['nome'].replace('Bolão ', '').split(' · ')[0]
            cards += (f'<div class="card"><div class="ch" style="background:#163a8f">{e(nome)}</div><div class="cb" style="padding-top:12px">'
                      f'<div class="ft" style="margin-top:0"><div class="f">{e(b["formato"])}<br>{b["cotas"]} cotas</div>'
                      f'<div class="v"><small>COTA</small><b>{e(b["valor"])}</b></div></div></div></div>')
        corpo = (f'<div class="tag">BOLÕES DA VIRADA</div><div class="D" style="font-size:80px;line-height:1.05;margin-top:20px">'
                 f'Prêmio de <span style="color:#ec7a3c;white-space:nowrap">{e(premio)}</span></div>' + cards)
        pags.append((corpo, [b.get('id') for b in ab[i:i + 4]]))
    return pags


if __name__ == '__main__':
    dados, saida = sys.argv[1], sys.argv[2]
    modo = sys.argv[3] if len(sys.argv) > 3 else 'regulares'
    os.makedirs(saida, exist_ok=True)
    D = json.load(open(dados, encoding='utf-8'))
    agora = dt.datetime.now(TZ)
    pags = virada(D) if modo == 'virada' else regulares(D, agora)
    if not pags:
        print('Nenhum bolão aberto para a vitrine.')
    for n, (corpo, ids) in enumerate(pags, 1):
        hp = os.path.abspath(os.path.join(saida, f'_vitrine_{n}.html'))
        open(hp, 'w', encoding='utf-8').write(pagina(corpo))
        png = os.path.abspath(os.path.join(saida, f'_vitrine_{n}.png'))
        foto(hp, png, 1080, 1920)
        from PIL import Image
        Image.open(png).convert('RGB').save(os.path.join(saida, f'vitrine_{n}.jpg'), quality=92)
        os.remove(png); os.remove(hp)
        print(f'vitrine_{n}.jpg', ids)
