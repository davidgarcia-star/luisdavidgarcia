/* Sonidos de la Biblia Rollo y Códice — suaves y finos, distintos a los de los juegos.
   Se crean en el momento con el sintetizador del navegador (Web Audio), sin archivos:
   - pasar de capítulo: roce de pergamino;   - elegir (versículo, palabra original, lista): arpa;
   - abrir una nota o tarjeta: brillo de arpa que sube; cerrar: dos notas que bajan;
   - botones: toque de madera;   - interruptores: dos notas que suben (encender) o bajan (apagar).
   Todo pasa por un eco suave de templo. Las notas son de la escala hebrea Ahavá Rabá (re, mi♭, fa♯, sol, la, si♭, do),
   la misma del instrumental. Se apagan con el interruptor «Sonidos» (se guarda en el equipo: biblia-sonidos = 0). */
(function () {
  'use strict';
  var CLAVE = 'biblia-sonidos';
  var ctx = null, salida = null, eco = null, ruido = null;
  function activo() { try { return localStorage.getItem(CLAVE) !== '0'; } catch (e) { return true; } }
  function poner(si) { try { localStorage.setItem(CLAVE, si ? '1' : '0'); } catch (e) {} }

  function iniciar() {
    if (ctx) { if (ctx.state === 'suspended') ctx.resume(); return ctx; }
    var AC = window.AudioContext || window.webkitAudioContext; if (!AC) return null;
    try { ctx = new AC(); } catch (e) { return null; }
    var comp = ctx.createDynamicsCompressor(); comp.threshold.value = -20; comp.ratio.value = 3; comp.attack.value = 0.003; comp.release.value = 0.2;
    salida = ctx.createGain(); salida.gain.value = 0.55;
    salida.connect(comp); comp.connect(ctx.destination);
    // eco de templo: respuesta al impulso de 1,9 s hecha con ruido que se apaga poco a poco (izquierda y derecha distintas)
    var sr = ctx.sampleRate, n = Math.floor(sr * 1.9), ir = ctx.createBuffer(2, n, sr);
    for (var c = 0; c < 2; c++) {
      var d = ir.getChannelData(c);
      for (var i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / n, 3.4) * Math.min(1, i / (sr * 0.015));
    }
    eco = ctx.createConvolver(); eco.buffer = ir;
    var ecoVol = ctx.createGain(); ecoVol.gain.value = 0.28;
    var ecoFiltro = ctx.createBiquadFilter(); ecoFiltro.type = 'lowpass'; ecoFiltro.frequency.value = 5200;
    eco.connect(ecoFiltro); ecoFiltro.connect(ecoVol); ecoVol.connect(salida);
    // ruido para el pergamino
    var m = Math.floor(sr * 0.6); ruido = ctx.createBuffer(1, m, sr);
    var r = ruido.getChannelData(0), ult = 0;
    for (var k = 0; k < m; k++) { ult = 0.6 * ult + 0.4 * (Math.random() * 2 - 1); r[k] = ult; }  // ruido algo más grave que el blanco
    return ctx;
  }
  function conEco(nodo, seco, mojado, pan) {
    var p = ctx.createStereoPanner ? ctx.createStereoPanner() : null;
    var g1 = ctx.createGain(); g1.gain.value = seco;
    var g2 = ctx.createGain(); g2.gain.value = mojado;
    if (p) { p.pan.value = pan || 0; nodo.connect(p); p.connect(g1); p.connect(g2); } else { nodo.connect(g1); nodo.connect(g2); }
    g1.connect(salida); g2.connect(eco);
  }
  // nota de arpa: parciales con caída distinta (los agudos se apagan antes) y un leve ataque de uña
  function arpa(t, f, vol, dur, pan) {
    var g = ctx.createGain(); g.gain.value = 1; conEco(g, 0.85, 0.55, pan);
    var parciales = [[1, 1, 1], [2, 0.42, 0.55], [3, 0.2, 0.4], [4, 0.1, 0.28], [5.02, 0.05, 0.2]];
    parciales.forEach(function (p) {
      var o = ctx.createOscillator(), e = ctx.createGain();
      o.type = 'sine'; o.frequency.value = f * p[0];
      var a = vol * p[1], d = dur * p[2];
      e.gain.setValueAtTime(0.0001, t); e.gain.exponentialRampToValueAtTime(a, t + 0.004);
      e.gain.exponentialRampToValueAtTime(0.0001, t + d);
      o.connect(e); e.connect(g); o.start(t); o.stop(t + d + 0.05);
    });
    // uña: un golpecito de ruido muy corto y agudo
    var s = ctx.createBufferSource(); s.buffer = ruido;
    var bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = Math.min(9000, f * 6); bp.Q.value = 1.2;
    var eg = ctx.createGain(); eg.gain.setValueAtTime(vol * 0.35, t); eg.gain.exponentialRampToValueAtTime(0.0001, t + 0.03);
    s.connect(bp); bp.connect(eg); eg.connect(g); s.start(t, Math.random() * 0.3, 0.05);
  }
  var NOTA = { re4: 293.66, mib4: 311.13, fas4: 369.99, sol4: 392, la4: 440, sib4: 466.16, do5: 523.25, re5: 587.33, mib5: 622.25, fas5: 739.99, la5: 880, re6: 1174.66, sol3: 196, re3: 146.83 };

  var SON = {
    toque: function (t) { // madera: tono corto que baja + clic
      var o = ctx.createOscillator(), e = ctx.createGain();
      o.type = 'sine'; o.frequency.setValueAtTime(560, t); o.frequency.exponentialRampToValueAtTime(330, t + 0.06);
      e.gain.setValueAtTime(0.0001, t); e.gain.exponentialRampToValueAtTime(0.22, t + 0.003); e.gain.exponentialRampToValueAtTime(0.0001, t + 0.11);
      o.connect(e); conEco(e, 0.9, 0.25, 0); o.start(t); o.stop(t + 0.15);
      var s = ctx.createBufferSource(); s.buffer = ruido;
      var bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = 2600; bp.Q.value = 2;
      var eg = ctx.createGain(); eg.gain.setValueAtTime(0.09, t); eg.gain.exponentialRampToValueAtTime(0.0001, t + 0.025);
      s.connect(bp); bp.connect(eg); conEco(eg, 0.8, 0.1, 0); s.start(t, Math.random() * 0.4, 0.04);
    },
    elegir: function (t) { arpa(t, NOTA.la4, 0.16, 1.4, -0.2); arpa(t + 0.07, NOTA.re5, 0.14, 1.6, 0.2); },
    abrir: function (t) { arpa(t, NOTA.re5, 0.1, 1.2, -0.3); arpa(t + 0.05, NOTA.fas5, 0.09, 1.3, 0); arpa(t + 0.1, NOTA.la5, 0.08, 1.6, 0.3); },
    cerrar: function (t) { arpa(t, NOTA.la4, 0.11, 0.9, 0.2); arpa(t + 0.07, NOTA.re4, 0.11, 1.1, -0.2); },
    encender: function (t) { arpa(t, NOTA.sol4, 0.13, 1.0, -0.2); arpa(t + 0.06, NOTA.re5, 0.13, 1.3, 0.2); },
    apagar: function (t) { arpa(t, NOTA.re5, 0.11, 0.8, 0.2); arpa(t + 0.06, NOTA.sol4, 0.11, 1.0, -0.2); },
    pagina: function (t) { // pergamino: soplo de ruido cuyo filtro baja y cruza de un lado al otro, con un segundo roce
      [[0, 0.32, 3200, 750, -0.6, 0.6], [0.11, 0.18, 2400, 900, 0.5, -0.3]].forEach(function (x) {
        var s = ctx.createBufferSource(); s.buffer = ruido;
        var bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.Q.value = 0.7;
        bp.frequency.setValueAtTime(x[2], t + x[0]); bp.frequency.exponentialRampToValueAtTime(x[3], t + x[0] + 0.3);
        var hp = ctx.createBiquadFilter(); hp.type = 'highpass'; hp.frequency.value = 300;
        var e = ctx.createGain();
        e.gain.setValueAtTime(0.0001, t + x[0]); e.gain.exponentialRampToValueAtTime(x[1], t + x[0] + 0.035); e.gain.exponentialRampToValueAtTime(0.0001, t + x[0] + 0.34);
        var p = ctx.createStereoPanner ? ctx.createStereoPanner() : null;
        s.connect(bp); bp.connect(hp); hp.connect(e);
        if (p) { p.pan.setValueAtTime(x[4], t + x[0]); p.pan.linearRampToValueAtTime(x[5], t + x[0] + 0.3); e.connect(p); conEco(p, 0.9, 0.35, 0); } else conEco(e, 0.9, 0.35, 0);
        s.start(t + x[0], Math.random() * 0.2, 0.4);
      });
      arpa(t + 0.16, NOTA.re4, 0.05, 1.2, 0); // un toque grave muy suave al asentarse la página
    }
  };
  var ultimo = 0;
  function sonar(nombre) {
    if (!activo() || !SON[nombre]) return;
    if (!iniciar()) return;
    var ahora = ctx.currentTime;
    if (ahora - ultimo < 0.04) return; // no encimar dos sonidos del mismo toque
    ultimo = ahora;
    try { SON[nombre](ahora + 0.005); } catch (e) {}
  }

  // ---- cuándo suena cada uno (en todas las páginas de la Biblia)
  document.addEventListener('click', function (e) {
    var el = e.target.closest && e.target.closest('button, a[href], summary, .il, .clave, .arc, [role=button], .tarjeta-lista li, li[data-id], .letras button');
    if (!el || el.disabled) return;
    if (el.closest('#flechaAnt, #flechaSig, #ant, #sig')) return sonar('pagina');
    if (el.matches('summary')) return sonar(el.parentElement && el.parentElement.open ? 'cerrar' : 'abrir');
    if (el.matches('.il, .clave, .arc')) return sonar('elegir');
    if (el.closest('#tarjeta') && el.matches('button')) return sonar('cerrar');
    if (el.matches('a[href]') && !el.matches('[data-ir], [data-dic]')) return sonar('toque');
    if (el.matches('[data-ir], [data-dic]')) return sonar('abrir');
    sonar('toque');
  }, true);
  document.addEventListener('change', function (e) {
    var t = e.target; if (!t || !t.matches) return;
    if (t.id === 'chkSonidos') { poner(t.checked); if (t.checked) sonar('encender'); return; }
    if (t.matches('input[type=checkbox]')) return sonar(t.checked ? 'encender' : 'apagar');
    if (t.matches('#selCap, #selLibro')) return sonar('pagina');
    if (t.matches('select')) return sonar('elegir');
  }, true);
  window.BibliaSonidos = { sonar: sonar, activo: activo, poner: poner };
})();
