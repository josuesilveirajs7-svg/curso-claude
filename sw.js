// Guarda o curso no aparelho para funcionar sem internet.
// A página vem da internet quando há conexão; a cópia guardada é usada sem internet.
const CACHE = 'mestre-claude-v14';
const FILES = ['./', './index.html', './manifest.webmanifest', './icon.svg', './icon-192.png', './icon-512.png', './icon-maskable-512.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES.map(f => new Request(f, {cache: 'reload'})))).then(() => self.skipWaiting()));
});
// Apaga só as cópias antigas deste curso, sem tocar nas de outros apps do mesmo endereço.
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('mestre-claude-') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
function guardar(req, res) {
  if (res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); }
  return res;
}
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const proprio = req.url.startsWith(self.registration.scope);
  if (!proprio && !req.url.includes('fonts.g')) return;
  const daCopia = () => caches.open(CACHE).then(c => c.match(req, {ignoreSearch: true}));
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req.url, {cache: 'no-cache'}).then(res => guardar(req, res))
      .catch(() => daCopia().then(hit => hit || caches.open(CACHE).then(c => c.match('./index.html')))));
    return;
  }
  e.respondWith(daCopia().then(hit => hit || fetch(req).then(res => guardar(req, res))));
});
