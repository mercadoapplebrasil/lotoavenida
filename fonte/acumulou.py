#!/usr/bin/env python3
"""Gera /acumulou/index.html ("Acumulou?": quanto paga cada loteria no próximo sorteio, com o bolão da casa em cada uma).

A casca (topo, menu, cartão de notificações, cena da avenida, rodapé, tema, botão de atualizar e painel de notificações)
é copiada do /boloes/, para as duas páginas ficarem iguais. O conteúdo e o script são próprios.
Os valores vêm na hora, no navegador: API da Caixa e o espelho público (loteriascaixa-api), fica o mais novo.
Os bolões vêm do /dados.json (o mesmo da página de bolões).

Uso (na raiz do repositório lotoavenida): python3 fonte/acumulou.py
"""
import os, re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = open(os.path.join(RAIZ, 'boloes', 'index.html'), encoding='utf-8').read()
URL = 'https://lotoavenida.com.br/acumulou/'


def corta(ini, fim, de=0):
    i = B.index(ini, de); j = B.index(fim, i) + len(fim)
    return B[i:j]


def scripts_com(*marcas):
    out = []
    for m in re.finditer(r'<script>(.*?)</script>', B, re.S):
        if any(k in m.group(1)[:200] for k in marcas):
            out.append(m.group(0))
    return out


# ---------- cabeça ----------
head = B[:B.index('</head>')]
head = re.sub(r'<title>.*?</title>', '<title>Acumulou? Quanto paga cada loteria hoje · Lotérica da Avenida</title>', head, count=1)
head = re.sub(r'<meta name="description" content="[^"]*">',
              '<meta name="description" content="Mega-Sena, +Milionária, Lotofácil, Quina e todas as loterias da Caixa: o prêmio estimado do próximo sorteio, quem acumulou e o bolão da Lotérica da Avenida em cada uma.">', head, count=1)
head = head.replace('https://lotoavenida.com.br/boloes/', URL)
head = head.replace('<meta name="apple-mobile-web-app-title" content="Loterias 24h">', '<meta name="apple-mobile-web-app-title" content="Lotérica Avenida">')
head = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="Acumulou? Quanto paga cada loteria hoje">', head, count=1)
head = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="O prêmio de cada loteria da Caixa no próximo sorteio e o bolão da Lotérica da Avenida em cada uma.">', head, count=1)
head = re.sub(r'<script type="application/ld\+json">.*?</script>',
              '<script type="application/ld+json">{"@context":"https://schema.org","@type":"WebPage","name":"Acumulou? Quanto paga cada loteria hoje","url":"%s","inLanguage":"pt-BR","isPartOf":{"@type":"WebSite","name":"Lotérica da Avenida","url":"https://lotoavenida.com.br/"}}</script>' % URL, head, count=1, flags=re.S)

