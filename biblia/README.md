# Biblia Rollo y Códice

**Extraída de los manuscritos más antiguos:** Códice Sinaítico, papiros griegos, Códice de Leningrado y Rollos del Mar Muerto.

Una obra de MIPROAA — Ministerio Profético Ardiendo por el Avivamiento. Creada por Luis David Esteban García.

🌐 https://davidgarcia-star.github.io/luisdavidgarcia/biblia/

## Dos versiones

| Versión | Qué es |
|---|---|
| **Lenguaje moderno** | Traducción nueva al español de hoy, hecha directamente de los manuscritos. Se completa capítulo por capítulo (ya están Génesis 1, Salmo 23 y Juan 1–3). Mientras un capítulo no está listo, se muestra la versión antigua. |
| **Lenguaje antiguo** | Reina-Valera 1909 (dominio público, ortografía actualizada). En el Nuevo Testamento está **corregida según el Códice Sinaítico**. |

## La regla principal: en el Nuevo Testamento manda el Códice Sinaítico

- La versión moderna se traduce del texto del **copista original** del Códice Sinaítico (siglo IV). Solo donde ese copista se saltó palabras por descuido (y la frase queda incompleta) se toman de los papiros más antiguos y del corrector, siempre con una nota.
- En la versión antigua, los **versículos** que no están en el Sinaítico (por ejemplo Mateo 17:21, Marcos 16:9-20, Juan 7:53 – 8:11, Hechos 8:37) salen del texto y se muestran aparte, cerrados.
- Las **frases** que la Reina-Valera tomó de manuscritos posteriores se corrigieron según el Sinaítico en 64 versículos. Lo que decía la Reina-Valera queda en la nota (†). Cada corrección se comprueba antes con los datos del manuscrito (`herramientas/variantes.py`).
- Pendiente: en unos 250 versículos de la versión antigua quedan diferencias pequeñas (por ejemplo, la Reina-Valera dice «Jesús» donde el Sinaítico dice «él»). La versión moderna ya no tiene esas diferencias.

## Antiguo Testamento

Texto hebreo del Códice de Leningrado (año 1008), comparado en las notas con los Rollos del Mar Muerto y la Septuaginta.

## En cada capítulo

- Arriba se indica el idioma original y el manuscrito de donde viene.
- En las palabras clave (espíritu, alma, gracia, pacto, fe…) aparece encima la palabra original con su pronunciación entre paréntesis, solo si esa palabra está de verdad en el original de ese versículo (máximo 2 por versículo). Al tocarla se ve su significado.
- Notas (†), audio con la voz del dispositivo, búsqueda «Ir a», nombre de Dios según el manuscrito (Antiguo Testamento: Yahweh; Nuevo Testamento: Theós y Kýrios, como en el griego), contador de visitantes y fondo de manuscrito antiguo que cambia según el libro.

## Lectura (novedades de diciembre de 2026)

- **Versículos que no están en el Códice Sinaítico:** dentro de su recuadro se muestra qué manuscritos antiguos los tienen o no y **lo que dijeron los escritores cristianos antiguos** (Ireneo, Justino, Tertuliano, Orígenes, Eusebio, Jerónimo, Agustín…), cada uno con su fuente. Datos: `datos/testimonios.json` (se genera con `herramientas/testimonios.py`).
- **Palabras de Jesús en rojo** (opción en «⚙️ Más»). Qué parte de cada versículo dice Jesús se toma de la marca `<wj>` de la Biblia «Palabra de Dios para ti» (CC BY-SA 4.0) y, si falta, de la World English Bible (dominio público); solo la ubicación, no el texto (`herramientas/palabras_de_jesus.py` → `v.j` y `v.jm` en cada libro).
- **Selector de versículo**, **flechas** abajo a la izquierda y a la derecha para cambiar de capítulo (también con las flechas del teclado) y **tamaño de letra** A− / A+.
- **Palabras antiguas** de la Reina-Valera 1909 (término, heredad, mancebo…) con su significado de hoy al tocarlas.
- **Sonidos al tocar** (`sonidos.js`: pergamino, arpa y eco de templo, hechos con Web Audio) y **instrumental hebreo** de fondo (`audio/instrumental-hebreo.mp3`, música original en la escala Ahavá Rabá, generada con `herramientas/instrumental.py`).
- `herramientas/corregir_nombres.py` arregla nombres propios que se habían cortado (Acab salía «Ach», Belén «Beth») o quedado en inglés, y pasa los nombres a la ortografía de hoy en el diccionario, los mapas y «Buscar descendencia».

