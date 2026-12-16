// Fortinet Quiz service worker: network-first so new question sets arrive, cached copy when offline.
const CACHE = "fmg-quiz-v10";
const SHELL = ["./", "./index.html", "./manifest.webmanifest", "./questions/bank.json", "./sets/index.json", "./commands/fortigate.json", "./commands/fortimanager.json", "./commands/powershell.json", "./notes/FortiManager-7.6-Complete-Study-Notes.pdf", "./notes/FortiManager-7.6-Lab-Companion.pdf", "./sets/fmg-labs.json",
  "./icons/icon-192.png", "./icons/icon-512.png", "./icons/apple-touch-icon.png"];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET" || new URL(req.url).origin !== self.location.origin) return;
  e.respondWith(
    fetch(req).then((res) => {
      if (res.ok) { const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req, copy)); }
      return res;
    }).catch(() => caches.match(req, { ignoreSearch: true }).then((hit) => hit || (req.mode === "navigate" ? caches.match("./index.html") : Response.error())))
  );
});
