/* Biblia Rollo y Códice — herramientas de la portada:
   🌳 Buscar descendencia (personajes de la A a la Z, origen completo y descendientes)
   🗺️ Mapas y 📖 Diccionario: abren sus páginas propias (mapas.html y diccionario.html)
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
  if (nombre === "mapas") { location.href = "mapas.html"; return; }
  if (nombre === "diccionario") { const k = aStrong(extra); location.href = "diccionario.html" + (k ? "#" + k : ""); return; }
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

/* 🗺️ Mapas y 📖 Diccionario: tienen su propia página a pantalla completa (mapas.html y diccionario.html) */
function aStrong(k) {
  k = String(k || "");
  if (/^[HG]\d+$/i.test(k)) return k.toUpperCase();
  const m = k.match(/^(h|g|x):(.+)$/); if (!m) return "";
  if (m[1] === "x") return m[2];
  if (m[1] === "h") return "H" + m[2].replace(/^a/, "");
  const C = window.Biblia && window.Biblia.claves && window.Biblia.claves();
  const e = C && C.g && C.g[m[2]]; return e && e.n ? "G" + e.n : "";
}
const PANELES = {
  descendencia: { titulo: "🌳 Buscar descendencia", mostrar: mostrarDescendencia },
};
// enlaces directos: …/biblia/#mapas, #descendencia, #diccionario
const h0 = location.hash.slice(1); if (PANELES[h0] || h0 === "mapas" || h0 === "diccionario") setTimeout(() => abrir(h0), h0 === "descendencia" ? 300 : 0);
window.BibliaExtras = { abrir };
})();
