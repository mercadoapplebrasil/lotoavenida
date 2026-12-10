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
    var m=D.querySelector('meta[name="description"]'), dados={title:D.title, text:m?m.content:"", url:endereco()};
    var fecha=function(){ var x=D.getElementById("gx")||D.querySelector("#gaveta [data-fecha]"); if(x&&!(D.getElementById("gaveta")||{}).hidden) x.click(); };
    if(navigator.share){ navigator.share(dados).catch(function(){}); fecha(); return; }
    var copia=function(){ aviso("Link copiado: "+dados.url); };
    if(navigator.clipboard&&navigator.clipboard.writeText) navigator.clipboard.writeText(dados.url).then(copia,function(){ aviso(dados.url); });
    else aviso(dados.url);
    fecha(); };
  var SVG='<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12"/><path d="M8 7l4-4 4 4"/><path d="M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/></svg>';
  var poe=function(){
    if(D.querySelector("[data-share]")) return true;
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
