// Public, immutable artwork only. Never cache API, admin, sessions or private game state.
const CACHE='p27-public-art-v5';
self.addEventListener('install',event=>event.waitUntil(self.skipWaiting()));
self.addEventListener('activate',event=>event.waitUntil((async()=>{for(const k of await caches.keys())if(k.startsWith('p27-public-art-')&&k!==CACHE)await caches.delete(k);await self.clients.claim()})()));
self.addEventListener('fetch',event=>{const u=new URL(event.request.url);if(event.request.method!=='GET'||u.origin!==self.location.origin||!/^\/assets\/(cards|backs|avatars|chips|tables|audio)\/[a-zA-Z0-9_/-]+\.(svg|wav|webp)$/.test(u.pathname))return;event.respondWith((async()=>{const cache=await caches.open(CACHE);const hit=await cache.match(event.request);if(hit)return hit;try{const res=await fetch(event.request);if(res.ok)await cache.put(event.request,res.clone());return res}catch(e){const old=await cache.match(event.request);if(old)return old;throw e}})())});
