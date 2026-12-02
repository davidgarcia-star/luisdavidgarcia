"""Muestra el texto del copista original del Códice Sinaítico (formas normalizadas) para un libro y capítulos.
Las palabras sin etiqueta (lecturas propias del Sinaítico) se muestran entre [ ]; las correcciones posteriores entre { }."""
import xml.etree.ElementTree as ET, re, sys
X = "{http://www.w3.org/XML/1998/namespace}id"
def norm_raw(t):
    t = (t or "").replace("ϲ","σ").replace("ϊ","ι").replace("ϋ","υ")
    return re.sub(r"σ\b","ς",t)
def texto_w(w):
    if w.get("norm"): return w.get("norm")
    return "[" + norm_raw("".join(w.itertext()).strip()) + "]"
def recorrer(el, out, corr=False):
    for ch in el:
        if ch.tag == "rdg":
            if ch.get("type") == "corr":
                tmp=[]; recorrer(ch, tmp, True)
                if tmp: out.append("{" + " ".join(tmp) + "}")
            else: recorrer(ch, out, corr)
        elif ch.tag == "w": out.append(texto_w(ch))
        elif ch.tag == "seg" and ch.get("type") == "margin": continue
        elif ch.tag == "note": continue
        else: recorrer(ch, out, corr)
libro, caps = sys.argv[1], [int(x) for x in sys.argv[2].split(",")]
root = ET.parse("codex-sinaiticus/sinaiticus_full_v195.xml").getroot()
for ab in root.iter("ab"):
    m = re.match(r"V-B\d+K(\d+)V(\d+)-\d+-(\w+)$", ab.get(X) or "")
    if not m or m.group(3) != libro or int(m.group(1)) not in caps or m.group(2) == "0": continue
    out=[]; recorrer(ab, out)
    print(f"{m.group(1)}:{m.group(2)} " + " ".join(out))