## Herramientas de estudio y velocidad (3 de diciembre de 2026) — `estudio.js`
- **Número del versículo**: al tocarlo sale un menú con ▶ Escuchar, ☆ Guardar, ⧉ Copiar y ↗ Compartir.
- **Mis versículos**: los versículos guardados quedan en el teléfono (también sin internet).
- **Buscar en la Biblia**: cualquier palabra o frase en los 66 libros (antigua y moderna, sin importar tildes).
- **Versículo del día** en la portada.
- **Más rápida**: el logo ya no tiene brillo (solo un movimiento suave); se quitaron las animaciones pesadas de la portada
  (haces que giraban, polvo, destellos, desenfoques); el fondo de pergamino se dibuja una sola vez como imagen y ya no
  es «fijo» (era lo que trababa el desplazamiento); los versículos fuera de pantalla no se dibujan hasta que llegan;
  los datos de cada capítulo se cargan en paralelo.

## 📤 Compartir la Biblia (3 de diciembre de 2026) — `compartir.js`
- Botón **📤 Compartir la Biblia** arriba en la portada, **📤 Compartir** en la cabecera del lector y **📤 Compartir para usar sin internet** en la caja «Disponible sin internet».
- Dos enlaces: **🌐 En línea** (`…/biblia/`, y en el lector con el capítulo abierto, por ejemplo `#juan-3`) y **📥 Sin conexión** (`…/biblia/#sin-conexion`, que abre la portada en la caja para descargar todo e instalarla).
- WhatsApp, Facebook, Telegram, X, Copiar enlace y el menú de compartir del teléfono. Siempre comparte el enlace público, también desde la app instalada y sin internet (el mensaje sale cuando vuelve la señal).

## Herramientas de la portada

- **🗺️ Mapas bíblicos** (`mapas.html`) — 18 mapas de Génesis a Apocalipsis, ordenados por época. Fondo a elegir (relieve antiguo, satélite, tierra y mar, mapa actual), nombres bíblicos, actuales o ambos, comparación lado a lado, pantalla completa, viajes con flechas, distancias en km y botón «▶ Recorrer el viaje». Cada lugar dice qué tan segura es su identificación. Fuente: OpenBible.info Bible Geocoding Data (CC BY 4.0).
- **🌳 Buscar descendencia** — personajes de la A a la Z con buscador; para cada uno, su origen completo (de padre en padre hasta Adán cuando la Biblia lo registra), su familia y su descendencia, con citas.
- **📖 Diccionario hebreo · arameo · griego** (`diccionario.html`) — todas las palabras de los manuscritos, ordenadas por el alfabeto original (con el nombre de cada letra), en español de la A a la Z, por frecuencia o en orden bíblico; filtros de personajes, lugares, pueblos y ⭐ palabras clave. Cada palabra abre una ficha: estudio en español (palabras clave), gramática, cómo se traduce en la Reina-Valera 1909 y en la versión moderna, en qué libros aparece, personas o lugares con ese nombre (padres, hijos, época), origen, palabras que vienen de ella, equivalente en la Septuaginta y el texto de la fuente original (BDB para hebreo y arameo, Abbott-Smith para griego, vía STEPBible.org, CC BY 4.0). Se genera con `herramientas/detalle_diccionario.py`; los estudios en español están en `herramientas/estudios_es.json`.

Enlaces directos: `#descendencia`; `#mapas` y `#diccionario` abren sus páginas. En el diccionario, `diccionario.html#H7965` abre una palabra; en los mapas, `mapas.html#m13` abre un mapa y `mapas.html#p=lat,lon,Nombre` un lugar.

## Fuentes y créditos

