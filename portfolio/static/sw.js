// Deliberately never cache HTML, contact forms, private admin routes, or photo data.
const CACHE = 'folio-public-v3.6.4';
const ASSETS = ['/static/style.css?v=3.6.4','/static/editorial.css?v=3.6.4','/static/app.js?v=3.6.4','/static/mark.svg','/static/icon-192.png','/static/icon-512.png','/static/icon-maskable.png','/static/offline.html'];
const PUBLIC = new Set(['/','/projects','/about','/skills','/trainings','/achievements','/resume','/contact']);
self.addEventListener('install', event => event.waitUntil(caches.open(CACHE).then(cache=>cache.addAll(ASSETS)).then(()=>self.skipWaiting())));
self.addEventListener('activate', event => event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(key=>key.startsWith('folio-public-')&&key!==CACHE).map(key=>caches.delete(key)))).then(()=>self.clients.claim())));
self.addEventListener('fetch', event => {
  const request=event.request, url=new URL(request.url);
  if(request.method!=='GET'||url.origin!==self.location.origin)return;
  if(request.mode==='navigate'&&PUBLIC.has(url.pathname)) {
    event.respondWith(fetch(request).catch(()=>caches.match('/static/offline.html')));return;
  }
  if(ASSETS.includes(url.pathname+url.search)) event.respondWith(caches.match(request).then(hit=>hit||fetch(request)));
});