CSS = r'''<style>
/* Acumulou? */
.ac-filtros{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 16px}
.ac-filtros button{min-height:44px;padding:0 16px;border-radius:99px;border:1.5px solid var(--borda);background:#fff;color:var(--verde3);font:inherit;font-weight:700;font-size:16px;cursor:pointer}
.ac-filtros button[aria-pressed="true"]{background:var(--verde);border-color:var(--verde);color:#fff}
.ac-lista{display:grid;grid-template-columns:minmax(0,1fr);gap:14px}
@media(min-width:720px){.ac-lista{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(min-width:1060px){.ac-lista{grid-template-columns:repeat(3,minmax(0,1fr))}}
.ac{position:relative;background:#fff;border:1px solid var(--linha);border-radius:18px;padding:16px 16px 14px;display:flex;flex-direction:column;gap:6px;overflow:hidden}
.ac::before{content:"";position:absolute;left:0;top:0;right:0;height:6px;background:var(--c)}
.ac-top{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-top:4px}
.ac-nome{font-size:19px;font-weight:800;color:var(--verde3)}
.ac-pt{width:12px;height:12px;border-radius:50%;background:var(--c);flex:none}
.ac-tag{font-size:13px;font-weight:800;letter-spacing:.04em;text-transform:uppercase;padding:3px 9px;border-radius:99px}
.ac-tag.acum{background:#FDE7D6;color:#9A3412}
.ac-tag.hoje{background:#EAF0FB;color:#163A8F}
.ac-valor{margin:2px 0 0;font-size:clamp(30px,8vw,38px);font-weight:900;line-height:1.1;color:var(--verde3);font-variant-numeric:tabular-nums}
.ac-valor.esp{font-size:20px;font-weight:700;color:var(--cinza)}
.ac-quando{margin:0;font-size:16px;color:var(--cinza)}
.ac-ult{margin:0;font-size:14px;color:var(--cinza)}
.ac-ult b{font-variant-numeric:tabular-nums;color:var(--verde3)}
.ac-bolao{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:6px;padding:10px 12px;border-radius:12px;background:var(--claro);color:var(--verde3);text-decoration:none;font-weight:700;font-size:15px;min-height:48px}
.ac-bolao span{font-weight:600;font-size:14px;display:block;color:var(--cinza)}
.ac-bolao i{font-style:normal;font-size:20px;flex:none}
.ac-sh{align-self:flex-start;margin-top:4px;display:inline-flex;align-items:center;gap:6px;min-height:40px;padding:0 12px;border-radius:99px;border:1.5px solid var(--borda);background:none;color:var(--verde3);font:inherit;font-weight:700;font-size:14px;cursor:pointer}
.ac-sh svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.ac-atz{margin:10px 0 0;font-size:15px;color:var(--cinza)}
.ac-nota{margin:16px 0 0;font-size:14px;color:var(--cinza);max-width:70ch}
.ac-vazio{padding:18px;border:1px dashed var(--borda);border-radius:16px;color:var(--cinza)}
.ac-esq{background:var(--claro);border-radius:18px;height:170px;animation:acPisca 1.2s ease-in-out infinite}
@keyframes acPisca{50%{opacity:.55}}
@media(prefers-reduced-motion:reduce){.ac-esq{animation:none}}
.ac-casa{margin-top:18px;display:flex;flex-wrap:wrap;gap:10px}
html[data-tema="escuro"] .ac,html[data-tema="escuro"] .ac-filtros button{background:#17203A;border-color:#2B3757;color:#E8ECF5}
html[data-tema="escuro"] .ac-filtros button[aria-pressed="true"]{background:#3D63D1;border-color:#3D63D1;color:#fff}
html[data-tema="escuro"] .ac-nome,html[data-tema="escuro"] .ac-valor,html[data-tema="escuro"] .ac-ult b{color:#E8ECF5}
html[data-tema="escuro"] .ac-quando,html[data-tema="escuro"] .ac-ult,html[data-tema="escuro"] .ac-valor.esp,html[data-tema="escuro"] .ac-atz,html[data-tema="escuro"] .ac-nota,html[data-tema="escuro"] .ac-bolao span,html[data-tema="escuro"] .ac-vazio{color:#A9B4CC}
html[data-tema="escuro"] .ac-bolao{background:#1D2A4D;color:#E8ECF5}
html[data-tema="escuro"] .ac-tag.acum{background:#3A2416;color:#FFB37A}
html[data-tema="escuro"] .ac-tag.hoje{background:#1D2A4D;color:#A9C0FF}
html[data-tema="escuro"] .ac-sh{border-color:#2B3757;color:#E8ECF5}
html[data-tema="escuro"] .ac-esq{background:#1D2A4D}
</style>
'''
head += CSS

# ---------- corpo ----------
topo = corta('<header class="topo">', '</header>')
topo = re.sub(r'<nav class="menu" id="menu" aria-label="Menu">.*?</nav>',
              '<nav class="menu" id="menu" aria-label="Menu">\n      <a href="/">A lotérica</a>\n      <a href="/boloes/">Bolões abertos</a>\n      <a href="#loterias">Acumulou?</a>\n      <a href="https://bolaoloteca.com.br" target="_blank" rel="noopener">Bolão Loteca ↗</a>\n    </nav>', topo, count=1, flags=re.S)
ntf = corta('<section id="ntf" hidden aria-label="Notificações">', '</section>')
i = B.index('</main>') + len('</main>'); cena = B[i:B.index('<footer>')]
rodape = corta('<footer>', '</footer>').replace('<a href="/">Página da lotérica</a>', '<a href="/">Página da lotérica</a> · <a href="/boloes/">Bolões</a>')

