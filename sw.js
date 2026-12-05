/* Lotérica da Avenida: recebe o aviso e mostra a notificação. O texto vem do aviso.json do site. */
self.addEventListener("install", function(){ self.skipWaiting(); });
self.addEventListener("activate", function(e){ e.waitUntil(self.clients.claim()); });
self.addEventListener("push", function(e){
  e.waitUntil(fetch("/aviso.json?t="+Date.now(), {cache:"no-store"}).then(function(r){ return r.json(); }).catch(function(){ return {}; }).then(function(a){
    return self.registration.showNotification(a.titulo || "Lotérica da Avenida", { body: a.texto || "Tem novidade no site.", icon: "/icon-192.png", badge: "/icon-192.png", tag: "la-"+(a.id||""), data: { url: a.url || "/" } });
  }));
});
self.addEventListener("notificationclick", function(e){ e.notification.close(); var u=(e.notification.data&&e.notification.data.url)||"/";
  e.waitUntil(self.clients.matchAll({type:"window",includeUncontrolled:true}).then(function(L){ for(var i=0;i<L.length;i++){ if("focus" in L[i]){ L[i].navigate&&L[i].navigate(u); return L[i].focus(); } } return self.clients.openWindow(u); }));
});
