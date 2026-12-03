/* Biblia Rollo y Códice — 📤 Compartir el enlace de la Biblia.
   Dos enlaces para compartir:
     🌐 En línea      → https://davidgarcia-star.github.io/luisdavidgarcia/biblia/  (en el lector, con el libro y capítulo abiertos)
     📥 Sin conexión  → …/biblia/#sin-conexion  (abre la portada en la caja «Disponible sin internet»
                         para descargar la Biblia completa e instalarla como aplicación)
   - Siempre comparte el enlace público del sitio, aunque la Biblia se use instalada o sin internet.
   - Funciona sin internet: el menú del teléfono (WhatsApp, Telegram, etc.) y «Copiar enlace» no necesitan conexión;
     el mensaje se envía cuando vuelva la señal. No usa nada de fuera (va guardado por sw.js).
   - Botones: portada (arriba, junto a «Volver al sitio web»), cabecera del lector y la caja «Disponible sin internet».
   - Desde otros archivos: window.BibliaCompartir.abrir("linea" | "offline"). */
(() => {
"use strict";
const SITIO = "https://davidgarcia-star.github.io/luisdavidgarcia/biblia/";
const NOMBRE = "Biblia Rollo y Códice";
const $ = id => document.getElementById(id);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const movil = /Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent);
const sonido = () => { try { if (window.Sound && Sound.click) Sound.click(); } catch (_) {} };

/* capítulo abierto en el lector (para que el enlace en línea lleve a ese pasaje) */
function pasaje() {
  const lector = $("lector");
  if (!lector || lector.hidden) return null;
  const m = decodeURIComponent(location.hash.slice(1)).match(/^(.+)-(\d+)$/);
  if (!m) return null;
  const sel = $("selLibro"), op = sel && [...sel.options].find(o => o.value === m[1]);
  const nombre = op ? op.textContent : m[1];
  return { hash: "#" + encodeURIComponent(m[1]) + "-" + m[2], ref: (nombre === "Salmos" ? "Salmo" : nombre) + " " + m[2] };
}

function enlaces() {
  const p = pasaje();
  return {
    linea: {
      url: SITIO + (p ? p.hash : ""),
      titulo: "🌐 Biblia en línea",
      nota: p ? `Abre ${p.ref} en internet.` : "Para leerla en internet, desde cualquier teléfono o computadora.",
      texto: p
        ? `📖 Lee ${p.ref} en la ${NOMBRE}, extraída de los manuscritos más antiguos (Códice Sinaítico, Rollos del Mar Muerto). Gratis:`
        : `📖 ${NOMBRE}: la Biblia en español extraída de los manuscritos más antiguos (Códice Sinaítico, Rollos del Mar Muerto), con audio, mapas y diccionario. Gratis:`
    },
    offline: {
      url: SITIO + "#sin-conexion",
      titulo: "📥 Biblia sin conexión",
      nota: "Abre la página para descargarla completa e instalarla: después se lee y se escucha sin internet.",
      texto: `📥 Descarga la ${NOMBRE} y úsala SIN INTERNET: los 66 libros, audio, mapas, diccionario hebreo y griego. Gratis:`
    }
  };
}

/* ---------- estilos (sin nada de fuera, para que funcione sin conexión) ---------- */
const st = document.createElement("style");
st.textContent = `
.cmp-portada{position:absolute;top:clamp(12px,2.4vw,22px);left:max(3vw,12px);z-index:3;display:inline-flex;align-items:center;gap:6px;
  padding:8px 14px;border-radius:999px;background:#08132Dcc;color:#F4B73F;border:1px solid #F4B73F;font:700 15px/1.2 system-ui,sans-serif;
  cursor:pointer;box-shadow:0 4px 14px #0005}
.cmp-portada:hover,.cmp-portada:focus-visible{background:#F4B73F;color:#08132D}
@media(max-width:900px){.cmp-portada{position:static;margin:0 6px 12px;vertical-align:top}}
@media(max-width:640px){.cmp-portada{margin-bottom:8px;padding-top:6px;padding-bottom:6px}}
.cmp-cab{background:transparent;color:#f7ecd4;border:1px solid #ffffff40;border-radius:8px;padding:6px 10px;white-space:nowrap;font-size:15px;cursor:pointer}
.cmp-cab:hover,.cmp-cab:focus-visible{border-color:#F4B73F;color:#F4B73F}
@media(max-width:600px){.cmp-cab span{display:none}}
.cmp-ov{position:fixed;inset:0;z-index:10050;background:rgba(5,8,20,.66);display:none;align-items:flex-start;justify-content:center;
  padding:max(40px,6vh) 12px 12px;overflow:auto}
.cmp-ov.on{display:flex}
.cmp-box{width:100%;max-width:420px;background:#0d1834;color:#f4e6c4;border:1px solid #F4B73F;border-radius:18px;padding:16px;
  box-shadow:0 18px 50px #000a;font:15px/1.4 Georgia,serif;text-align:left}
.cmp-box h3{margin:0 0 10px;font:700 19px/1.2 "Cinzel",Georgia,serif;color:#F4B73F;text-align:center}
.cmp-tabs{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-bottom:10px}
.cmp-tabs button{padding:10px 6px;border-radius:12px;border:1px solid #ffffff40;background:transparent;color:#f4e6c4;font:700 14px/1.2 system-ui,sans-serif;cursor:pointer}
.cmp-tabs button[aria-selected="true"]{background:#F4B73F;color:#08132D;border-color:#F4B73F}
.cmp-nota{margin:0 0 8px;font-size:14px;color:#e2d3b3}
.cmp-url{display:block;margin:0 0 12px;padding:8px 10px;border-radius:10px;background:#ffffff12;border:1px dashed #ffffff40;
  color:#ffe6a6;font:13px/1.35 ui-monospace,monospace;word-break:break-all;user-select:all}
.cmp-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.cmp-grid a,.cmp-grid button{display:flex;align-items:center;justify-content:center;gap:6px;padding:11px 8px;border-radius:12px;
  border:1px solid #3a4475;background:#1b2350;color:#fff;font:700 14px/1.2 system-ui,sans-serif;text-decoration:none;cursor:pointer}
.cmp-grid .wa{background:#1f8f4f;border-color:#2fbf71}.cmp-grid .fb{background:#1d4fa8;border-color:#3e7bff}
.cmp-grid .cp{grid-column:1/-1;background:linear-gradient(180deg,#ffe08a,#f2b93b);color:#1a1a2e;border:0}
.cmp-grid .nat{grid-column:1/-1;background:transparent;border-color:#F4B73F;color:#F4B73F}
.cmp-sin{margin:10px 0 0;font-size:13px;color:#9be3a6;text-align:center}
.cmp-x{display:block;width:100%;margin-top:10px;padding:8px;background:none;border:0;color:#c9bf9f;font:15px Georgia,serif;text-decoration:underline;cursor:pointer}
.offline-caja.cmp-resalta{animation:cmpLuz 1.6s ease 2;box-shadow:0 0 0 2px #F4B73F}
@keyframes cmpLuz{50%{box-shadow:0 0 0 4px #F4B73F,0 0 28px #F4B73Faa}}
@media(prefers-reduced-motion:reduce){.offline-caja.cmp-resalta{animation:none}}`;
document.head.appendChild(st);

/* ---------- ventana ---------- */
const ov = document.createElement("div");
ov.className = "cmp-ov"; ov.setAttribute("role", "dialog"); ov.setAttribute("aria-modal", "true"); ov.setAttribute("aria-label", "Compartir la Biblia");
ov.innerHTML = `<div class="cmp-box">
  <h3>📤 Compartir la Biblia</h3>
  <div class="cmp-tabs" role="tablist">
    <button role="tab" data-t="linea">🌐 En línea</button>
    <button role="tab" data-t="offline">📥 Sin conexión</button>
  </div>
  <p class="cmp-nota" id="cmpNota"></p>
  <code class="cmp-url" id="cmpUrl"></code>
  <div class="cmp-grid">
    <a class="wa" id="cmpWa" target="_blank" rel="noopener noreferrer">💬 WhatsApp</a>
    <a class="fb" id="cmpFb" target="_blank" rel="noopener noreferrer">👍 Facebook</a>
    <a id="cmpTg" target="_blank" rel="noopener noreferrer">✈️ Telegram</a>
    <a id="cmpX" target="_blank" rel="noopener noreferrer">✖️ X</a>
    <button class="cp" type="button" id="cmpCopiar">📋 Copiar enlace</button>
    <button class="nat" type="button" id="cmpNat" hidden>📲 Más opciones del teléfono</button>
  </div>
  <p class="cmp-sin" id="cmpSin" hidden>📴 Estás sin internet: copia el enlace o usa «Más opciones»; el mensaje se enviará cuando vuelva la señal.</p>
  <button class="cmp-x" type="button">Cerrar</button>
</div>`;

let tipo = "linea", ultimo = null;
function pintar() {
  const e = enlaces()[tipo], t = encodeURIComponent(e.texto + " " + e.url), u = encodeURIComponent(e.url);
  ov.querySelectorAll(".cmp-tabs button").forEach(b => b.setAttribute("aria-selected", String(b.dataset.t === tipo)));
  $("cmpNota").textContent = e.nota;
  $("cmpUrl").textContent = e.url;
  $("cmpWa").href = "https://wa.me/?text=" + t;
  $("cmpFb").href = "https://www.facebook.com/sharer/sharer.php?u=" + u;
  $("cmpTg").href = "https://t.me/share/url?url=" + u + "&text=" + encodeURIComponent(e.texto);
  $("cmpX").href = "https://twitter.com/intent/tweet?text=" + t;
  $("cmpNat").hidden = !navigator.share;
  $("cmpSin").hidden = navigator.onLine;
  $("cmpCopiar").textContent = "📋 Copiar enlace";
}
function abrir(t) {
  sonido();
  tipo = t === "offline" ? "offline" : "linea";
  ultimo = document.activeElement;
  if (!ov.isConnected) document.body.appendChild(ov);
  pintar(); ov.classList.add("on");
  const b = ov.querySelector(`.cmp-tabs [data-t="${tipo}"]`); if (b) b.focus({ preventScroll: true });
}
function cerrar() { ov.classList.remove("on"); if (ultimo && ultimo.focus) ultimo.focus({ preventScroll: true }); }

async function nativo() {
  const e = enlaces()[tipo];
  try { await navigator.share({ title: NOMBRE, text: e.texto, url: e.url }); cerrar(); } catch (_) {}
}
async function copiar() {
  const e = enlaces()[tipo], txt = e.texto + " " + e.url, btn = $("cmpCopiar");
  const ok = () => { btn.textContent = "✅ ¡Enlace copiado!"; setTimeout(() => { btn.textContent = "📋 Copiar enlace"; }, 1800); };
  try { await navigator.clipboard.writeText(txt); ok(); return; } catch (_) {}
  const a = document.createElement("textarea"); a.value = txt; a.setAttribute("readonly", ""); a.style.position = "fixed"; a.style.opacity = "0";
  document.body.appendChild(a); a.select();
  try { document.execCommand("copy"); ok(); } catch (_) { btn.textContent = "Mantén presionado el enlace de arriba para copiarlo"; }
  a.remove();
}

ov.addEventListener("click", e => {
  const tab = e.target.closest(".cmp-tabs button");
  if (tab) { sonido(); tipo = tab.dataset.t; pintar(); return; }
  if (e.target === ov || e.target.classList.contains("cmp-x")) { cerrar(); return; }
  if (e.target.closest("#cmpCopiar")) { copiar(); return; }
  if (e.target.closest("#cmpNat")) { nativo(); return; }
  if (e.target.closest("a")) setTimeout(cerrar, 300);
});
document.addEventListener("keydown", e => { if (e.key === "Escape" && ov.classList.contains("on")) cerrar(); });
addEventListener("online", () => { if (ov.classList.contains("on")) pintar(); });
addEventListener("offline", () => { if (ov.classList.contains("on")) pintar(); });

/* ---------- botones ---------- */
function boton(clase, html, titulo, t) {
  const b = document.createElement("button");
  b.type = "button"; b.className = clase; b.innerHTML = html; b.title = titulo; b.setAttribute("aria-label", titulo);
  b.addEventListener("click", e => { e.stopPropagation(); abrir(t); });
  return b;
}
function poner() {
  const ir = document.querySelector(".portada .ir-sitio");
  if (ir && !document.querySelector(".cmp-portada"))
    ir.parentNode.insertBefore(boton("cmp-portada", "📤 Compartir la Biblia", "Compartir el enlace de la Biblia (en línea o sin conexión)", "linea"), ir.nextSibling);
  const sitio = document.querySelector("#lector .cab .sitio");
  if (sitio && !document.querySelector(".cmp-cab"))
    sitio.parentNode.insertBefore(boton("cmp-cab", "📤 <span>Compartir</span>", "Compartir el enlace de este capítulo", "linea"), sitio.nextSibling);
  // en la caja «Disponible sin internet» (la llena offline.js)
  const acc = document.querySelector("#offlineCaja .acc");
  if (acc && !acc.querySelector(".cmp-off"))
    acc.appendChild(boton("sec cmp-off", "📤 Compartir para usar sin internet", "Compartir el enlace para descargar la Biblia sin conexión", "offline"));
}

/* enlace «…/biblia/#sin-conexion»: lleva a la caja de descarga y la resalta */
function irSinConexion() {
  const h = decodeURIComponent(location.hash.slice(1));
  if (h !== "sin-conexion" && h !== "descargar") return;
  const caja = $("offlineCaja"); if (!caja) return;
  const portada = $("portada"); if (portada && portada.hidden) return;
  setTimeout(() => {
    caja.scrollIntoView({ behavior: "smooth", block: "center" });
    caja.classList.remove("cmp-resalta"); void caja.offsetWidth; caja.classList.add("cmp-resalta");
  }, 450);
}

function iniciar() {
  poner(); irSinConexion();
  // offline.js puede llenar su caja después: volver a poner el botón si hace falta
  const caja = $("offlineCaja");
  if (caja) new MutationObserver(poner).observe(caja, { childList: true });
  addEventListener("hashchange", irSinConexion);
}
if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", iniciar); else iniciar();

window.BibliaCompartir = { abrir, enlaces };
})();