MAIN = '''<main id="conteudo">
<div class="hero" id="topo">
  <div class="w">
    <h1>Acumulou? <small>Quanto paga cada loteria no próximo sorteio</small></h1>
    <p class="lema">Todas as loterias da Caixa num lugar só, com o bolão da Avenida em cada uma.</p>
    <p class="ac-atz" id="acAtz" aria-live="polite">Buscando os valores na Caixa…</p>
  </div>
</div>

<section class="w sec" id="loterias" aria-labelledby="acT">
  <h2 id="acT">Próximos sorteios</h2>
  <div class="ac-filtros" role="group" aria-label="Mostrar">
    <button type="button" data-f="todas" aria-pressed="true">Todas</button>
    <button type="button" data-f="acum" aria-pressed="false">Acumuladas</button>
    <button type="button" data-f="hoje" aria-pressed="false">Sorteio hoje</button>
  </div>
  <div class="ac-lista" id="acLista" aria-busy="true">
    <div class="ac-esq"></div><div class="ac-esq"></div><div class="ac-esq"></div>
  </div>
  <p class="ac-nota">Os valores são as estimativas que a Caixa divulga para o próximo concurso e podem mudar até o sorteio. Os sorteios são às 21h (horário de Brasília); aos domingos e na Mega da Virada, às 11h. Resultado oficial no site e no app das Loterias Caixa.</p>
  <div class="ac-casa">
    <a class="btn cx" href="/boloes/">Ver os bolões da Avenida</a>
  </div>
</section>
</main>
'''

