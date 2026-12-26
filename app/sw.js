// Forwards installs from the former address /app/ to the game in the parent folder, also offline. Must stay (0020).
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()
  .then(() => self.clients.matchAll({ type: 'window' }))
  .then((all) => Promise.all(all.map((c) => c.navigate('../').catch(() => {}))))));
self.addEventListener('fetch', (e) => {
  if (e.request.mode === 'navigate') e.respondWith(Response.redirect(new URL('../', self.location), 302));
});
