/* Biblia Rollo y Códice — uso SIN INTERNET.
   - Activa sw.js (guarda la Biblia en el teléfono o la computadora).
   - Muestra un aviso cuando no hay conexión.
   - En la portada: caja «Disponible sin internet» con el botón para guardar todo
     (palabras originales, diccionario, mapas, descendencia, Josefo) y el botón «Instalar». */
(() => {
"use strict";
if (!("serviceWorker" in navigator) || !(location.protocol === "https:" || location.hostname === "localhost")) return;

const FUENTES = [
  "https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;1,6..72,400&family=Noto+Serif+Hebrew:wght@500&family=Noto+Serif:wght@500&display=swap",
  "https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,600;1,6..72,400&family=Noto+Serif+Hebrew:wght@400;600&family=Noto+Serif:wght@400;600&display=swap"
];
const LEAFLET = ["https://unpkg.com/leaflet@1.9.4/dist/leaflet.css", "https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"];
const RELIEVE = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Shaded_Relief/MapServer/tile/";
const LISTO = "biblia-offline-completo";

const lsGet = k => { try { return localStorage.getItem(k); } catch (_) { return null; } };
const lsSet = (k, v) => { try { localStorage.setItem(k, v); } catch (_) {} };

/* ---------- registrar ---------- */
const listo = navigator.serviceWorker.register("sw.js", { scope: "./" }).then(() => navigator.serviceWorker.ready).catch(() => null);
if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {});

/* ---------- aviso sin conexión ---------- */
const estilo = document.createElement("style");
estilo.textContent = `
#avisoOffline{position:fixed;left:50%;bottom:14px;transform:translateX(-50%);z-index:9999;background:#08132D;color:#f4e6c4;
  border:1px solid #F4B73F;border-radius:999px;padding:8px 16px;font:15px/1.3 Georgia,serif;box-shadow:0 6px 20px #0006;max-width:92vw;text-align:center}
.offline-caja{max-width:980px;margin:14px auto 4px;padding:14px 16px;border:1px solid #ffffff40;border-radius:14px;
  background:linear-gradient(180deg,#ffffff1c,#ffffff0a);color:#f4e6c4;text-align:left;font-size:15px;line-height:1.45}
.offline-caja b.t{font:700 17px/1.2 "Cinzel",serif;color:#F4B73F;display:block;margin-bottom:4px}
.offline-caja .acc{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.offline-caja button{background:#F4B73F;color:#08132D;border:0;font-weight:600}
.offline-caja button.sec{background:transparent;color:#f4e6c4;border:1px solid #ffffff60}
.offline-caja progress{width:100%;height:10px;margin-top:8px;accent-color:#F4B73F}
.offline-caja .ok{color:#9be3a6}`;
document.head.appendChild(estilo);

function aviso() {
  let a = document.getElementById("avisoOffline");
  if (navigator.onLine) { if (a) a.remove(); return; }
  if (!a) { a = document.createElement("div"); a.id = "avisoOffline"; a.setAttribute("role", "status"); document.body.appendChild(a); }
  a.textContent = "📴 Sin internet: estás leyendo la Biblia guardada en tu dispositivo.";
}
addEventListener("online", aviso); addEventListener("offline", aviso);
if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", aviso); else aviso();

/* ---------- caja de la portada ---------- */
const caja = document.getElementById("offlineCaja");
if (!caja) return;
caja.className = "offline-caja";
caja.innerHTML = `<b class="t">📥 Disponible sin internet</b>
  <span id="offEstado">Preparando la Biblia para usarla sin conexión…</span>
  <progress id="offBarra" max="100" value="0" hidden></progress>
  <div class="acc"><button id="offBajar" hidden>Descargar todo para usar sin internet</button>
  <button id="offInstalar" class="sec" hidden>📲 Instalar como aplicación</button></div>`;
const $ = id => document.getElementById(id);
const version = () => (window.Biblia && window.Biblia.version) || "1";
let lista = null;

async function guardadosEn(rutas) {
  const c = await caches.open("biblia-datos");
  let n = 0;
  await Promise.all(rutas.map(async p => { if (await c.match(new URL(p, location.href).href, { ignoreSearch: true })) n++; }));
  return n;
}

async function estado() {
  await listo;
  try { lista = lista || await (await fetch("datos/offline.json?v=" + version())).json(); } catch (_) {}
  if (!lista) { $("offEstado").textContent = "La lectura que abras quedará guardada para usarla sin internet."; return; }
  const [b, t] = await Promise.all([guardadosEn(lista.basico), guardadosEn(lista.completo)]);
  const completo = t >= lista.completo.length && lsGet(LISTO) === "1";
  if (completo) {
    $("offEstado").innerHTML = `<span class="ok">✅ Todo guardado.</span> Puedes leer los 66 libros, escuchar, abrir el diccionario, la descendencia y los mapas sin internet.`;
    $("offBajar").hidden = false; $("offBajar").className = "sec"; $("offBajar").textContent = "Actualizar lo guardado";
  } else {
    $("offEstado").innerHTML = (b >= lista.basico.length
      ? `<span class="ok">✅ El texto de los 66 libros ya está guardado</span> y se puede leer sin internet.`
      : `Guardando el texto de los 66 libros (${b} de ${lista.basico.length})…`)
      + ` Para tener también las palabras originales, el diccionario, la descendencia y los mapas sin conexión, descarga todo (${lista.mb_completo} MB, mejor con wifi).`;
    $("offBajar").hidden = false;
    if (b < lista.basico.length) setTimeout(estado, 4000);
  }
}

async function bajar(url, opciones) {
  for (let i = 0; i < 3; i++) {
    const ctl = new AbortController(), reloj = setTimeout(() => ctl.abort(), 25000);
    try { const r = await fetch(url, { ...opciones, signal: ctl.signal }); clearTimeout(reloj); if (r.ok || r.type === "opaque") return r; } catch (_) { clearTimeout(reloj); }
    if (!navigator.onLine) return null;
    await new Promise(r => setTimeout(r, 800 * (i + 1)));
  }
  return null;
}

function cuadros() {   // relieve de las tierras bíblicas, de Roma a Persia
  const t = [], x = (lon, z) => Math.floor((lon + 180) / 360 * 2 ** z),
    y = (lat, z) => { const r = lat * Math.PI / 180; return Math.floor((1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * 2 ** z); };
  const zonas = [[3, 10, 60, 15, 48], [4, 10, 60, 15, 48], [5, 10, 56, 20, 45], [6, 10, 52, 24, 43], [7, 28, 46, 27, 38], [8, 33, 37.5, 29, 34.5]];
  for (const [z, lo1, lo2, la1, la2] of zonas)
    for (let i = x(lo1, z); i <= x(lo2, z); i++) for (let j = y(la2, z); j <= y(la1, z); j++) t.push(RELIEVE + z + "/" + j + "/" + i);
  return t;
}

async function todo() {
  const btn = $("offBajar"), barra = $("offBarra");
  btn.disabled = true; barra.hidden = false;
  try {
    await listo;
    lista = await (await fetch("datos/offline.json?v=" + version(), { cache: "no-store" })).json();
    const v = version();
    const tareas = [
      ...["index.html", "mapas.html", "diccionario.html", "descendencia.html", "sonidos.js?v=1", "audio/instrumental-hebreo.mp3?v=1"].map(p => () => bajar(p)),
      ...lista.completo.map(p => () => bajar(p + "?v=" + v)),
      ...LEAFLET.map(u => () => bajar(u, { mode: "cors" })),
      ...FUENTES.map(u => async () => {
        const r = await bajar(u, { mode: "cors" }); if (!r) return null;
        const css = await r.text();
        const letras = [...css.matchAll(/url\((https:\/\/fonts\.gstatic\.com[^)]+)\)/g)].map(m => m[1]);
        await Promise.all(letras.map(l => bajar(l, { mode: "cors" })));
        return r;
      }),
      ...cuadros().map(u => () => bajar(u, { mode: "cors" }))
    ];
    let hechas = 0, fallas = 0, i = 0;
    const total = tareas.length;
    const pintar = () => { barra.value = Math.round(hechas / total * 100); $("offEstado").textContent = `Descargando… ${barra.value} % (${hechas} de ${total}). No cierres esta página.`; };
    pintar();
    await Promise.all(Array.from({ length: 6 }, async () => {
      while (i < total) { const f = tareas[i++]; const r = await f(); if (!r) fallas++; hechas++; pintar(); }
    }));
    const faltan = lista.completo.length - await guardadosEn(lista.completo);
    if (faltan > 0) { $("offEstado").textContent = `Faltaron ${faltan} archivos (la conexión se cortó). Toca el botón otra vez para terminar.`; btn.disabled = false; return; }
    lsSet(LISTO, "1");
    barra.hidden = true; btn.disabled = false;
    await estado();
  } catch (_) {
    $("offEstado").textContent = "No se pudo descargar ahora (revisa tu conexión). Lo que ya se guardó sigue disponible sin internet.";
    btn.disabled = false; barra.hidden = true;
  }
}
$("offBajar").addEventListener("click", todo);

/* instalar como aplicación (Android / computadora) */
let pedido = null;
addEventListener("beforeinstallprompt", e => { e.preventDefault(); pedido = e; $("offInstalar").hidden = false; });
$("offInstalar").addEventListener("click", async () => { if (!pedido) return; pedido.prompt(); await pedido.userChoice.catch(() => {}); pedido = null; $("offInstalar").hidden = true; });
addEventListener("appinstalled", () => { $("offInstalar").hidden = true; });

estado();
})();