JS = r'''<script>
/* menu */
(function(){var mb=document.getElementById("mbtn"),mn=document.getElementById("menu");if(!mb||!mn)return;
function menu(a){mn.classList.toggle("open",a);mb.setAttribute("aria-expanded",a?"true":"false");mb.setAttribute("aria-label",a?"Fechar menu":"Abrir menu");}
mb.addEventListener("click",function(){menu(!mn.classList.contains("open"));});
document.addEventListener("keydown",function(e){if(e.key==="Escape")menu(false);});
document.addEventListener("click",function(e){if(!e.target.closest(".topo"))menu(false);else if(e.target.closest("nav.menu a"))menu(false);});})();

/* Acumulou?: busca as duas fontes de cada loteria ao mesmo tempo, fica com a mais nova; refaz a cada 5 minutos */
(function(){
"use strict";
var L=[
 ["megasena","mega","Mega-Sena","#209869"],["maismilionaria","milionaria","+Milionária","#2B2D7C"],["lotofacil","lotofacil","Lotofácil","#930089"],
 ["quina","quina","Quina","#260085"],["lotomania","lotomania","Lotomania","#E07000"],["timemania","timemania","Timemania","#00A04A"],
 ["duplasena","dupla","Dupla Sena","#A61324"],["diadesorte","diadesorte","Dia de Sorte","#B9852B"],["supersete","supersete","Super Sete","#6E9B1E"]];
var CX="https://servicebus2.caixa.gov.br/portaldeloterias/api/",ES="https://loteriascaixa-api.herokuapp.com/api/";
var BOL=[],FILTRO="todas",DADOS=[];
var lista=document.getElementById("acLista"),atz=document.getElementById("acAtz");
function z(n){return (n<10?"0":"")+n;}
function pega(u,f){return new Promise(function(ok){var c=window.AbortController?new AbortController():null,t=setTimeout(function(){c&&c.abort();},9000);
 fetch(u+(u.indexOf("?")<0?"?":"&")+"t="+Date.now(),{signal:c?c.signal:undefined,cache:"no-store"}).then(function(r){if(!r.ok)throw 0;return r.json();})
 .then(function(j){clearTimeout(t);var d=null;try{d=f(j);}catch(e){}ok(d&&d.ult?d:null);}).catch(function(){clearTimeout(t);ok(null);});});}
var fCX=function(j){return {conc:j.numeroConcursoProximo,data:j.dataProximoConcurso,valor:j.valorEstimadoProximoConcurso,ult:j.numero,dez:j.listaDezenas,dez2:j.listaDezenasSegundoSorteio,acum:j.acumulado};};
var fES=function(j){return {conc:j.proximoConcurso,data:j.dataProximoConcurso,valor:j.valorEstimadoProximoConcurso,ult:j.concurso,dez:j.dezenas,acum:j.acumulou};};
/* sorteio às 21h de Brasília (UTC-3); domingo e 1º de janeiro (Mega da Virada), às 11h */
function quando(s){var p=String(s||"").split("/");if(p.length<3)return 0;var dw=new Date(Date.UTC(+p[2],+p[1]-1,+p[0])).getUTCDay(),cedo=dw===0||(+p[0]===1&&+p[1]===1);return Date.UTC(+p[2],+p[1]-1,+p[0],cedo?14:24);}
function diaBR(t){return new Date(t-3*3600000);}
function hojeBR(){var d=diaBR(Date.now());return d.getUTCFullYear()+"-"+d.getUTCMonth()+"-"+d.getUTCDate();}
function chave(t){var d=diaBR(t);return d.getUTCFullYear()+"-"+d.getUTCMonth()+"-"+d.getUTCDate();}
var DW=["domingo","segunda","terça","quarta","quinta","sexta","sábado"];
function diaT(t){var d=diaBR(t),h=chave(t)===hojeBR()?"hoje":(chave(t)===chave(Date.now()+864e5)?"amanhã":DW[d.getUTCDay()]);return h+", "+z(d.getUTCDate())+"/"+z(d.getUTCMonth()+1)+", às "+d.getUTCHours()+"h";}
function brl(v){v=Number(v);if(!v)return "";if(v>=1e9){var b=Math.round(v/1e8)/10;return "R$ "+String(b).replace(".",",")+(b>=2?" bilhões":" bilhão");}if(v>=1e6){var m=Math.round(v/1e5)/10;return "R$ "+String(m).replace(".",",")+(m>=2?" milhões":" milhão");}
 return v.toLocaleString("pt-BR",{style:"currency",currency:"BRL",maximumFractionDigits:0});}
function el(t,c,x){var e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e;}
function compartilhar(o){if(navigator.share){navigator.share(o).catch(function(){});return;}window.open("https://wa.me/?text="+encodeURIComponent(o.text+"\n"+o.url),"_blank","noopener");}
var SH='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V3M8 7l4-4 4 4M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/></svg>';

function cartao(x){
 var a=el("article","ac");a.style.setProperty("--c",x.cor);
 var top=el("div","ac-top");top.appendChild(el("span","ac-pt"));top.appendChild(el("span","ac-nome",x.nome));
 if(x.acum)top.appendChild(el("span","ac-tag acum","Acumulou"));
 if(x.hoje)top.appendChild(el("span","ac-tag hoje","Sorteio hoje"));
 a.appendChild(top);
 var v=brl(x.valor);a.appendChild(el("p","ac-valor"+(v?"":" esp"),v||"Valor ainda não divulgado"));
 a.appendChild(el("p","ac-quando",(x.conc?"Concurso "+x.conc:"Próximo concurso")+(x.t?" · "+diaT(x.t):"")));
 if(x.dez&&x.dez.length){var u=el("p","ac-ult");u.appendChild(document.createTextNode("Último ("+x.ult+"): "));
  var dz=x.dez.map(function(n){return z(parseInt(n,10));}).join(" ");if(x.dez2&&x.dez2.length)dz+=" · 2º sorteio: "+x.dez2.map(function(n){return z(parseInt(n,10));}).join(" ");
  u.appendChild(el("b",null,dz));a.appendChild(u);}
 var b=BOL.filter(function(o){return o.lot===x.lot&&+o.concurso===+x.conc&&o.restam>0;})[0];
 if(b){var l=el("a","ac-bolao");l.href="/boloes/";var s=el("div");s.appendChild(document.createTextNode("Bolão da Avenida neste concurso"));
  s.appendChild(el("span",null,(b.restam===1?"Falta 1 cota":"Faltam "+b.restam+" cotas")+" de "+b.cotas+(b.valor?" · "+b.valor+" a cota":"")));
  l.appendChild(s);var i=el("i",null,"›");i.setAttribute("aria-hidden","true");l.appendChild(i);a.appendChild(l);}
 var sh=el("button","ac-sh");sh.type="button";sh.innerHTML=SH;sh.appendChild(document.createTextNode("Compartilhar"));sh.setAttribute("aria-label","Compartilhar: "+x.nome);
 sh.addEventListener("click",function(){compartilhar({title:"Acumulou? "+x.nome,text:x.nome+(x.acum?" acumulada":"")+(v?": "+v:"")+(x.conc?" no concurso "+x.conc:"")+(x.t?" ("+diaT(x.t)+")":"")+". Veja todas as loterias:",url:"https://lotoavenida.com.br/acumulou/"});});
 a.appendChild(sh);return a;}

function pinta(){
 var L2=DADOS.filter(function(x){return FILTRO==="todas"||(FILTRO==="acum"&&x.acum)||(FILTRO==="hoje"&&x.hoje);});
 lista.textContent="";lista.setAttribute("aria-busy","false");
 if(!DADOS.length){lista.appendChild(el("p","ac-vazio","Não deu para buscar os valores agora. Toque em atualizar daqui a pouco."));return;}
 if(!L2.length){lista.appendChild(el("p","ac-vazio",FILTRO==="hoje"?"Nenhuma loteria com sorteio hoje.":"Nenhuma loteria acumulada agora."));return;}
 L2.forEach(function(x){lista.appendChild(cartao(x));});}

document.querySelectorAll(".ac-filtros button").forEach(function(b){b.addEventListener("click",function(){FILTRO=b.getAttribute("data-f");
 document.querySelectorAll(".ac-filtros button").forEach(function(o){o.setAttribute("aria-pressed",o===b?"true":"false");});pinta();});});

function busca(){
 var bol=fetch("/dados.json?t="+Date.now(),{cache:"no-store"}).then(function(r){return r.json();}).then(function(d){BOL=(d&&d.boloes)||[];}).catch(function(){});
 var todas=L.map(function(l){return Promise.all([pega(CX+l[0],fCX),pega(ES+l[0]+"/latest",fES)]).then(function(rs){
  var d=null;rs.forEach(function(r){if(r&&(!d||+r.ult>+d.ult))d=r;});
  if(!d)return null;var t=quando(d.data);if(t&&t<Date.now()-3*3600000)t=0;
  return {lot:l[1],nome:l[2],cor:l[3],conc:d.conc||(+d.ult+1),valor:+d.valor||0,ult:d.ult,dez:d.dez||[],dez2:d.dez2||[],acum:!!d.acum,t:t,hoje:!!t&&chave(t)===hojeBR()};});});
 Promise.all([bol].concat(todas)).then(function(rs){
  var novos=rs.slice(1).filter(Boolean);if(novos.length)DADOS=novos.sort(function(a,b){return (b.valor||0)-(a.valor||0);});
  var d=diaBR(Date.now());atz.textContent=DADOS.length?"Atualizado às "+z(d.getUTCHours())+"h"+z(d.getUTCMinutes())+" (horário de Brasília), com os dados da Caixa.":"Não deu para buscar os valores agora.";
  pinta();});}
busca();setInterval(busca,5*60000);
})();
</script>
'''

shared = scripts_com('notificações próprias', 'botão atualizar', 'botão de tema', 'cena da avenida', 'sons curtos')
ntfcfg = corta('<!--ntfcfg-->', '<!--/ntfcfg-->') + '\n'

page = (head + '</head>\n<body>\n<a class="pular" href="#conteudo">Ir para o conteúdo</a>\n' + topo + '\n\n' + ntf + '\n\n' + MAIN + cena + rodape + '\n'
        + JS + '\n'.join(shared) + '\n' + ntfcfg + '<!--xtr--><script src="/extras.js?v=6" defer></script>\n</body>\n</html>\n')
os.makedirs(os.path.join(RAIZ, 'acumulou'), exist_ok=True)
open(os.path.join(RAIZ, 'acumulou', 'index.html'), 'w', encoding='utf-8').write(page)
print('acumulou/index.html', len(page), 'bytes; scripts da casca:', len(shared))
