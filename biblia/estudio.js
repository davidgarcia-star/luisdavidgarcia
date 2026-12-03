/* Biblia Rollo y Códice — herramientas de estudio (dic. 2026)
   - Al tocar el número de un versículo: Escuchar, Guardar ★, Copiar y Compartir.
   - «Mis versículos» guardados en el teléfono (funciona sin internet).
   - Buscar palabras en toda la Biblia (versión antigua y moderna).
   - Versículo del día en la portada.
   Todo se guarda solo en este dispositivo (localStorage). */
(() => {
"use strict";
const $ = id => document.getElementById(id);
const B = () => window.Biblia;
const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const normal = s => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
const leer = (k, d) => { try { const v = localStorage.getItem("biblia-" + k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } };
const guardar = (k, v) => { try { localStorage.setItem("biblia-" + k, JSON.stringify(v)); } catch (e) {} };
const LIBROS = {};
const libroDatos = id => LIBROS[id] || (LIBROS[id] = fetch("datos/" + id + ".json?v=" + B().version).then(r => { if (!r.ok) throw 0; return r.json(); }).catch(e => { delete LIBROS[id]; throw e; }));
const moderno = () => $("vMod") && $("vMod").getAttribute("aria-pressed") === "true";
const actual = () => { const m = decodeURIComponent(location.hash.slice(1)).match(/^(.+)-(\d+)$/); return m ? { id: m[1], cap: +m[2] } : null; };
const nombreLibro = id => (B().indice().find(b => b.id === id) || { nombre: id }).nombre;
const textoVerso = (v, mod) => ((mod && v.m) ? v.m : (v.t || v.m || "")).replace(/\{YHWH\}/g, "Yahweh");

/* ---------- estilos ---------- */
const css = document.createElement("style");
css.textContent = `
.menu-v{position:fixed;z-index:60;background:var(--papel);color:var(--tinta);border:1px solid var(--linea);border-radius:12px;box-shadow:0 10px 30px #0005;padding:6px;display:flex;gap:4px;flex-wrap:wrap;max-width:calc(100vw - 16px)}
.menu-v button{min-height:40px;padding:6px 10px;font-size:15px;border-radius:9px;background:none;border:1px solid transparent}
.menu-v button:hover,.menu-v button:focus-visible{border-color:var(--linea);background:var(--resalte)}
.verso.guardado>.num{color:#fff;background:var(--dorado);border-radius:6px}
.aviso-flot{position:fixed;left:50%;bottom:84px;translate:-50% 0;z-index:70;background:#10224A;color:#f7ecd4;padding:10px 16px;border-radius:999px;font-size:15px;box-shadow:0 6px 20px #0006;pointer-events:none}
.est-lista{list-style:none;margin:0;padding:0;display:grid;gap:10px}
.est-lista li{border:1px solid var(--linea);border-left:4px solid var(--dorado);border-radius:10px;padding:10px 12px;background:var(--papel)}
.est-lista a{color:var(--acento);font-weight:700;text-decoration:none}
.est-lista p{margin:4px 0 0;line-height:1.5}
.est-lista mark{background:var(--resalte);color:inherit;border-radius:3px}
.est-lista .quitar{float:right;min-height:0;padding:2px 8px;font-size:13px}
.est-form{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 12px}
.est-form input{flex:1 1 220px}
.est-nota{color:var(--suave);font-size:15px}
.vdia{max-width:760px;margin:18px auto 0;padding:14px 18px;border:1px solid #f4b73f66;border-radius:14px;background:rgba(8,19,45,.55);color:#f7ecd4;text-align:left}
.vdia h3{margin:0 0 6px;font:700 13px/1.2 "Cinzel",serif;letter-spacing:.14em;color:#f4b73f}
.vdia p{margin:0;font:italic 400 18px/1.5 "Newsreader",serif}
.vdia a{color:#ffd77a;font-weight:700;font-style:normal;text-decoration:none}
.herr .ico{pointer-events:none}`;
document.head.appendChild(css);

const avisar = t => { const a = document.createElement("div"); a.className = "aviso-flot"; a.setAttribute("role", "status"); a.textContent = t; document.body.appendChild(a); setTimeout(() => a.remove(), 1800); };

/* ---------- favoritos ---------- */
let FAV = leer("favoritos", []);
const claveV = (id, c, v) => id + "." + c + "." + v;
const esFav = k => FAV.some(f => f.k === k);
function marcarGuardados() {
  const a = actual(); if (!a) return;
  document.querySelectorAll("#contenido .verso").forEach(el => {
    const n = el.querySelector(".num"); if (!n) return;
    el.classList.toggle("guardado", esFav(claveV(a.id, a.cap, n.textContent)));
  });
}
new MutationObserver(marcarGuardados).observe($("contenido"), { childList: true });

/* ---------- menú del número de versículo ---------- */
let menu = null, pasar = false;
const cerrarMenu = () => { if (menu) { menu.remove(); menu = null; } };
$("contenido").addEventListener("click", e => {
  const b = e.target.closest("button.num"); if (!b) return;
  if (pasar) { pasar = false; return; }               // «Escuchar»: deja pasar el clic original
  e.stopPropagation(); e.preventDefault();
  abrirMenu(b);
}, true);
document.addEventListener("click", e => { if (menu && !menu.contains(e.target)) cerrarMenu(); });
let yMenu = 0;
addEventListener("scroll", () => { if (menu && Math.abs(scrollY - yMenu) > 60) cerrarMenu(); }, { passive: true });
addEventListener("keydown", e => { if (e.key === "Escape") cerrarMenu(); });

async function datosVerso(n) {
  const a = actual(); if (!a) return null;
  const d = await libroDatos(a.id);
  const v = d.caps[a.cap - 1].versos.find(x => String(x.v) === String(n)); if (!v) return null;
  const ref = `${d.nombre} ${a.cap}:${n}`;
  return { a, v, ref, texto: textoVerso(v, moderno()), k: claveV(a.id, a.cap, n) };
}
function abrirMenu(b) {
  cerrarMenu();
  const n = b.textContent, a = actual(); if (!a) return;
  const k = claveV(a.id, a.cap, n);
  menu = document.createElement("div"); menu.className = "menu-v"; menu.setAttribute("role", "menu");
  menu.innerHTML = `<button data-a="oir" role="menuitem">▶ Escuchar</button>
    <button data-a="fav" role="menuitem">${esFav(k) ? "★ Quitar" : "☆ Guardar"}</button>
    <button data-a="copiar" role="menuitem">⧉ Copiar</button>
    <button data-a="compartir" role="menuitem">↗ Compartir</button>`;
  document.body.appendChild(menu); yMenu = scrollY;
  const r = b.getBoundingClientRect(), w = menu.offsetWidth, h = menu.offsetHeight;
  menu.style.left = Math.max(8, Math.min(innerWidth - w - 8, r.left)) + "px";
  menu.style.top = (r.bottom + h + 8 < innerHeight ? r.bottom + 6 : Math.max(8, r.top - h - 6)) + "px";
  menu.querySelector("button").focus({ preventScroll: true });
  menu.onclick = async e => {
    const x = e.target.closest("button"); if (!x) return;
    const acc = x.dataset.a; cerrarMenu();
    if (acc === "oir") { pasar = true; b.click(); return; }
    const d = await datosVerso(n).catch(() => null); if (!d) return;
    const cita = `«${d.texto}» — ${d.ref} (Biblia Rollo y Códice)`;
    if (acc === "fav") {
      if (esFav(d.k)) { FAV = FAV.filter(f => f.k !== d.k); avisar("Se quitó de Mis versículos"); }
      else { FAV.unshift({ k: d.k, id: d.a.id, c: d.a.cap, v: n, ref: d.ref, t: d.texto, f: Date.now() }); avisar("★ Guardado en Mis versículos"); }
      guardar("favoritos", FAV); marcarGuardados();
    } else if (acc === "copiar") {
      try { await navigator.clipboard.writeText(cita); avisar("Versículo copiado"); }
      catch (_) { avisar("No se pudo copiar"); }
    } else if (acc === "compartir") {
      const url = location.href.split("#")[0] + "#" + d.a.id + "-" + d.a.cap;
      if (navigator.share) { try { await navigator.share({ title: d.ref, text: cita, url }); } catch (_) {} }
      else { try { await navigator.clipboard.writeText(cita + "\n" + url); avisar("Enlace copiado para compartir"); } catch (_) {} }
    }
  };
}

/* ---------- paneles: Mis versículos y Buscar en la Biblia ---------- */
function panel(titulo, html) {
  // usa el panel de extras.js si existe; si no, una ventana propia
  const p = $("panel"), c = $("panelCuerpo"), t = $("panelTitulo");
  t.textContent = titulo; c.innerHTML = html;
  p.hidden = false; document.body.classList.add("con-panel"); p.scrollTop = 0;
  try { history.pushState({ panel: "estudio" }, "", "#estudio"); } catch (e) {}
  return c;
}
function cerrarPanel() { const p = $("panel"); if (!p.hidden) { p.hidden = true; document.body.classList.remove("con-panel"); } }
function ir(id, c, v) {
  cerrarPanel();
  setTimeout(() => B().ir(nombreLibro(id) + " " + c + (v ? ":" + v : "")), 30);
}
function abrirFavoritos() {
  const c = panel("★ Mis versículos", FAV.length
    ? `<p class="est-nota">Guardados en este teléfono: ${FAV.length}. Toca el número de cualquier versículo para guardar más.</p><ul class="est-lista">` +
      FAV.map((f, i) => `<li><button class="quitar" data-q="${i}">Quitar</button><a href="#${esc(f.id)}-${f.c}" data-id="${esc(f.id)}" data-c="${f.c}" data-v="${esc(f.v)}">${esc(f.ref)}</a><p>${esc(f.t)}</p></li>`).join("") + `</ul>`
    : `<p class="est-nota">Todavía no has guardado versículos. Mientras lees, toca el número de un versículo y elige «☆ Guardar».</p>`);
  c.onclick = e => {
    const q = e.target.closest("[data-q]"); if (q) { FAV.splice(+q.dataset.q, 1); guardar("favoritos", FAV); abrirFavoritos(); return; }
    const a = e.target.closest("a[data-id]"); if (a) { e.preventDefault(); ir(a.dataset.id, a.dataset.c, a.dataset.v); }
  };
}
let buscando = 0;
function abrirBuscar(q0) {
  const c = panel("🔎 Buscar en la Biblia", `<form class="est-form" id="estForm"><input id="estQ" type="search" placeholder="Palabra o frase: amor, pan de vida…" aria-label="Buscar palabras en la Biblia" value="${esc(q0 || "")}"><select id="estDonde" aria-label="Dónde buscar"><option value="">Toda la Biblia</option><option value="at">Antiguo Testamento</option><option value="nt">Nuevo Testamento</option></select><button>Buscar</button></form><div id="estRes" aria-live="polite"><p class="est-nota">Busca en la versión antigua y en la moderna, sin importar tildes ni mayúsculas. También funciona sin internet si ya descargaste la Biblia.</p></div>`);
  const f = $("estForm");
  f.onsubmit = e => { e.preventDefault(); buscar($("estQ").value, $("estDonde").value); };
  c.onclick = e => { const a = e.target.closest("a[data-id]"); if (a) { e.preventDefault(); ir(a.dataset.id, a.dataset.c, a.dataset.v); } };
  setTimeout(() => $("estQ").focus(), 50);
  if (q0) buscar(q0, "");
}
async function buscar(q, donde) {
  const res = $("estRes"), n = normal(q.trim());
  if (n.length < 3) { res.innerHTML = `<p class="est-nota">Escribe al menos 3 letras.</p>`; return; }
  const mio = ++buscando, MAX = 300;
  let libros = B().indice();
  if (donde === "at") libros = libros.slice(0, 39); else if (donde === "nt") libros = libros.slice(39);
  res.innerHTML = `<p class="est-nota">Buscando…</p>`;
  const out = []; let total = 0, hechos = 0;
  const re = new RegExp("(" + q.trim().replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ")", "i");
  // de 6 en 6 libros para no trabar el teléfono
  for (let i = 0; i < libros.length; i += 6) {
    const grupo = await Promise.all(libros.slice(i, i + 6).map(b => libroDatos(b.id).then(d => [b, d]).catch(() => [b, null])));
    if (mio !== buscando) return;
    for (const [b, d] of grupo) {
      hechos++; if (!d) continue;
      d.caps.forEach((ch, ci) => ch.versos.forEach(v => {
        const t0 = [v.m, v.t].find(x => x && normal(x.replace(/\{YHWH\}/g, "Yahweh")).includes(n)); if (!t0) return; const t = t0.replace(/\{YHWH\}/g, "Yahweh");
        total++; if (out.length < MAX) out.push({ id: b.id, c: ci + 1, v: v.v, ref: `${d.nombre} ${ci + 1}:${v.v}`, t });
      }));
    }
    res.innerHTML = `<p class="est-nota">Buscando… ${hechos} de ${libros.length} libros · ${total} encontrados</p>`;
    await new Promise(r => setTimeout(r, 0));
  }
  if (!total) { res.innerHTML = `<p class="est-nota">No se encontró «${esc(q)}». Prueba con otra palabra.</p>`; return; }
  res.innerHTML = `<p class="est-nota"><b>${total}</b> versículos con «${esc(q)}»${total > MAX ? ` (se muestran los primeros ${MAX})` : ""}.</p><ul class="est-lista">` +
    out.map(o => `<li><a href="#${esc(o.id)}-${o.c}" data-id="${esc(o.id)}" data-c="${o.c}" data-v="${esc(o.v)}">${esc(o.ref)}</a><p>${esc(o.t).replace(new RegExp(re.source.replace(/&/g, "&amp;"), "gi"), "<mark>$1</mark>")}</p></li>`).join("") + `</ul>`;
}

/* ---------- botones en la portada y en la barra ---------- */
const herr = document.querySelector(".herr");
if (herr) {
  herr.insertAdjacentHTML("beforeend",
    `<button type="button" id="estBuscar"><span class="ico" aria-hidden="true">🔎</span><b>Buscar en la Biblia</b><span>Cualquier palabra o frase en los 66 libros</span></button>
     <button type="button" id="estFav"><span class="ico" aria-hidden="true">★</span><b>Mis versículos</b><span>Los versículos que guardaste, para leerlos de nuevo</span></button>`);
  $("estBuscar").onclick = e => { e.stopPropagation(); abrirBuscar(); };
  $("estFav").onclick = e => { e.stopPropagation(); abrirFavoritos(); };
}
const masOpc = $("masOpc");
if (masOpc) {
  masOpc.insertAdjacentHTML("beforeend", `<button type="button" id="estBuscar2">🔎 Buscar palabras</button><button type="button" id="estFav2">★ Mis versículos</button>`);
  $("estBuscar2").onclick = () => abrirBuscar();
  $("estFav2").onclick = () => abrirFavoritos();
}

/* ---------- versículo del día ---------- */
const DIA = ["juan-3-16", "salmos-23-1", "proverbios-3-5", "isaias-40-31", "filipenses-4-13", "romanos-8-28", "jeremias-29-11", "mateo-11-28",
  "josue-1-9", "salmos-46-1", "isaias-41-10", "juan-14-6", "romanos-12-2", "2corintios-5-17", "hebreos-11-1", "salmos-119-105",
  "mateo-6-33", "galatas-5-22", "1juan-4-8", "lamentaciones-3-22", "miqueas-6-8", "salmos-27-1", "juan-8-32", "efesios-2-8",
  "1corintios-13-4", "santiago-1-5", "salmos-91-1", "deuteronomio-31-6", "mateo-5-9", "juan-1-1", "apocalipsis-21-4"];
async function versiculoDelDia() {
  const lema = document.querySelector(".escena") || document.querySelector(".lema-portada"); if (!lema) return;
  const hoy = new Date(), n = Math.floor((hoy - new Date(hoy.getFullYear(), 0, 0)) / 864e5);
  for (let i = 0; i < 3; i++) {
    const [id, c, v] = (s => { const m = s.match(/^(.+)-(\d+)-(\d+)$/); return [m[1], +m[2], m[3]]; })(DIA[(n + i) % DIA.length]);
    if (!B().indice().some(b => b.id === id)) continue;
    try {
      const d = await libroDatos(id), ve = d.caps[c - 1].versos.find(x => String(x.v) === v); if (!ve) continue;
      const t = textoVerso(ve, !!ve.m); if (!t) continue;
      const caja = document.createElement("aside"); caja.className = "vdia"; caja.setAttribute("aria-label", "Versículo del día");
      caja.innerHTML = `<h3>Versículo del día</h3><p>«${esc(t)}» <a href="#${esc(id)}-${c}" data-v="${esc(v)}">— ${esc(d.nombre)} ${c}:${esc(v)}</a></p>`;
      caja.querySelector("a").onclick = e => { e.preventDefault(); B().ir(`${d.nombre} ${c}:${v}`); };
      lema.insertAdjacentElement("afterend", caja);
      return;
    } catch (_) {}
  }
}
// espera a que la Biblia cargue su índice
(function esperar(t) { if (B() && B().indice && B().indice()) { versiculoDelDia(); } else if (t < 100) setTimeout(() => esperar(t + 1), 100); })(0);
})();
