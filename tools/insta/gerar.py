"""Gera o story e o post de feed do dia da Lotérica da Avenida.

Uso:  python3 gerar.py dia.json pasta_saida
Saída: story.jpg (1080x1920) e feed.jpg (1080x1350, 4:5) na pasta_saida.

dia.json (exemplo em exemplo.json):
{
  "data": "SEXTA · 11/12",
  "story": {
    "titulo1": "Acumulou", "titulo2": "de novo!",
    "jogo": "milionaria",                 # define cor e personagem
    "rotulo": "+MILIONÁRIA · PRÊMIO ESTIMADO",
    "valor": "R$ 124", "unidade": "MILHÕES",
    "linha": "Concurso 415 · hoje às 21h",
    "selo": "10 faixas de premiação",     # opcional
    "cartao": {"jogo": "mega", "rotulo": "DOMINGO · MEGA-SENA", "valor": "R$ 12 milhões", "linha": "Concurso 3098 · 11h"}  # opcional
  },
  "feed": {
    "chamada": "Acumulada",
    "titulo1": "Hoje tem", "titulo2": "+Milionária!",
    "jogo": "milionaria",
    "valor": "R$ 124", "unidade": "MILHÕES",
    "linha": "Concurso 415 · hoje às 21h",
    "outros": [["Quina", "R$ 7 mi"], ["Lotofácil", "R$ 6 mi"], ["Dupla Sena", "R$ 19,5 mi"]]  # opcional, até 3
  }
}
Jogos: mega, milionaria, quina, lotofacil, dupla, lotomania, timemania, diadesorte, supersete, federal.
"""
import sys, os, json, subprocess, html as H
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from personagens import *   # noqa: E402  (P, bust, SK)
from PIL import Image        # noqa: E402

COR = {k: c for k, _, c, *_ in P}
GENTE = {k: b for k, _, _, _, _, b, *_ in P}
ESCURO = {'mega': '#0c5a2e', 'milionaria': '#163a8f', 'quina': '#45237f', 'lotofacil': '#6e1450',
          'dupla': '#8a1d26', 'lotomania': '#b2511a', 'timemania': '#1c5e39', 'diadesorte': '#8c6700',
          'supersete': '#55781a', 'federal': '#0a3268'}
SITE = 'lotoavenida.com.br'
e = H.escape


def foto(html_path, png, w, h):
    chrome = next((c for c in ('google-chrome', 'chromium', 'chromium-browser')
                   if subprocess.run(['which', c], capture_output=True).returncode == 0), None)
    if chrome:
        subprocess.run([chrome, '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars',
                        '--force-device-scale-factor=1', f'--window-size={w},{h}',
                        '--screenshot=' + png, 'file://' + html_path], capture_output=True)
    else:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch(args=['--no-sandbox'])
            pg = b.new_page(viewport={'width': w, 'height': h})
            pg.goto('file://' + html_path); pg.wait_for_timeout(500); pg.screenshot(path=png); b.close()


def story(d, data, out):
    src = open(os.path.join(AQUI, '_story_base.py'), encoding='utf-8').read()
    src = src.replace("sys.path.insert(0,'/home/claude/gente')", f"sys.path.insert(0,{AQUI!r})")
    src = src.replace('Jogue aqui até 17h30!', SITE)
    ns = {}
    exec(src, ns)
    j = d['jogo']
    body = (f'<div class="eb">{e(data)}</div><div class="h">{e(d["titulo1"])}<br><em>{e(d["titulo2"])}</em></div>'
            f'<div class="big"><div class="k">{e(d["rotulo"])}</div><div class="val">{e(d["valor"])} <small>{e(d["unidade"])}</small></div>'
            f'<div class="x">{e(d["linha"])}</div></div>')
    if d.get('selo'):
        body += f'<div class="pill">{e(d["selo"])}</div>'
    extra = ''
    c = d.get('cartao')
    if c:
        extra = (f'<div class="card" style="background:{COR[c["jogo"]]};top:1330px;width:600px"><div class="k">{e(c["rotulo"])}</div>'
                 f'<div class="x">{e(c["valor"])}</div><div class="s">{e(c["linha"])}</div></div>')
    cwd = os.getcwd(); os.chdir(out)
    try:
        ns['story']('story', COR[j], ESCURO[j], body, GENTE[j], extra)
    finally:
        os.chdir(cwd)
    return os.path.join(out, 'story.png')


def feed(d, data, out):
    h = open(os.path.join(AQUI, '_feed_base.html'), encoding='utf-8').read()
    a = h.index('<div class="tag">'); b = h.index('<div class="cta">')
    j = d['jogo']
    corpo = (f'<div class="tag">{e(data)}</div></div><div class="main"><div class="eb">{e(d.get("chamada", ""))}</div>'
             f'<div class="h" style="font-size:104px">{e(d["titulo1"])}<br><em>{e(d["titulo2"])}</em></div>'
             f'<div class="big" style="margin-top:28px;padding:26px 40px;background:{COR[j]}"><div class="k">PRÊMIO ESTIMADO</div>'
             f'<div class="v" style="font-size:136px">{e(d["valor"])} <small>{e(d["unidade"])}</small></div><div class="x">{e(d["linha"])}</div></div>')
    if d.get('outros'):
        cells = ''.join(f'<div>{e(n)}<b>{e(v)}</b></div>' for n, v in d['outros'][:3])
        corpo += ('<div class="split" style="margin-top:20px;gap:16px"><style>.split div{padding:14px 8px!important;font-size:32px!important}'
                  '.split b{font-size:46px!important;white-space:nowrap}</style>' + cells + '</div>')
    corpo += '</div>'
    h = h[:a] + corpo + h[b:]
    h = h.replace('--ac:#2b56c6', f'--ac:{COR[j]}').replace('Jogue aqui até 17h30!', SITE)
    h = h.replace('<div class="cta">', '<div class="cta" style="background:#ec7a3c">')
    # 4:5 (1080x1350): formato que o Instagram mostra inteiro no feed, sem cortar
    h = h.replace('height:1440px', 'height:1350px').replace('font-size:104px', 'font-size:96px')
    p = os.path.join(out, 'feed.html'); open(p, 'w', encoding='utf-8').write(h)
    png = os.path.join(out, 'feed.png'); foto(p, png, 1080, 1350)
    return png


if __name__ == '__main__':
    dia = json.load(open(sys.argv[1], encoding='utf-8'))
    out = os.path.abspath(sys.argv[2]); os.makedirs(out, exist_ok=True)
    for nome, fn in (('story', story), ('feed', feed)):
        if nome in dia:
            png = fn(dia[nome], dia['data'], out)
            Image.open(png).convert('RGB').save(os.path.join(out, nome + '.jpg'), quality=92)
            print('ok', os.path.join(out, nome + '.jpg'))
