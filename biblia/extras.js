/* Biblia Rollo y Códice — herramientas de la portada:
   🗺️ Mapas bíblicos comparados (tierras bíblicas ↔ hoy)
   🌳 Buscar descendencia (personajes de la A a la Z, origen completo y descendientes)
   📖 Diccionario de los idiomas originales (hebreo, arameo y griego)
   Usa window.Biblia (definido en index.html) para abrir pasajes y leer las palabras originales. */
(() => {
"use strict";
const $ = id => document.getElementById(id);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const sinTildes = s => String(s).normalize("NFD").replace(/[̀-֑ͯ-ׇ]/g, "").toLowerCase();
const VD = (window.Biblia && window.Biblia.version) || "1";
const cargar = {};
const json = url => cargar[url] || (cargar[url] = fetch(url + "?v=" + VD).then(r => { if (!r.ok) throw new Error(url); return r.json(); }));
const leerRef = ref => {   // «Génesis 11:31; 12:4» → abre Génesis 11:31
  const r = String(ref || "").split(/[;,–]/)[0].trim();
  if (!r || r === "—" || !window.Biblia) return;
  cerrar(true); window.Biblia.ir(r);
};
const enlaceRef = ref => {   // «Lucas 1:31-35; 3:23» → la segunda cita también es de Lucas
  if (!ref || ref === "—") return "";
  let libro = "";
  return String(ref).split(";").map(x => x.trim()).filter(Boolean).map(x => {
    const m = x.match(/^((?:\d\s)?[^\d]+?)\s+\d/); if (m) libro = m[1];
    const completa = m || !libro ? x : libro + " " + x;
    return `<a href="#" class="ref" data-ref="${esc(completa)}">${esc(x)}</a>`;
  }).join("; ");
};

/* ---------------- Panel ---------------- */
const panel = $("panel"), cuerpo = $("panelCuerpo"), titulo = $("panelTitulo");
let abierto = null;
function abrir(nombre, extra) {
  const p = PANELES[nombre]; if (!p) return;
  abierto = nombre;
  titulo.textContent = p.titulo;
  cuerpo.innerHTML = `<p class="cargando">Cargando…</p>`;
  panel.hidden = false; document.body.classList.add("con-panel");
  try { history.pushState({ panel: nombre }, "", "#" + nombre); } catch (e) {}
  panel.scrollTop = 0;
  p.mostrar(extra).catch(err => { cuerpo.innerHTML = `<p class="cargando">No se pudo cargar. ${esc(err.message)}</p>`; });
  setTimeout(() => $("panelCerrar").focus(), 50);
}
function cerrar(sinHistoria) {
  if (panel.hidden) return;
  panel.hidden = true; document.body.classList.remove("con-panel"); abierto = null;
  if (!sinHistoria && history.state && history.state.panel) { try { history.back(); } catch (e) {} }
}
$("panelCerrar").onclick = () => cerrar();
addEventListener("popstate", () => { if (!panel.hidden) cerrar(true); });
addEventListener("keydown", e => { if (e.key === "Escape" && !panel.hidden) cerrar(); });
document.querySelectorAll("[data-panel]").forEach(b => b.addEventListener("click", () => abrir(b.dataset.panel)));
panel.addEventListener("click", e => {
  const a = e.target.closest("a.ref"); if (a) { e.preventDefault(); leerRef(a.dataset.ref); return; }
  const g = e.target.closest("[data-persona]"); if (g && abierto !== "descendencia") { e.preventDefault(); abrir("descendencia", g.dataset.persona); return; }
  const d = e.target.closest("[data-palabra]"); if (d && abierto !== "diccionario") { e.preventDefault(); abrir("diccionario", d.dataset.palabra); }
});

/* ======================= 🗺️ MAPAS ======================= */
const MAPAS = { datos: null, actual: 0, zoom: 1, vista: "antes", sel: null };
async function mostrarMapas() {
  MAPAS.datos = MAPAS.datos || await json("datos/mapas.json");
  const M = MAPAS.datos.mapas;
  cuerpo.innerHTML = `
    <p class="intro">Cada lugar está en su posición real. A la izquierda, la tierra como se llamaba en tiempos bíblicos; a la derecha, el mismo lugar <b>hoy</b>, con su nombre moderno y su país. Toca un punto para compararlo.</p>
    <div class="tabs" role="tablist">${M.map((m, i) => `<button role="tab" data-m="${i}" aria-selected="${i === MAPAS.actual}">${esc(m.titulo)}</button>`).join("")}</div>
    <div class="mapa-ctrl">
      <div class="seg" id="mVista"><button data-v="antes">📜 Tiempos bíblicos</button><button data-v="hoy">🌍 Hoy</button><button data-v="ambos">Lado a lado</button></div>
      <div class="seg"><button id="mMenos" aria-label="Alejar">－</button><button id="mMas" aria-label="Acercar">＋</button></div>
    </div>
    <p class="sub-mapa" id="mSub"></p>
    <div class="mapas" id="mCaja"></div>
    <div class="tarjeta-lugar" id="mFicha" aria-live="polite"><p>Toca un lugar en el mapa o en la lista.</p></div>
    <h3 class="h-lista">Lugares de este mapa</h3>
    <div class="chips" id="mLista"></div>
    <p class="fuente">${esc(MAPAS.datos.fuente)} Nombres modernos y países según su ubicación actual.</p>`;
  if (MAPAS.vista === "antes" && innerWidth >= 900) MAPAS.vista = "ambos";
  cuerpo.querySelectorAll(".tabs button").forEach(b => b.onclick = () => { MAPAS.actual = +b.dataset.m; MAPAS.sel = null; pintarMapas(); });
  $("mVista").querySelectorAll("button").forEach(b => b.onclick = () => { MAPAS.vista = b.dataset.v; pintarMapas(); });
  $("mMas").onclick = () => { MAPAS.zoom = Math.min(4, MAPAS.zoom * 1.4); pintarMapas(true); };
  $("mMenos").onclick = () => { MAPAS.zoom = Math.max(1, MAPAS.zoom / 1.4); pintarMapas(true); };
  pintarMapas();
}
const IMPORTANTES = new Set(["Jerusalén","Belén","Nazaret","Capernaúm","Babilonia","Roma","Antioquía de Siria","Atenas","Éfeso","Corinto",
  "Ur de los caldeos","Nínive","Damasco","Monte Sinaí","Menfis","Tarso","Harán","Jericó"]);
const COLORES = ["#f2d7a7","#cfe3b4","#f5c6b8","#d6d0ee","#f7e39c","#bfe1dc","#e8c7de","#d9e6a6","#f3cfa0","#c9d9f0","#e4d4b4","#f0bfc8"];
const COLOR_FIJO = {"Israel":"#f3cfa0","Palestina":"#bfe1dc","Jordania":"#f7e39c","Líbano":"#c9d9f0","Siria":"#e8c7de","Egipto":"#d9e6a6",
  "Turquía":"#f5c6b8","Irak":"#cfe3b4","Irán":"#d6d0ee","Arabia Saudita":"#f2d7a7","Kuwait":"#f0bfc8","Chipre":"#f7e39c","Grecia":"#c9d9f0",
  "Italia":"#cfe3b4","Libia":"#e4d4b4","Sudán":"#f0bfc8","Malta":"#f5c6b8","Albania":"#f7e39c","Bulgaria":"#d9e6a6","Macedonia del Norte":"#e8c7de"};
function colorPais(n) { if (COLOR_FIJO[n]) return COLOR_FIJO[n]; let h = 0; for (const c of n) h = (h * 31 + c.charCodeAt(0)) >>> 0; return COLORES[h % COLORES.length]; }
function pintarMapas(soloZoom) {
  const m = MAPAS.datos.mapas[MAPAS.actual], caja = $("mCaja");
  cuerpo.querySelectorAll(".tabs button").forEach(b => b.setAttribute("aria-selected", +b.dataset.m === MAPAS.actual));
  $("mVista").querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", b.dataset.v === MAPAS.vista));
  $("mSub").textContent = m.sub;
  const vistas = MAPAS.vista === "ambos" ? ["antes", "hoy"] : [MAPAS.vista];
  const previo = [...caja.querySelectorAll(".mapa-scroll")].map(s => [s.scrollLeft / (s.scrollWidth || 1), s.scrollTop / (s.scrollHeight || 1)])[0];
  caja.className = "mapas" + (vistas.length === 2 ? " dos" : "");
  caja.innerHTML = vistas.map(v => `<figure class="mapa ${v}"><figcaption>${v === "antes" ? "📜 En tiempos bíblicos" : "🌍 Hoy"}</figcaption><div class="mapa-scroll"></div></figure>`).join("");
  caja.querySelectorAll(".mapa").forEach((fig, i) => {
    const sc = fig.querySelector(".mapa-scroll"), anchoPx = sc.clientWidth * MAPAS.zoom;
    sc.innerHTML = svgMapa(m, vistas[i], anchoPx);
    const svg = sc.querySelector("svg"); svg.style.width = (MAPAS.zoom * 100) + "%";
    if (previo) { sc.scrollLeft = previo[0] * sc.scrollWidth; sc.scrollTop = previo[1] * sc.scrollHeight; }
  });
  // sincronizar el desplazamiento de los dos mapas
  const scs = [...caja.querySelectorAll(".mapa-scroll")];
  if (scs.length === 2) scs.forEach((s, i) => s.addEventListener("scroll", () => { const o = scs[1 - i]; if (Math.abs(o.scrollLeft - s.scrollLeft) > 1) o.scrollLeft = s.scrollLeft; if (Math.abs(o.scrollTop - s.scrollTop) > 1) o.scrollTop = s.scrollTop; }));
  caja.querySelectorAll("[data-l]").forEach(g => g.addEventListener("click", () => elegirLugar(+g.dataset.l)));
  if (!soloZoom) {
    const orden = m.lugares.map((l, i) => [l, i]).sort((a, b) => a[0].n.localeCompare(b[0].n, "es"));
    $("mLista").innerHTML = orden.map(([l, i]) => `<button data-li="${i}">${esc(l.n)} <small>→ ${esc(l.hoy.split(",")[0].split("(")[0].trim())}</small></button>`).join("");
    $("mLista").querySelectorAll("button").forEach(b => b.onclick = () => elegirLugar(+b.dataset.li, true));
  }
  if (MAPAS.sel != null) elegirLugar(MAPAS.sel, false, true);
}
function svgMapa(m, vista, anchoPx) {
  const W = m.w, H = m.h, k = W / Math.max(anchoPx, 200);   // unidades del mapa por píxel de pantalla
  const fs = 12.5 * k, fsR = 13 * k, fsP = 12 * k, r = 4.2 * k;
  const antes = vista === "antes";
  let s = `<svg viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="${esc(m.titulo)} — ${antes ? "en tiempos bíblicos" : "hoy"}">`;
  s += `<defs><pattern id="pap${vista}" width="${60*k}" height="${60*k}" patternUnits="userSpaceOnUse"><rect width="100%" height="100%" fill="${antes ? "#ead7ac" : "#f4efe6"}"/>${antes ? `<circle cx="${12*k}" cy="${18*k}" r="${9*k}" fill="#e2cc9a" opacity=".5"/><circle cx="${44*k}" cy="${40*k}" r="${13*k}" fill="#f1e2bd" opacity=".45"/>` : ""}</pattern></defs>`;
  s += `<rect width="${W}" height="${H}" fill="${antes ? "#a9c6c3" : "#a8d3ee"}"/>`;
  // tierra
  for (const p of m.paises) s += `<path d="${p.d}" fill="${antes ? `url(#pap${vista})` : colorPais(p.n)}" stroke="${antes ? "#ead7ac" : "#fff"}" stroke-width="${antes ? 1.2 * k : 1.3 * k}" stroke-linejoin="round"/>`;
  for (const l of m.lagos) s += `<path d="${l}" fill="${antes ? "#a9c6c3" : "#a8d3ee"}" stroke="${antes ? "#6f8f8a" : "#5d9cc4"}" stroke-width="${0.8*k}"/>`;
  for (const rio of m.rios) s += `<path d="${rio.d}" fill="none" stroke="${antes ? "#5f8e8c" : "#4a8fc0"}" stroke-width="${2.2*k}" stroke-linecap="round" stroke-linejoin="round"/>`;
  // nombres de regiones y aguas
  const textos = [];
  const etiqueta = (x, y, t, est) => textos.push({ x, y, t, est });
  const aguas = antes ? m.aguas : m.aguasHoy;
  for (const a of aguas) etiqueta(a.x, a.y, a.n, "agua");
  if (antes) for (const g of m.regiones) etiqueta(g.x, g.y, g.n, "region");
  else for (const g of m.hoy) etiqueta(g.x, g.y, g.n, "pais");
  const cajas = [], solapa = b => cajas.some(c => b[0] < c[2] && b[2] > c[0] && b[1] < c[3] && b[3] > c[1]);
  const puntos = m.lugares.map((l, i) => ({ l, i, imp: IMPORTANTES.has(l.n) })).sort((a, b) => b.imp - a.imp);
  for (const { l } of puntos) cajas.push([l.x - r * 1.4, l.y - r * 1.4, l.x + r * 1.4, l.y + r * 1.4]);
  const posLabel = {};
  const ubicar = ({ l, i }, forzar) => {
    const nombre = antes ? l.n : l.hoy.split(/[,(]/)[0].trim().replace(/^Ruinas (de |junto a |cerca de |en )?/i, "");
    const w = nombre.length * fsP * .56, h = fsP;
    const pos = [[r * 1.8, h * .35, "start"], [-r * 1.8, h * .35, "end"], [0, -r * 2, "middle"], [0, r * 2 + h * .8, "middle"]];
    for (const [dx, dy, a] of pos) {
      const x0 = a === "start" ? l.x + dx : a === "end" ? l.x + dx - w : l.x - w / 2;
      const b = [x0, l.y + dy - h, x0 + w, l.y + dy + h * .25];
      if (b[0] > 2 && b[2] < W - 2 && b[1] > 2 && b[3] < H - 2 && (forzar || !solapa(b))) { posLabel[i] = [dx, dy, a, nombre]; cajas.push(b); return; }
    }
  };
  for (const pt of puntos) if (pt.imp) ubicar(pt, false);
  for (const pt of puntos) if (pt.imp && !posLabel[pt.i]) ubicar(pt, true);
  for (const t of textos) {
    const f = t.est === "region" ? fsR : t.est === "pais" ? fsR * 1.05 : fs * 1.02;
    const w = t.t.length * f * (t.est === "agua" ? .5 : .68), h = f * 1.1;
    cajas.push([t.x - w / 2, t.y - h, t.x + w / 2, t.y + h * .2]);
    const estilo = t.est === "agua" ? `fill="${antes ? "#3f6764" : "#2f6d97"}" font-style="italic"` :
                   t.est === "region" ? `fill="#7a4f1d" letter-spacing="${f*.18}" font-weight="700"` : `fill="#5a5146" letter-spacing="${f*.12}" font-weight="700"`;
    s += `<text x="${t.x}" y="${t.y}" font-size="${f}" text-anchor="middle" ${estilo} opacity="${t.est === "agua" ? .9 : .82}" class="mt">${esc(t.t)}</text>`;
  }
  // lugares: punto siempre; nombre donde haya espacio (los demás se ven al tocar o al acercar)
  for (const pt of puntos) if (!pt.imp) ubicar(pt, false);
  let marcas = "";
  for (const { l, i } of puntos) {
    const ok = posLabel[i], nombre = ok && ok[3];
    marcas += `<g class="lugar" data-l="${i}" tabindex="0" role="button" aria-label="${esc(l.n)} — hoy: ${esc(l.hoy)}">
      <circle cx="${l.x}" cy="${l.y}" r="${r * 2.6}" fill="transparent"/>
      <circle cx="${l.x}" cy="${l.y}" r="${r}" fill="${antes ? "#8a3b12" : "#c0392b"}" stroke="#fff" stroke-width="${1.4*k}" class="pt"/>
      ${ok ? `<text x="${l.x + ok[0]}" y="${l.y + ok[1]}" font-size="${fsP}" text-anchor="${ok[2]}" class="nl" fill="${antes ? "#3b2410" : "#222"}" stroke="${antes ? "#f2e4c2" : "#fff"}" stroke-width="${3*k}" paint-order="stroke" stroke-linejoin="round">${esc(nombre)}</text>` : ""}
    </g>`;
  }
  return s + marcas + `</svg>`;
}
function elegirLugar(i, desdeLista, sinMover) {
  const m = MAPAS.datos.mapas[MAPAS.actual], l = m.lugares[i]; if (!l) return;
  MAPAS.sel = i;
  $("mCaja").querySelectorAll(".lugar").forEach(g => g.classList.toggle("activo", +g.dataset.l === i));
  $("mFicha").innerHTML = `<div class="comp"><div><small>📜 En tiempos bíblicos</small><b>${esc(l.n)}</b></div><div class="flecha">→</div><div><small>🌍 Hoy</small><b>${esc(l.hoy)}</b><span class="pais">${esc(l.pais)}</span></div></div>
    ${l.nota ? `<p>${esc(l.nota)}</p>` : ""}${l.ref && l.ref !== "—" ? `<p class="refs">📖 ${enlaceRef(l.ref)}</p>` : ""}
    <p class="coord">${l.lat.toFixed(3)}° N, ${l.lon.toFixed(3)}° E</p>`;
  if (desdeLista && !sinMover) {
    $("mCaja").querySelectorAll(".mapa-scroll").forEach(sc => {
      const svg = sc.querySelector("svg"), fx = l.x / m.w, fy = l.y / m.h;
      sc.scrollTo({ left: fx * svg.clientWidth - sc.clientWidth / 2, top: fy * svg.clientHeight - sc.clientHeight / 2, behavior: "smooth" });
    });
    $("mCaja").scrollIntoView({ block: "nearest", behavior: "smooth" });
  }
}

/* ======================= 🌳 DESCENDENCIA ======================= */
const GEN = { datos: null, por: null, hijos: null };
function prepararGen(d) {
  const por = {}, hijos = {};
  for (const p of d.personas) { por[p.id] = p; }
  for (const p of d.personas) for (const r of [p.p, p.m]) if (r) (hijos[r] = hijos[r] || []).push(p.id);
  GEN.datos = d; GEN.por = por; GEN.hijos = hijos;
}
const nombreCorto = p => p.n;
async function mostrarDescendencia(id) {
  if (!GEN.datos) prepararGen(await json("datos/genealogia.json"));
  const lista = GEN.datos.personas.slice().sort((a, b) => a.n.localeCompare(b.n, "es"));
  const letras = [...new Set(lista.map(p => sinTildes(p.n)[0].toUpperCase()))];
  cuerpo.innerHTML = `
    <p class="intro">Busca un personaje y verás su <b>origen completo</b> (de padre en padre, hasta Adán cuando la Biblia lo registra) y toda su <b>descendencia</b>. ${lista.length} personajes, con sus citas bíblicas.</p>
    <div class="buscar"><input id="gBuscar" type="search" placeholder="Escribe un nombre: Abraham, David, Rut, Jesús…" aria-label="Buscar personaje" autocomplete="off"></div>
    <div class="letras" id="gLetras">${letras.map(l => `<button data-letra="${l}">${l}</button>`).join("")}</div>
    <div class="gen-cols"><ol class="lista-personas" id="gLista"></ol><div class="ficha-persona" id="gFicha"><p class="vacio">Elige un personaje de la lista.</p></div></div>`;
  const pintarLista = q => {
    q = sinTildes(q || "").trim();
    const f = lista.filter(p => !q || sinTildes(p.n).includes(q) || p.otros.some(o => sinTildes(o).includes(q)));
    let ult = "";
    $("gLista").innerHTML = f.map(p => {
      const l = sinTildes(p.n)[0].toUpperCase(), cab = l !== ult ? `<li class="gen-cab" id="gl-${l}">${l}</li>` : ""; ult = l;
      return cab + `<li><button data-id="${p.id}">${esc(p.n)}${p.otros.length ? ` <small>(${esc(p.otros.join(", "))})</small>` : ""}</button></li>`;
    }).join("") || `<li class="vacio">No se encontró «${esc(q)}».</li>`;
    $("gLista").querySelectorAll("button[data-id]").forEach(b => b.onclick = () => fichaPersona(b.dataset.id, true));
  };
  $("gBuscar").addEventListener("input", e => pintarLista(e.target.value));
  $("gBuscar").addEventListener("keydown", e => { if (e.key === "Enter") { const b = $("gLista").querySelector("button[data-id]"); if (b) b.click(); } });
  $("gLetras").querySelectorAll("button").forEach(b => b.onclick = () => { $("gBuscar").value = ""; pintarLista(""); const c = $("gl-" + b.dataset.letra); if (c) c.scrollIntoView({ block: "start", behavior: "smooth" }); });
  pintarLista("");
  $("gFicha").addEventListener("click", e => { const b = e.target.closest("[data-ver]"); if (b) { e.preventDefault(); fichaPersona(b.dataset.ver, true); } });
  if (id) {
    const p = buscarPersona(id);
    if (p) fichaPersona(p.id, true);
    else { $("gBuscar").value = id; pintarLista(id); $("gFicha").innerHTML = `<p class="vacio">«${esc(id)}» todavía no está en el árbol de familias. Prueba con otro nombre de la lista.</p>`; }
  }
}
function buscarPersona(q) {
  if (GEN.por[q]) return GEN.por[q];
  const s = sinTildes(q).split(/[,:(«]/)[0].trim();
  return GEN.datos.personas.find(p => sinTildes(p.n) === s) || GEN.datos.personas.find(p => sinTildes(p.n).split(",")[0] === s) ||
         GEN.datos.personas.find(p => p.otros.some(o => sinTildes(o) === s));
}
const enlaceP = id => { const p = GEN.por[id]; return p ? `<a href="#" data-ver="${p.id}">${esc(p.n)}</a>` : ""; };
function fichaPersona(id, mover) {
  const p = GEN.por[id]; if (!p) return;
  // origen: de padre en padre (o de madre si no hay padre)
  const linea = []; let x = p;
  while (x) { linea.unshift(x); x = GEN.por[x.p] || (x.p ? null : GEN.por[x.m]); if (linea.length > 120) break; }
  const hermanos = [...new Set([...(GEN.hijos[p.p] || []), ...(GEN.hijos[p.m] || [])])].filter(h => h !== p.id);
  const hijos = GEN.hijos[p.id] || [];
  const contar = i => { let n = 0; const vis = new Set(), pila = [...(GEN.hijos[i] || [])]; while (pila.length) { const h = pila.pop(); if (vis.has(h)) continue; vis.add(h); n++; pila.push(...(GEN.hijos[h] || [])); } return n; };
  const arbol = (i, nivel) => {
    const hs = GEN.hijos[i] || []; if (!hs.length) return "";
    return `<ul>${hs.map(h => { const q = GEN.por[h], n = contar(h);
      return `<li>${enlaceP(h)}${q.m && GEN.por[q.m] && q.m !== i && q.p === i ? ` <small>(madre: ${esc(GEN.por[q.m].n)})</small>` : ""}${n ? (nivel < 3 ? arbol(h, nivel + 1) : ` <small>… y ${n} descendiente${n > 1 ? "s" : ""} más</small>`) : ""}</li>`; }).join("")}</ul>`;
  };
  const dic = window.Biblia && window.Biblia.buscarPalabra ? window.Biblia.buscarPalabra(p.n.split(",")[0]) : null;
  const total = contar(p.id);
  $("gFicha").innerHTML = `
    <h3>${esc(p.n)}</h3>
    ${p.otros.length ? `<p class="alias">También: ${esc(p.otros.join(", "))}</p>` : ""}
    ${dic ? `<p class="orig-nombre"><abbr>${esc(dic.ab)}</abbr> <bdi>${esc(dic.o)}</bdi> (${esc(dic.tr)}) <a href="#" data-palabra="${esc(dic.k)}">ver en el diccionario</a></p>` : ""}
    ${p.nota ? `<p>${esc(p.nota)}</p>` : ""}
    ${p.ref && p.ref !== "—" ? `<p class="refs">📖 ${enlaceRef(p.ref)}</p>` : ""}
    <dl class="familia">
      ${p.p ? `<dt>Padre</dt><dd>${enlaceP(p.p)}</dd>` : ""}${p.m ? `<dt>Madre</dt><dd>${enlaceP(p.m)}</dd>` : ""}
      ${p.c ? `<dt>${p.s === "f" ? "Esposo" : "Esposa"}${p.c.length > 1 ? "s" : ""}</dt><dd>${p.c.map(enlaceP).join(", ")}</dd>` : ""}
      ${hermanos.length ? `<dt>Hermanos</dt><dd>${hermanos.map(enlaceP).join(", ")}</dd>` : ""}
      ${hijos.length ? `<dt>Hijos</dt><dd>${hijos.map(enlaceP).join(", ")}</dd>` : ""}
    </dl>
    <h4>🧬 Origen completo <small>(${linea.length} generaciones registradas)</small></h4>
    <ol class="linea">${linea.map((q, i) => `<li class="${q.id === p.id ? "yo" : ""}"><span class="gen">${i + 1}</span>${q.id === p.id ? `<b>${esc(q.n)}</b>` : enlaceP(q.id)}${q.m && GEN.por[q.m] && q.p ? ` <small>· madre: ${esc(GEN.por[q.m].n)}</small>` : ""}</li>`).join("")}</ol>
    ${linea[0].id !== "adan" ? `<p class="nota-linea">La Biblia no registra más antepasados de ${esc(linea[0].n)} en esta lista.</p>` : ""}
    <h4>🌳 Descendencia ${total ? `<small>(${total} en esta lista)</small>` : ""}</h4>
    ${total ? `<div class="arbol">${arbol(p.id, 0)}</div>` : `<p class="vacio">No hay descendientes registrados en esta lista.</p>`}`;
  if (mover && innerWidth < 900) $("gFicha").scrollIntoView({ block: "start", behavior: "smooth" });
}

/* ======================= 📖 DICCIONARIO ======================= */
const DIC = { lista: null, idioma: "todos", cat: "todo", orden: "az", q: "", letra: "", max: 300 };
const IDI = { "heb.": "Hebreo", "aram.": "Arameo", "gr.": "Griego" };
const CATS = { todo: "Todo", persona: "Personajes", lugar: "Lugares", pueblo: "Pueblos", dios: "Nombres de Dios", palabra: "Palabras" };
async function prepararDic() {
  if (DIC.lista) return;
  const [C, I] = window.Biblia && window.Biblia.claves ? [window.Biblia.claves(), window.Biblia.indice()] : await Promise.all([json("datos/claves.json"), json("datos/indice.json")]);
  let LH = {}, LG = {};
  try { [LH, LG] = await Promise.all([json("datos/il/lex-h.json"), json("datos/il/lex-g.json")]); } catch (e) {}
  const ordenLibro = {}, nombreLibro = {}; I.forEach((b, i) => { ordenLibro[b.nombre] = i; nombreLibro[b.id] = b.nombre; });
  const ordenRef = pr => { const m = (pr || "").match(/^(.*) (\d+):(\d+)$/); return m && m[1] in ordenLibro ? ordenLibro[m[1]] * 1e6 + (+m[2]) * 1e3 + (+m[3]) : 1e9; };
  const lista = [], vistos = new Set();
  // 1) palabras con significado escrito a mano (las que se ven sobre el texto)
  for (const t of ["h", "g"]) for (const k in C[t]) {
    const e = C[t][k], ab = e.l || (t === "h" ? "heb." : "gr."), es = e.es || e.tr;
    const strong = t === "h" ? (k.startsWith("a") ? "H" + k.slice(1) : "H" + k) : (e.n ? "G" + e.n : "");
    if (strong) vistos.add(strong + (ab === "aram." ? "a" : ""));
    lista.push({ k: t + ":" + k, t, o: e.o, tr: e.tr, s: e.s, es, ab, c: e.c || "palabra", nv: e.nv || 0, pr: e.pr || "",
                 ob: ordenRef(e.pr), strong, busca: sinTildes([es, e.tr, e.s, e.o, strong].join(" ")) });
  }
  // 2) léxico completo de los manuscritos: todos los personajes, lugares y palabras restantes
  const CAT = { p: "persona", l: "lugar", g: "pueblo" };
  for (const [t, L] of [["h", LH], ["g", LG]]) for (const strong in L) {
    const e = L[strong], ab = t === "g" ? "gr." : e.a ? "aram." : "heb.";
    if (vistos.has(strong) || vistos.has(strong + "a")) continue;
    const c = CAT[e.t] || "palabra", glosas = (e.s || "").split(",").map(x => x.trim()).filter(Boolean);
    const es = glosas[0] || e.p || strong;
    const rm = (e.r || "").split("."), pr = rm.length === 3 && nombreLibro[rm[0]] ? `${nombreLibro[rm[0]]} ${rm[1]}:${rm[2]}` : "";
    const s2 = c === "palabra" ? (glosas.length ? "En la Biblia se traduce: " + glosas.join(", ") : "") : (e.s || "");
    const origen = e.on ? e.on.charAt(0).toUpperCase() + e.on.slice(1) + "." : "";
    lista.push({ k: "x:" + strong, t, o: e.l, tr: e.p, s: [s2, origen].filter(Boolean).join(" ") || "—", es, ab, c, nv: e.n || 0, pr,
                 ob: ordenRef(pr), strong, busca: sinTildes([es, e.p, e.s, e.l, strong].join(" ")) });
  }
  DIC.lista = lista;
}
async function mostrarDiccionario(sel) {
  await prepararDic();
  cuerpo.innerHTML = `
    <p class="intro">Todas las palabras de los manuscritos originales: <b>hebreo</b> y <b>arameo</b> (Antiguo Testamento) y <b>griego</b> (Nuevo Testamento). Personajes, lugares, pueblos y palabras bíblicas, con su pronunciación entre paréntesis, su significado u origen y dónde aparecen por primera vez.</p>
    <div class="buscar"><input id="dBuscar" type="search" placeholder="Buscar: amor, shalom, Jerusalén, lógos…" aria-label="Buscar en el diccionario" autocomplete="off"></div>
    <div class="filtros">
      <div class="seg" id="dIdioma">${["todos", "heb.", "aram.", "gr."].map(v => `<button data-v="${v}">${v === "todos" ? "Todos" : IDI[v]}</button>`).join("")}</div>
      <div class="seg" id="dCat">${Object.entries(CATS).map(([v, n]) => `<button data-v="${v}">${n}</button>`).join("")}</div>
      <div class="seg" id="dOrden"><button data-v="az">A–Z</button><button data-v="biblico">Orden bíblico</button><button data-v="orig">Alfabeto original</button></div>
    </div>
    <div class="letras" id="dLetras"></div>
    <p class="cuenta" id="dCuenta"></p>
    <ul class="lista-dic" id="dLista"></ul>
    <p class="fuente">Palabra original: diccionario de Strong (1890, dominio público). Primera aparición y número de veces: según el Códice de Leningrado (hebreo y arameo) y el copista original del Códice Sinaítico (griego).</p>`;
  const marcar = () => ["dIdioma", "dCat", "dOrden"].forEach(id => $(id).querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", b.dataset.v === ({ dIdioma: DIC.idioma, dCat: DIC.cat, dOrden: DIC.orden })[id])));
  [["dIdioma", "idioma"], ["dCat", "cat"], ["dOrden", "orden"]].forEach(([id, campo]) => $(id).querySelectorAll("button").forEach(b => b.onclick = () => { DIC[campo] = b.dataset.v; DIC.max = 300; if (campo === "orden") DIC.letra = ""; marcar(); pintarDic(); }));
  $("dBuscar").addEventListener("input", e => { DIC.q = e.target.value; DIC.max = 300; pintarDic(); });
  $("dLista").addEventListener("click", e => {
    const li = e.target.closest("li[data-k]"); if (!li || e.target.closest("a")) return;
    li.classList.toggle("abierto");
  });
  marcar();
  let abrirK = null;
  if (sel) {
    const e = DIC.lista.find(x => x.k === sel || x.strong === sel) || DIC.lista.find(x => x.strong === String(sel).replace(/a$/, ""));
    if (e) { abrirK = e.k; DIC.q = e.strong || e.es; $("dBuscar").value = DIC.q; DIC.idioma = "todos"; DIC.cat = "todo"; DIC.letra = ""; marcar(); }
  }
  pintarDic(abrirK);
}
const ordenOrig = s => sinTildes(s).replace(/[^\p{L}]/gu, "");
const letraDe = e => (sinTildes(e.es).replace(/[^\p{L}]/gu, "")[0] || "#").toUpperCase();
function pintarDic(abrirK) {
  const q = sinTildes(DIC.q).trim();
  let f = DIC.lista.filter(e => (DIC.idioma === "todos" || e.ab === DIC.idioma) && (DIC.cat === "todo" || e.c === DIC.cat) && (!q || e.busca.includes(q)));
  if (DIC.orden === "az") f.sort((a, b) => a.es.replace(/[¡¿«»]/g, "").localeCompare(b.es.replace(/[¡¿«»]/g, ""), "es") || a.ab.localeCompare(b.ab));
  else if (DIC.orden === "biblico") f.sort((a, b) => a.ob - b.ob || a.es.localeCompare(b.es, "es"));
  else f.sort((a, b) => (a.t === b.t ? 0 : a.t === "h" ? -1 : 1) || ordenOrig(a.o).localeCompare(ordenOrig(b.o), a.t === "h" ? "he" : "el"));
  // letras: filtran la lista (A, B, C…) en el orden A–Z
  const letras = DIC.orden === "az" ? [...new Set(f.map(letraDe))] : [];
  if (DIC.letra && DIC.orden === "az") f = f.filter(e => letraDe(e) === DIC.letra);
  const total = f.length, ver = f.slice(0, DIC.max);
  const cab = e => DIC.orden === "az" ? letraDe(e) : DIC.orden === "orig" ? (e.t === "h" ? "Hebreo y arameo (א–ת)" : "Griego (Α–Ω)") : (e.pr ? e.pr.replace(/ \d+:\d+$/, "") : "Sin cita");
  let ult = null;
  $("dLista").innerHTML = ver.map(e => {
    const c = cab(e); let h = "";
    if (c !== ult) { ult = c; h = `<li class="dic-cab">${esc(c)}</li>`; }
    const persona = e.c === "persona" ? `<a href="#" data-persona="${esc(e.es)}">🌳 buscar su descendencia</a>` : "";
    return h + `<li data-k="${esc(e.k)}" class="${e.k === abrirK ? "abierto" : ""}" tabindex="0">
      <div class="lin"><b class="es">${esc(e.es)}</b> <span class="ori"><abbr title="${IDI[e.ab]}">${e.ab}</abbr> <bdi>${esc(e.o)}</bdi> (${esc(e.tr)})</span></div>
      <div class="det"><p>${esc(e.s)}</p><p class="meta">${IDI[e.ab]} · ${esc(CATS[e.c])}${e.strong ? ` · Strong ${e.strong}` : ""}${e.nv ? ` · aparece ${e.nv} ${e.nv === 1 ? "vez" : "veces"}` : ""}</p>
        ${e.pr ? `<p>📖 Primera vez: <a href="#" class="ref" data-ref="${esc(e.pr)}">${esc(e.pr)}</a></p>` : ""}${persona}</div></li>`;
  }).join("") + (total > ver.length ? `<li class="mas"><button id="dMas">Mostrar más (${total - ver.length} restantes)</button></li>` : "")
    || `<li class="vacio">No se encontró «${esc(DIC.q)}».</li>`;
  $("dCuenta").textContent = `${total.toLocaleString("es")} ${total === 1 ? "palabra" : "palabras"}${DIC.letra ? " con " + DIC.letra : ""}`;
  $("dLetras").innerHTML = letras.length ? `<button data-l="" aria-pressed="${!DIC.letra}">Todas</button>` + letras.map(l => `<button data-l="${l}" aria-pressed="${DIC.letra === l}">${esc(l)}</button>`).join("") : "";
  $("dLetras").querySelectorAll("button").forEach(b => b.onclick = () => { DIC.letra = b.dataset.l; DIC.max = 300; pintarDic(); });
  const mas = $("dMas"); if (mas) mas.onclick = () => { DIC.max += 300; pintarDic(); };
  if (abrirK) { const li = $("dLista").querySelector(`li[data-k="${CSS.escape(abrirK)}"]`); if (li) setTimeout(() => li.scrollIntoView({ block: "center" }), 60); }
}

const PANELES = {
  mapas: { titulo: "🗺️ Mapas bíblicos: entonces y hoy", mostrar: mostrarMapas },
  descendencia: { titulo: "🌳 Buscar descendencia", mostrar: mostrarDescendencia },
  diccionario: { titulo: "📖 Diccionario hebreo · arameo · griego", mostrar: mostrarDiccionario },
};
// enlaces directos: …/biblia/#mapas, #descendencia, #diccionario
const h0 = location.hash.slice(1); if (PANELES[h0]) setTimeout(() => abrir(h0), 300);
window.BibliaExtras = { abrir };
})();
