/* Hosted app-shell only. Never store citizen inputs or arbitrary requests. */
'use strict';
const ASSETS = JANATAOS_ASSET_HASHES;
const VERSION = JANATAOS_ASSET_VERSION;
const ROOT = new URL(self.registration.scope);
const PREFIX = 'janataos-shell:' + ROOT.href + ':';
const CACHE = PREFIX + VERSION;
const urls = Object.fromEntries(Object.keys(ASSETS).map(name => [new URL(name, ROOT).href, name]));
const hex = buffer => [...new Uint8Array(buffer)].map(b => b.toString(16).padStart(2, '0')).join('');
async function verifiedResponse(url, name) {
  const requestURL = name === 'index.html' ? ROOT.href : url;
  const response = await fetch(requestURL, {cache: 'reload', credentials: 'same-origin', redirect: 'error'});
  if (!response.ok || response.type !== 'basic') throw Error('Asset unavailable');
  const hash = hex(await crypto.subtle.digest('SHA-256', await response.clone().arrayBuffer()));
  if (hash !== ASSETS[name]) throw Error('Asset integrity mismatch');
  return response;
}
self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    try {
      for (const [url, name] of Object.entries(urls)) {
        // Do not spend bandwidth on the optional PDF engine until explicitly used.
        if (name === 'pdf-engine.js') continue;
        await cache.put(url, await verifiedResponse(url, name));
      }
    } catch (error) {
      await caches.delete(CACHE);
      throw error;
    }
    // No skipWaiting: an open older version finishes before a newer one activates.
  })());
});
self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    for (const name of await caches.keys()) {
      if (name.startsWith(PREFIX) && name !== CACHE) await caches.delete(name);
    }
    await self.clients.claim();
  })());
});
self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET') return;
  const url = new URL(event.request.url);
  if (url.origin !== ROOT.origin || url.search) return;
  const key = url.href === ROOT.href && event.request.mode === 'navigate'
    ? new URL('index.html', ROOT).href : url.href;
  if (!Object.hasOwn(urls, key)) return;
  event.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const cached = await cache.match(key);
    if (cached) return cached;
    // The optional PDF engine becomes available offline after its first verified
    // download. A missing core asset is also rechecked, never cached unverified.
    const response = await verifiedResponse(key, urls[key]);
    await cache.put(key, response.clone());
    return response;
  })());
});
