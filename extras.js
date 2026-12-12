/* Contagem de visitas (12/12/2026, pedido do Vila): Cloudflare Web Analytics, sem cookie. Um código por site; não roda nos painéis /adm nem fora do domínio. */
(function(){try{
  var T={"lotoavenida.com.br":"b91af41efcb74b1ba71bc77577ff7de1","mercadoapplebrasil.com.br":"b8fd9af4d46b4dffbefa8a04f47faa71","timenovermelho.com.br":"768da4169cd2486981bd0bcfa9048ca6","folhinhadobrasil.com.br":"c0a64f8b88d644c69c2b3dd3c0cb7ef9","betrack.com.br":"7dbe9ac1e63f4dc48a97fd3f76b2ddb3","goldopeixe.com.br":"e47920691205475abde2d47f687f1e82","bolaoloteca.com.br":"d8ba289dde54429892042cd5f0e13921","roosterfighterbrasil.com.br":"12246f9a5d1848b39e623bd20a809fd9","mercadoxbrasil.com.br":"6547f20226274c3a87a1b63f246eaf8a","carnitabbq.com.br":"d8407d7ab8844137896d5cf8fe0a578b","jcledmidia.com.br":"022d3d8a70574515a536fda6448b0538"}[location.hostname.replace(/^www\./,"")];
  if(!T||/^\/adm(\/|$)/.test(location.pathname)||document.querySelector("script[data-cf-beacon]"))return;
  var s=document.createElement("script");s.defer=true;s.src="https://static.cloudflareinsights.com/beacon.min.js";s.setAttribute("data-cf-beacon",JSON.stringify({token:T}));document.head.appendChild(s);
}catch(e){}})();
/* extras.js · padrão de todos os sites do Vila (10/12/2026)
   1) sons curtos da interface (os mesmos da Lotérica; só tocam depois de um toque e respeitam o modo silencioso)
   2) item "Compartilhar o site" no menu ☰ (no web app não tem a barra do Safari)
   3) página sempre nova: se o GitHub tem versão mais nova que a guardada no aparelho, busca de novo uma vez */
