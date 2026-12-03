"""Genera datos/offline.json: la lista de archivos que la Biblia guarda en el teléfono
para poder usarla SIN INTERNET (lo usa sw.js y el botón «Descargar para usar sin internet»).

Ejecutar después de cambiar los datos:   python3 herramientas/lista_offline.py
"""
import json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATOS = os.path.join(BASE, "datos")

indice = json.load(open(os.path.join(DATOS, "indice.json"), encoding="utf-8"))
basico = ["datos/indice.json", "datos/claves.json", "datos/testimonios.json"] + [f"datos/{b['id']}.json" for b in indice]

todos, total = [], 0
for raiz, _, archivos in os.walk(DATOS):
    for a in sorted(archivos):
        if not a.endswith(".json") or a == "offline.json":
            continue
        ruta = os.path.relpath(os.path.join(raiz, a), BASE).replace(os.sep, "/")
        todos.append(ruta)
        total += os.path.getsize(os.path.join(raiz, a))
todos.sort()
tam_basico = sum(os.path.getsize(os.path.join(BASE, r)) for r in basico)

salida = {
    "basico": basico,            # el texto de los 66 libros: se guarda solo, en la primera visita
    "completo": todos,           # todo: palabras originales, diccionario, mapas, descendencia, Josefo
    "mb_basico": round(tam_basico / 1e6, 1),
    # + el instrumental hebreo (audio/instrumental-hebreo.mp3), que también se descarga con «Descargar todo»
    "mb_completo": round((total + os.path.getsize(os.path.join(BASE, "audio", "instrumental-hebreo.mp3"))) / 1e6, 1),
}
json.dump(salida, open(os.path.join(DATOS, "offline.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("offline.json:", len(basico), "básicos (", salida["mb_basico"], "MB ) ·", len(todos), "en total (", salida["mb_completo"], "MB )")
