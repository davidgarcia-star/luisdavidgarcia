/* Biblia Rollo y Códice — funciona SIN INTERNET.
   - En la primera visita se guardan las páginas, las imágenes y el texto de los 66 libros.
   - Con el botón «Descargar para usar sin internet» se guarda todo lo demás
     (palabras originales, diccionario, mapas, descendencia, Josefo).
   - Páginas: se busca la versión nueva en internet; si no hay conexión (o tarda), se usa la guardada.
   - Datos (?v=…): si ya están guardados en esa versión se usan al instante; si no hay internet,
     se usa la versión guardada anterior.
   - Letras (Google Fonts), Leaflet y los cuadros del mapa que se vean se guardan para usarlos sin conexión.
   - El instrumental hebreo (audio/…mp3) se toma de internet; se guarda entero la primera vez que se descarga
     completo (botón «Descargar todo») y, sin conexión, se entrega desde el teléfono, también por partes.
   Al cambiar algo en esta lista de páginas, subir el número de VERSION. */
const VERSION = "4";
const APP = "biblia-app-v" + VERSION;
const DATOS = "biblia-datos";
const EXT = "biblia-ext";
const MAPA = "biblia-mapa";
const MAX_CUADROS = 2500;           // cuadros de mapa guardados (los más viejos se borran)
const ESPERA_HTML = 3500;

const PAGINAS = ["./", "index.html", "mapas.html", "diccionario.html", "descendencia.html",
  "manifest.webmanifest", "img/logo-miproaa.png", "img/oro.jpg", "img/icono-192.png", "img/icono-512.png",
  "img/escena-alta-600.webp", "img/escena-alta.webp", "img/escena-ancha-1000.webp", "img/escena-ancha.webp",
  "offline.js", "sonidos.js"];

const BASE = new URL("./", self.location).href;
const EXTERNOS = /^https:\/\/(fonts\.googleapis\.com|fonts\.gstatic\.com|unpkg\.com)\//;
const CUADROS = /^https:\/\/([a-d]\.basemaps\.cartocdn\.com|server\.arcgisonline\.com)\//;

self.addEventListener("install", e => {
  e.waitUntil((async () => {
    const c = await caches.open(APP);
    await Promise.all(PAGINAS.map(p => c.add(new Request(p, { cache: "reload" })).catch(() => {})));
    // el texto de los 66 libros
    try {
      const lista = await (await fetch("datos/offline.json", { cache: "no-store" })).json();
      const d = await caches.open(DATOS);
      await Promise.all(lista.basico.map(async p => {
        if (await d.match(BASE + p, { ignoreSearch: true })) return;
        const r = await fetch(p);
        if (r.ok) await d.put(BASE + p, r);
      }));
    } catch (_) {}
    self.skipWaiting();
  })());
});

self.addEventListener("activate", e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys())
      if (k.startsWith("biblia-app-") && k !== APP) await caches.delete(k);
    if (self.registration.navigationPreload) { try { await self.registration.navigationPreload.enable(); } catch (_) {} }
    await self.clients.claim();
  })());
});

const ok = r => r && (r.ok || r.type === "opaque");

async function pagina(e) {
  const req = e.request;
  const red = (async () => {
    const pre = e.preloadResponse ? await e.preloadResponse.catch(() => null) : null;
    const res = pre || await fetch(req);
    if (res && res.ok && res.type === "basic") { const copia = res.clone(); e.waitUntil(caches.open(APP).then(c => c.put(req.url.split("#")[0].split("?")[0], copia))); }
    return res;
  })();
  const guardada = await caches.match(req, { ignoreSearch: true }) ||
    (new URL(req.url).pathname.endsWith("/") ? await caches.match(BASE + "index.html") : null);
  if (!guardada) return red.catch(async () => (await caches.match(BASE + "index.html")) || Response.error());
  e.waitUntil(red.catch(() => {}));
  return Promise.race([red.then(r => r.ok ? r : guardada).catch(() => guardada), new Promise(r => setTimeout(() => r(guardada), ESPERA_HTML))]);
}

