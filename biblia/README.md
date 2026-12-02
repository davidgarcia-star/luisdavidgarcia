# Biblia Raíces

Traducción de la Biblia al español hecha directamente de los textos en sus idiomas originales (hebreo, arameo y griego), conservando su sentido original lo más fielmente posible. Cada capítulo indica su idioma y manuscrito de origen; las palabras clave muestran encima la palabra original. Incluye notas, audio, contador de visitantes y un fondo de manuscrito antiguo que cambia según el libro (rollo hebreo en el Antiguo Testamento, códice griego de cuatro columnas como el Sinaítico en el Nuevo).

> **Estado:** versión de revisión. Está en la rama `biblia` y **no está enlazada en la página web** hasta que se apruebe.

## Textos de base

| Parte | Texto original | Manuscritos de comparación |
|---|---|---|
| Antiguo Testamento (hebreo / arameo) | Texto masorético, *Códice de Leningrado* (1008 d. C.) | Rollos del Mar Muerto (Qumrán), Septuaginta griega |
| Nuevo Testamento (griego) | **Códice Sinaítico** (siglo IV), texto del copista original | Papiros más antiguos (P46, P66, P75, siglos II–III) |

## Principios de traducción

1. **Fidelidad antes que estilo.** Se traduce lo que dice el original, sin añadir ni quitar.
2. **Palabras clave explicadas.** Términos como *rúaj*, *néfesh*, *jésed*, *logos* o *exousía* se explican en notas (†).
3. **Variantes de manuscritos.** En el Nuevo Testamento se sigue el Códice Sinaítico (por ejemplo, Juan 1:4 «en él está la vida»); cuando difiere de los papiros o de manuscritos posteriores se explica en una nota.
4. **Palabras clave.** Solo en palabras importantes (espíritu, alma, gracia, pacto, fe…) se muestra encima la palabra original, y solo si está en el texto hebreo o griego de ese versículo (máximo 2 por versículo).
5. **El Nombre de Dios.** El tetragrámaton יהוה (YHWH) se guarda como `{YHWH}` en los datos; el lector elige si verlo como SEÑOR, Yahveh o Jehová.
6. **Español claro y cercano.** Se usa «ustedes» (español de América).

## Estructura

```
biblia/
├── index.html              lector: 66 libros, fuentes, palabras clave, notas, audio, visitantes
├── datos/
│   ├── indice.json         lista de libros y capítulos
│   ├── claves.json         palabras clave (original, pronunciación, significado)
│   └── <libro>.json        un archivo por libro (66)
└── herramientas/
    ├── construir.py        genera datos/ a partir de las fuentes
    ├── claves.json         lista de palabras clave que se muestran en el original
    ├── raices.json         ← AQUÍ va la Traducción Raíces, capítulo por capítulo
    └── notas_manuscritos.json  notas sobre variantes (Sinaítico, Vaticano, Qumrán…)
```

Para regenerar los datos: clonar `openscriptures/morphhb`, `itsee-birmingham/codex-sinaiticus` y `scrollmapper/bible_databases` (SpaRV.json) junto a `construir.py` y ejecutar `python3 construir.py ../datos`.

## Fuente de cada texto

- **Texto original hebreo:** Códice de Leningrado (1008 d. C.), *Westminster Leningrad Codex* (dominio público), con morfología y números Strong de *Open Scriptures Hebrew Bible* (CC BY 4.0).
- **Texto original griego:** Códice Sinaítico (siglo IV), texto del copista original, sin correcciones posteriores. Transcripción del *Codex Sinaiticus Project* (CC BY-NC-SA 3.0), [github.com/itsee-birmingham/codex-sinaiticus](https://github.com/itsee-birmingham/codex-sinaiticus).
- **Español — Traducción Raíces:** traducción nueva desde el original (marcada en verde).
- **Español — Reina-Valera 1909:** texto provisional de dominio público con ortografía actualizada (marcado en dorado), hasta que se traduzca cada capítulo.

Los versículos que no escribió el copista original del Códice Sinaítico (por ejemplo Mateo 17:21, Marcos 16:9-20, Juan 7:53 – 8:11, Hechos 8:37) se muestran [entre corchetes] con una nota que dice si faltan del todo o si los añadió después un corrector.

## Avance de la Traducción Raíces

| Libro | Capítulos |
|---|---|
| Génesis | 1 |
| Salmos | 23 |
| Juan | 1:1-18 |

Los 66 libros (1 189 capítulos, 31 102 versículos) ya están completos con el español provisional y las palabras clave en el original.

## Nota importante

La Traducción Raíces la hace una inteligencia artificial (Claude) a partir de los textos originales. Antes de publicarla conviene que la revise alguien que sepa hebreo y griego bíblico.
