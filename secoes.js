/* Seções que abrem e fecham (padrão dos sites do Vila, 09/12/2026).
   Uso: <script src="/secoes.js" defer data-chave="inicio" data-secoes="#a,#b:fechada"></script>
   Cada item é o seletor de uma seção que tem um h2 ou h3; ":fechada" = começa fechada.
   O título vira o botão de abrir e fechar; a escolha do visitante fica salva no aparelho.
   Link para uma âncora dentro de uma seção fechada abre a seção. */
(function () {
  var me = document.currentScript; if (!me) return;
  var cfg = (me.getAttribute('data-secoes') || '').split(',').map(function (x) { return x.trim(); }).filter(Boolean);
  var chave = 'secoes' + (me.getAttribute('data-chave') ? ':' + me.getAttribute('data-chave') : '');
  function ler() { try { return JSON.parse(localStorage.getItem(chave) || '{}') || {}; } catch (e) { return {}; } }
  function grava(id, v) { try { var e = ler(); e[id] = v; localStorage.setItem(chave, JSON.stringify(e)); } catch (x) {} }
  var CSS = '[data-fechada]>:not(.sec-keep),[data-fechada] .sec-keep:not(.sec-h)>:not(.sec-keep){display:none!important}' +
    '.sec-h{cursor:pointer}' +
    '.sec-bt{display:inline-flex;align-items:center;justify-content:center;width:36px;height:36px;margin-left:10px;vertical-align:middle;border-radius:50%;border:1.5px solid currentColor;background:transparent;color:inherit;cursor:pointer;padding:0;flex:none}' +
    '.sec-bt:focus-visible{outline:3px solid currentColor;outline-offset:2px}' +
    '.sec-bt svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round;transition:transform .15s}' +
    '[data-fechada] .sec-bt svg{transform:rotate(-90deg)}' +
    '@media (prefers-reduced-motion:reduce){.sec-bt svg{transition:none}}@media print{.sec-bt{display:none}}';
  function prepara() {
    if (!document.getElementById('sec-css')) { var st = document.createElement('style'); st.id = 'sec-css'; st.textContent = CSS; document.head.appendChild(st); }
    var est = ler();
    cfg.forEach(function (item) {
      var p = item.split(':'), sel = p[0], fechada = p[1] === 'fechada', sec;
      try { sec = document.querySelector(sel); } catch (e) { return; }
      if (!sec || sec.hasAttribute('data-sec')) return;
      var h = sec.querySelector('h2,h3'); if (!h) return;
      var id = sec.id || sel.replace(/[^a-z0-9]+/gi, '');
      sec.setAttribute('data-sec', id);
      for (var e = h; e && e !== sec; e = e.parentElement) e.classList.add('sec-keep');
      h.classList.add('sec-h');
      var b = document.createElement('button'); b.type = 'button'; b.className = 'sec-bt';
      b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>';
      function poe() { if (!h.contains(b)) h.appendChild(b); }
      poe(); if (window.MutationObserver) new MutationObserver(poe).observe(h, { childList: true });
      function aplica(aberta) {
        if (aberta) sec.removeAttribute('data-fechada'); else sec.setAttribute('data-fechada', '');
        b.setAttribute('aria-expanded', aberta ? 'true' : 'false');
        b.setAttribute('aria-label', (aberta ? 'Ocultar: ' : 'Mostrar: ') + (h.textContent || '').trim());
      }
      aplica(Object.prototype.hasOwnProperty.call(est, id) ? !!est[id] : !fechada);
      function troca() {
        var abrir = sec.hasAttribute('data-fechada'); aplica(abrir); grava(id, abrir);
        if (abrir) window.dispatchEvent(new Event('resize'));
      }
      b.addEventListener('click', function (ev) { ev.stopPropagation(); troca(); });
      h.addEventListener('click', function (ev) { if (ev.target.closest && ev.target.closest('a,button,input,select,label')) return; troca(); });
      sec._abre = function () { if (sec.hasAttribute('data-fechada')) { aplica(true); window.dispatchEvent(new Event('resize')); } };
    });
  }
  function abreAlvo(hash) {
    if (!hash || hash.length < 2) return; var el;
    try { el = document.querySelector(hash); } catch (e) { return; }
    var s = el && el.closest('[data-sec]'); if (s && s._abre) s._abre();
  }
  document.addEventListener('click', function (ev) { var a = ev.target.closest && ev.target.closest('a[href^="#"]'); if (a) abreAlvo(a.getAttribute('href')); }, true);
  window.addEventListener('hashchange', function () { abreAlvo(location.hash); });
  function inicia() { prepara(); abreAlvo(location.hash); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', inicia); else inicia();
})();