- **Códice Sinaítico:** transcripción del *Codex Sinaiticus Project* (Biblioteca Británica, Biblioteca de la Universidad de Leipzig, Biblioteca Nacional de Rusia y monasterio de Santa Catalina; transcripción del Instituto para la Investigación Textual del Nuevo Testamento, Münster, y la Universidad de Birmingham), licencia CC BY-NC-SA 3.0 — [github.com/itsee-birmingham/codex-sinaiticus](https://github.com/itsee-birmingham/codex-sinaiticus).
- **Códice de Leningrado:** *Westminster Leningrad Codex* (dominio público) y *Open Scriptures Hebrew Bible* (CC BY 4.0).
- **Reina-Valera 1909:** dominio público, texto digital del proyecto *bible_databases* (scrollmapper).
- **Números Strong:** James Strong (1890), dominio público; palabra original de cada término tomada de *openscriptures/strongs*.
- **Mapas:** costas y fronteras de *Natural Earth* (dominio público), vía *datasets/geo-countries*.
- **Versión moderna:** traducción hecha con ayuda de inteligencia artificial (Claude, de Anthropic); en revisión.

## Estructura

```
biblia/
├── index.html              portada + lector
├── extras.js               mapas comparados, buscar descendencia y diccionario
├── img/                    logo de MIPROAA y portada para compartir
├── datos/                  indice.json, claves.json y un archivo por libro (66)
└── herramientas/
    ├── construir.py        genera datos/ a partir de las fuentes
    ├── sinaitico.py        lee el texto del copista original del Códice Sinaítico
    ├── texto_sinaitico.py  muestra el texto griego de un capítulo (para traducir)
    ├── variantes.py        correcciones de la Reina-Valera según el Sinaítico (comprobadas)
    ├── moderna.json        ← AQUÍ va la versión moderna, capítulo por capítulo
    ├── notas_manuscritos.json  notas (Sinaítico, papiros, Qumrán…)
    ├── claves.json         palabras clave curadas en hebreo y griego
    ├── vocabulario.py      vocabulario ampliado (unas 800 palabras: verbos, nombres, personajes, lugares)
    ├── mapas.py            genera datos/mapas.json (mapas comparados)
    └── genealogia.py       genera datos/genealogia.json (personajes y su descendencia)
```

Para regenerar los datos: clonar `openscriptures/morphhb`, `itsee-birmingham/codex-sinaiticus`, `morphgnt/sblgnt`, `openscriptures/strongs`, `datasets/geo-countries` y `scrollmapper/bible_databases` (SpaRV.json, en la carpeta `sm/`) junto a los archivos de `herramientas/`, ejecutar `python3 construir.py ../datos`, `python3 mapas.py ../datos/mapas.json` y `python3 genealogia.py ../datos/genealogia.json`, y cambiar el número `VD` en `index.html` para que la caché del sitio traiga los datos nuevos.

## Portada

La imagen de la portada (el rollo y el códice) es una escena renderizada con un pequeño trazador de rayos en Python
(`herramientas/portada/`): pergamino, cuero, sombras suaves y luz cálida calculados a mano, sin fotos de terceros.
El rollo lleva el texto hebreo real de Isaías 51–55 (Códice de Leningrado, sin vocales, como en los rollos) y el códice,
en cuatro columnas como el Sinaítico, el final de Lucas y el comienzo de Juan tal como los escribió su copista.

```
cd herramientas/portada
python3 textos_portada.py   # extrae los textos
python3 render.py ancho && python3 render.py alto && python3 exportar.py
```

## Sin internet

La Biblia funciona sin conexión (`sw.js` + `offline.js`):

- En la primera visita se guardan solas las páginas, las imágenes y el texto de los 66 libros (unos 6 MB).
- En la portada, el botón **«Descargar todo para usar sin internet»** guarda el resto (palabras originales, diccionario, descendencia, Josefo, letras, Leaflet y el relieve de los mapas de las tierras bíblicas).
- Se puede instalar como aplicación (`manifest.webmanifest`).
- Después de cambiar los datos: ejecutar `python3 herramientas/lista_offline.py` (actualiza `datos/offline.json`) y subir `VD` como siempre. Si se agrega una página nueva, añadirla a `PAGINAS` en `sw.js` y subir su `VERSION`.