// datos y archivos propios con ?v=: una sola copia por archivo (la versión más nueva)
async function datos(req) {
  const c = await caches.open(DATOS);
  const exacta = await c.match(req);
  if (exacta) return exacta;
  try {
    const r = await fetch(req);
    if (r.ok) {
      for (const k of await c.keys(req, { ignoreSearch: true })) if (k.url !== req.url) await c.delete(k);
      await c.put(req, r.clone());
      return r;
    }
    return (await c.match(req, { ignoreSearch: true })) || r;
  } catch (err) {
    const vieja = await c.match(req, { ignoreSearch: true }) || await caches.match(req, { ignoreSearch: true });
    if (vieja) return vieja;
    throw err;
  }
}

// instrumental: internet primero; sin conexión, la copia guardada (también cuando el reproductor pide un pedazo)
async function musica(req) {
  const clave = req.url.split("?")[0];
  try {
    const r = await fetch(req);
    if (r.ok && r.status === 200 && !req.headers.has("range")) { const c = await caches.open("biblia-musica"); await c.put(clave, r.clone()); }
    return r;
  } catch (err) {
    const hit = await caches.match(clave);
    if (!hit) throw err;
    const rango = req.headers.get("range");
    if (!rango) return hit;
    const buf = await hit.arrayBuffer(), n = buf.byteLength, m = /bytes=(\d*)-(\d*)/.exec(rango) || [];
    let ini = m[1] ? +m[1] : 0, fin = m[2] ? Math.min(+m[2], n - 1) : n - 1;
    if (!m[1] && m[2]) { ini = Math.max(0, n - +m[2]); fin = n - 1; }
    if (ini > fin) return new Response(null, { status: 416, headers: { "Content-Range": "bytes */" + n } });
    return new Response(buf.slice(ini, fin + 1), { status: 206, headers: { "Content-Type": "audio/mpeg", "Accept-Ranges": "bytes",
      "Content-Range": "bytes " + ini + "-" + fin + "/" + n, "Content-Length": String(fin - ini + 1) } });
  }
}

async function primeroGuardado(req, nombre) {
  const c = await caches.open(nombre);
  const hit = await c.match(req);
  if (hit) return hit;
  const r = await fetch(req);
  if (ok(r)) await c.put(req, r.clone());
  return r;
}

async function cuadro(req) {
  const c = await caches.open(MAPA);
  try {
    const r = await fetch(req);
    if (ok(r)) {
      await c.put(req, r.clone());
      if (Math.random() < 0.02) { const ks = await c.keys(); for (let i = 0; i < ks.length - MAX_CUADROS; i++) await c.delete(ks[i]); }
    }
    return r;
  } catch (err) {
    const hit = await c.match(req);
    if (hit) return hit;
    throw err;
  }
}

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = req.url;
  if (url.startsWith(BASE) && /\/audio\/[^/]+\.mp3$/i.test(new URL(url).pathname)) { e.respondWith(musica(req)); return; }
  if (req.headers.has("range")) return;
  if (url.startsWith(BASE)) {
    const p = new URL(url).pathname;
    if (/\/sw\.js$/.test(p) || /\.(mp3|mp4|m4a|ogg|wav|webm)$/i.test(p)) return;
    if (req.mode === "navigate" || req.destination === "document") { e.respondWith(pagina(e)); return; }
    if (/\/datos\//.test(p) || /\.(js|json)$/.test(p)) { e.respondWith(datos(req)); return; }
    e.respondWith(primeroGuardado(req, APP).catch(async () => (await caches.match(req, { ignoreSearch: true })) || Response.error()));
    return;
  }
  if (EXTERNOS.test(url)) { e.respondWith(primeroGuardado(req, EXT)); return; }
  if (CUADROS.test(url)) { e.respondWith(cuadro(req)); return; }
  // todo lo demás (contador de visitas, etc.) va directo a internet
});