(function(){
  "use strict";
  var D=document;

  /* 1) sons: só cria se o site ainda não tiver os dele */
  if(!window.SOM){
    var C=null, ultimo=0;
    var ctx=function(){ if(!C){ var A=window.AudioContext||window.webkitAudioContext; if(!A) return null; try{C=new A();}catch(e){return null;} }
      if(C.state==="suspended"){ try{C.resume();}catch(e){} } return C; };
    var tom=function(f,d,t,v,tipo){ var c=ctx(); if(!c) return;
      var o=c.createOscillator(), g=c.createGain(), t0=c.currentTime+0.01+(t||0);
      o.type=tipo||"sine"; o.frequency.setValueAtTime(f,t0);
      g.gain.setValueAtTime(0.0001,t0); g.gain.exponentialRampToValueAtTime(v||0.1,t0+0.012); g.gain.exponentialRampToValueAtTime(0.0001,t0+d);
      o.connect(g); g.connect(c.destination); o.start(t0); o.stop(t0+d+0.03); };
    ["pointerdown","keydown","touchstart"].forEach(function(ev){ D.addEventListener(ev,function(){ ultimo=Date.now(); ctx(); },{capture:true,passive:true}); });
    var pode=function(){ return Date.now()-ultimo<1500; };
    window.SOM={
      plim:function(){ if(!pode())return; tom(1318.5,0.22,0,0.09); tom(1975.5,0.28,0.06,0.06); },
      abre:function(){ if(!pode())return; tom(523.3,0.12,0,0.07,"triangle"); tom(784,0.18,0.07,0.06,"triangle"); },
      fecha:function(){ if(!pode())return; tom(784,0.1,0,0.05,"triangle"); tom(523.3,0.14,0.06,0.04,"triangle"); }
    };
    D.addEventListener("click",function(e){ var t=e.target; if(!t||!t.closest) return;
      if(t.closest("[data-share]")) return; /* o compartilhar toca o dele */
      var x=t.closest("#mbtn,.mbtn,#menu-bt,[aria-expanded]");
      if(x){ x.getAttribute("aria-expanded")==="true"?SOM.fecha():SOM.abre(); return; }
      if(t.closest("#gx,.gx,.gv-x,[data-fecha]")){ SOM.fecha(); return; }
      if(t.closest("nav#gaveta a,.gv-nav a,#ntfDlg button,#ntf button,#ntfBtn,[data-ntf],.btn,.bt,.chip,.pill,a.ig")) SOM.plim();
    },true);
  }

  /* 2) compartilhar */
  var endereco=function(){ var c=D.querySelector('link[rel="canonical"]'); return c&&c.href?c.href:location.origin+location.pathname; };
  var aviso=function(txt){ var a=D.getElementById("xtr-aviso");
    if(!a){ a=D.createElement("div"); a.id="xtr-aviso"; a.setAttribute("role","status");
      a.style.cssText="position:fixed;left:50%;bottom:calc(24px + env(safe-area-inset-bottom));transform:translateX(-50%);z-index:9999;background:#111;color:#fff;font:600 15px/1.3 system-ui,-apple-system,sans-serif;padding:12px 18px;border-radius:99px;box-shadow:0 6px 20px rgba(0,0,0,.3);max-width:90vw;text-align:center;transition:opacity .3s";
      D.body.appendChild(a); }
    a.textContent=txt; a.style.opacity="1"; clearTimeout(a._t); a._t=setTimeout(function(){ a.style.opacity="0"; },2600); };
  var compartilha=function(e){ if(e) e.preventDefault(); if(window.SOM&&SOM.plim) SOM.plim();
    var dados={url:endereco()}; /* só o link: com título ou texto junto, o WhatsApp repete o link e às vezes não monta a prévia com a imagem */
    var fecha=function(){ var x=D.getElementById("gx")||D.querySelector("#gaveta [data-fecha]"); if(x&&!(D.getElementById("gaveta")||{}).hidden) x.click(); };
    if(navigator.share){ navigator.share(dados).catch(function(){}); fecha(); return; }
    var copia=function(){ aviso("Link copiado: "+dados.url); };
    if(navigator.clipboard&&navigator.clipboard.writeText) navigator.clipboard.writeText(dados.url).then(copia,function(){ aviso(dados.url); });
    else aviso(dados.url);
    fecha(); };
  var SVG='<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12"/><path d="M8 7l4-4 4 4"/><path d="M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/></svg>';
  var poe=function(){
    if(D.querySelector("[data-share]:not(#xtr-sh)")) return true;
    var a=D.createElement("a"); a.href="#compartilhar"; a.setAttribute("data-share",""); a.setAttribute("role","button");
    a.addEventListener("click",compartilha);
    var gv=D.querySelector("#gaveta .gv-nav");
    if(gv){ if(!gv.children.length) return false;
      a.innerHTML=SVG+'<span><b>Compartilhar o site</b><small>Mandar o link no WhatsApp ou onde quiser</small></span>';
      var n=gv.querySelector("[data-ntf]"); gv.insertBefore(a,n?n.nextSibling:null); return true; }
    var m=D.querySelector("nav#gaveta")||D.getElementById("menu"); if(!m) return true;
    var ref=m.querySelector("a[href]:not([data-ntf])"); if(ref&&ref.className) a.className=ref.className;
    a.textContent=m.id==="menu"?"Compartilhar":"Compartilhar o site"; /* na barra de cima da Loteca o espaço é curto */
    var n2=m.querySelector("[data-ntf]"), r=n2?n2.nextSibling:(m.querySelector('a[target="_blank"]')||m.querySelector(".ginfo"));
    m.insertBefore(a,r||null); return true; };
  if(!poe()){ var mo=new MutationObserver(function(){ if(poe()) mo.disconnect(); }); mo.observe(D.body,{childList:true,subtree:true}); setTimeout(function(){ mo.disconnect(); },15000); }
  if(location.hash==="#compartilhar") try{ history.replaceState(null,"",location.pathname+location.search); }catch(e){}

  /* 2b) botão de compartilhar no topo, à esquerda do ↻, com o mesmo formato dele.
     As regras de CSS do ↻ (pelo id) são copiadas para o novo botão; assim ele some e aparece junto (no modo app) e segue o tema. */
  var REF="#bt-atualizar,#rld,#refresh,#atualizar";
  var copiaCss=function(id){
    var out=[], re=new RegExp("#"+id+"(?![\\w-])","g");
    var anda=function(rules){ var t=[]; for(var i=0;i<rules.length;i++){ var r=rules[i];
        if(r.selectorText&&re.test(r.selectorText)){ re.lastIndex=0; t.push(r.cssText.replace(re,"#xtr-sh")); }
        else if(r.media&&r.cssRules){ var d=anda(r.cssRules); if(d.length) t.push("@media "+r.media.mediaText+"{"+d.join("")+"}"); }
        re.lastIndex=0; } return t; };
    for(var i=0;i<D.styleSheets.length;i++){ try{ out=out.concat(anda(D.styleSheets[i].cssRules)); }catch(e){} }
    if(out.length){ var st=D.createElement("style"); st.textContent=out.join("\n"); D.head.appendChild(st); }
  };
  var poeTopo=function(){
    if(D.getElementById("xtr-sh")) return true;
    var ref=D.querySelector(REF); if(!ref) return false;
    var b=D.createElement("button"); b.type="button"; b.id="xtr-sh"; b.className=ref.className.replace(/\bgira\b/,"").trim();
    b.title="Compartilhar"; b.setAttribute("aria-label","Compartilhar o site"); b.setAttribute("data-share","");
    var sv=ref.querySelector("svg"), w=sv&&sv.getAttribute("width"), h=sv&&sv.getAttribute("height"), c=sv&&sv.getAttribute("class");
    b.innerHTML='<svg viewBox="0 0 24 24"'+(w?' width="'+w+'"':"")+(h?' height="'+h+'"':"")+(c?' class="'+c+'"':"")+' aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12" fill="none"/><path d="M8 7l4-4 4 4" fill="none"/><path d="M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7" fill="none"/></svg>';
    if(ref.id==="atualizar"){ b.innerHTML+='<span class="xtr-tx">Compartilhar</span>';
      var st2=D.createElement("style"); st2.textContent="@media(max-width:460px){#xtr-sh .xtr-tx{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}}"; D.head.appendChild(st2); }
    b.addEventListener("click",compartilha);
    if(ref.id) copiaCss(ref.id);
    /* ajustes de cada site para o botão a mais caber no topo do celular */
    var AJ={
      "timenovermelho.com.br":"@media(max-width:420px){.top .wrap{gap:4px}.top .btn.icone,.top #atualizar,.top #xtr-sh{width:34px;min-height:34px}.top .brand b{font-size:15.5px;letter-spacing:-.01em}}",
      "mercadoapplebrasil.com.br":"@media(max-width:430px){html.app .topo .mio{gap:4px;padding-left:12px;padding-right:12px}html.app .topo .mio .bt.zap{padding-left:12px;padding-right:12px}html.app .topo .mbtn,html.app .topo #mbtn{margin-left:0}html.app .topo .marca b{font-size:15px;letter-spacing:-.01em}}",
      "mercadoxbrasil.com.br":"@media(max-width:430px){html.app .topo .mio{gap:3px;padding-left:14px;padding-right:14px}html.app .topo .mio .bt.zap{padding-left:10px;padding-right:10px}html.app .topo .mio #rld,html.app .topo .mio #xtr-sh{width:32px}html.app .topo #mbtn{margin-left:0}}",
      "carnitabbq.com.br":"#xtr-sh+#rld{margin-left:0}@media(max-width:350px){html.app .topo-acoes #xtr-sh{display:none}}@media(max-width:430px){html.app .topo-acoes{gap:2px}html.app .topo-acoes .btn.zap{padding-left:9px;padding-right:9px}html.app .topo-acoes #rld,html.app .topo-acoes #xtr-sh{width:32px}}",
      "jcledmidia.com.br":"#xtr-sh+#rld{margin-left:0}@media(max-width:430px){html.app header.top .brand small{display:none}html.app header.top .brand{gap:8px;white-space:nowrap}html.app header.top .brand svg{width:34px;height:34px}html.app header.top #mbtn{margin-left:0}}@media(max-width:430px){html.app header.top{gap:4px}html.app header.top .mini{flex:none}html.app header.top #rld,html.app header.top #xtr-sh{width:34px}}",
      "roosterfighterbrasil.com.br":"#xtr-sh+#refresh{margin-left:8px}#xtr-sh{width:39px;height:39px;padding:0;justify-content:center;display:inline-flex;align-items:center}#xtr-sh svg{width:18px;height:18px}",
      "goldopeixe.com.br":"html body #rld,html body #xtr-sh{left:auto;top:6px;width:36px;height:36px;background:rgba(11,12,11,.85);opacity:1;color:#f5f6f4}html body #rld{right:144px}html body #xtr-sh{right:186px}",
      "lotoavenida.com.br":"html:has(#xtr-sh) #tma,html:has(#xtr-sh) #rld,#xtr-sh{width:38px;height:38px;top:21px}html:has(#xtr-sh) #rld{right:72px}html body #xtr-sh{right:114px}html:has(#xtr-sh) #tma{right:156px}html:has(#xtr-sh) .hero .brand{padding-right:202px}html:has(#xtr-sh) .hero .brand b{font-size:19px}"
    }[location.hostname.replace(/^www\./,"")];
    if(AJ){ var st3=D.createElement("style"); st3.textContent=AJ; D.body.appendChild(st3); } /* no fim do body: vence os estilos que os sites põem dentro do body */
    ref.parentNode.insertBefore(b,ref); return true; };
  if(!poeTopo()){ var mo2=new MutationObserver(function(){ if(poeTopo()) mo2.disconnect(); }); mo2.observe(D.documentElement,{childList:true,subtree:true}); setTimeout(function(){ mo2.disconnect(); },15000); }

  /* 3) página sempre nova (o GitHub deixa o aparelho reaproveitar a página por até 10 minutos) */
  var confere=function(){
    if(!navigator.onLine||!window.fetch) return;
    var local=Date.parse(D.lastModified); if(!local) return;
    fetch(location.pathname,{method:"HEAD",cache:"no-store"}).then(function(r){
      var lm=r.headers.get("last-modified"), rede=lm?Date.parse(lm):0;
      if(!rede||rede-local<2000) return;
      var k="xtr-rl"+location.pathname; try{ if(sessionStorage.getItem(k)===lm) return; sessionStorage.setItem(k,lm); }catch(e){ return; }
      return fetch(location.pathname,{cache:"reload"}).then(function(){ location.reload(); });
    }).catch(function(){});
  };
  if(D.readyState==="complete") setTimeout(confere,800); else addEventListener("load",function(){ setTimeout(confere,800); });
  var saiu=0; D.addEventListener("visibilitychange",function(){ if(D.hidden) saiu=Date.now(); else if(saiu&&Date.now()-saiu>60000) confere(); });
})();
