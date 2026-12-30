/* Brice Atembina – app offline */
const V='ba-v37',FV='ba-fonts-v1';
const CORE=['./','index.html','libri.html','pellegrini.html','servizi.html','chi-sono.html','aurelia.json','notizie.json','privacy.html','mappa.html','qr.html','robots.txt','app/manifest.webmanifest','covers/brice-sm.jpg','covers/pellegrini-sm.jpg','covers/centauro-sm.jpg','covers/fidati-sm.jpg','covers/ambasciatore-sm.jpg','covers/dadove-sm.jpg','covers/angel-sm.jpg','covers/guida-dal-vivo-sm.jpg','app/icon-192.png','app/icon-512.png','app/icon-maskable-512.png','app/apple-touch-icon.png'];
const EXTRA=['https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js','https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js','https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css'];const TV='ba-tiles-v1';
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(CORE).then(()=>Promise.all(EXTRA.map(u=>fetch(u,{mode:'no-cors'}).then(r=>c.put(u,r)).catch(()=>{})))) ).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V&&x!==FV&&x!==TV).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);if(/\.mp4$/.test(u.pathname))return; // i video: solo online
 // caratteri e librerie esterne: dalla cache, aggiornati in sottofondo
 if(/fonts\.(googleapis|gstatic)\.com|cdnjs\.cloudflare\.com/.test(u.hostname)){
  e.respondWith(caches.open(FV).then(c=>c.match(r).then(m=>{const f=fetch(r).then(res=>{c.put(r,res.clone());return res}).catch(()=>m);return m||f})));return}
 // mappa: le zone già viste restano disponibili offline
 if(u.hostname==='tile.openstreetmap.org'){e.respondWith(caches.open(TV).then(c=>c.match(r).then(m=>m||fetch(r).then(res=>{if(res.ok||res.type==='opaque')c.put(r,res.clone());return res}))));return}
 if(u.origin!==location.origin)return; // meteo e traduzioni: solo online
 // pagine e file del sito: prima la rete (sempre aggiornato), poi la copia salvata
 e.respondWith(fetch(r).then(res=>{if(res.ok){const c=res.clone();caches.open(V).then(x=>x.put(r,c))}return res}).catch(()=>caches.match(r,{ignoreSearch:true}).then(m=>m||(r.mode==='navigate'?caches.match('index.html'):undefined))))});
