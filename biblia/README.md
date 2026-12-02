# Biblia Raíces

Traducción de la Biblia al español hecha directamente de los textos en sus idiomas originales (hebreo, arameo y griego), conservando su sentido original lo más fielmente posible. Incluye notas sobre las palabras clave, vista interlineal y audio.

> **Estado:** versión de revisión. Está en la rama `biblia` y **no está enlazada en la página web** hasta que se apruebe.

## Textos de base

| Parte | Texto original | Manuscritos de comparación |
|---|---|---|
| Antiguo Testamento (hebreo / arameo) | Texto masorético, *Códice de Leningrado* (1008 d. C.) | Rollos del Mar Muerto (Qumrán), Septuaginta griega |
| Nuevo Testamento (griego) | Texto crítico basado en los manuscritos más antiguos | Papiros (P46, P66, P75…), códices Sinaítico, Vaticano y Alejandrino; texto bizantino en las notas |

## Principios de traducción

1. **Fidelidad antes que estilo.** Se traduce lo que dice el original, sin añadir ni quitar.
2. **Palabras clave explicadas.** Términos como *rúaj*, *néfesh*, *jésed*, *logos* o *exousía* se explican en notas (†).
3. **Variantes de manuscritos.** Cuando los manuscritos antiguos difieren de los posteriores (por ejemplo, Juan 1:18), se explica en una nota.
4. **El Nombre de Dios.** El tetragrámaton יהוה (YHWH) se guarda como `{YHWH}` en los datos; el lector elige si verlo como SEÑOR, Yahveh o Jehová.
5. **Español claro y cercano.** Se usa «ustedes» (español de América).

## Estructura

```
biblia/
├── index.html        lector (libros, capítulos, notas, interlineal, audio)
└── libros/
    ├── genesis.js    un archivo por libro
    ├── salmos.js
    └── juan.js
```

Formato de cada versículo:

```js
{ v: 1, t: "Texto en español", n: ["notas…"], interlineal: [ { o: "original", tr: "transliteración", g: "significado", s: "Strong" } ] }
```

Para agregar un libro: crear `libros/<id>.js` y añadir su `<script>` en `index.html`.

## Avance

| Libro | Capítulos traducidos |
|---|---|
| Génesis | 1 |
| Salmos | 23 |
| Juan | 1:1-18 |

## Audio

El botón **🔊 Escuchar** lee el capítulo con la voz en español del dispositivo y resalta cada versículo. Al tocar el número de un versículo, la lectura empieza desde ahí. Se puede cambiar la velocidad y la voz.

## Nota importante

Esta traducción la hace una inteligencia artificial (Claude) a partir de su conocimiento de los textos originales. Antes de publicarla conviene que la revise alguien que sepa hebreo y griego bíblico.
