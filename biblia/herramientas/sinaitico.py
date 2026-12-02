"""Lee el Nuevo Testamento del Códice Sinaítico (texto del copista original, sin correcciones posteriores).
Devuelve {libro_id: {(cap, ver): {"strongs": [...], "corr": bool}}}"""
import xml.etree.ElementTree as ET, re
NOMBRES = {"MATT":"mateo","MARK":"marcos","LUKE":"lucas","JOHN":"juan","ACTS":"hechos","ROM":"romanos","1COR":"1corintios",
 "2COR":"2corintios","GAL":"galatas","EPH":"efesios","PHIL":"filipenses","COL":"colosenses","1THESS":"1tesalonicenses",
 "2THESS":"2tesalonicenses","1TIM":"1timoteo","2TIM":"2timoteo","TITUS":"tito","PHLM":"filemon","HEB":"hebreos","JAS":"santiago",
 "1PET":"1pedro","2PET":"2pedro","1JOHN":"1juan","2JOHN":"2juan","3JOHN":"3juan","JUDE":"judas","REV":"apocalipsis"}
def leer(ruta):
    parser = ET.XMLParser()
    root = ET.parse(ruta, parser).getroot()
    out = {}
    for ab in root.iter("ab"):
        m = re.match(r"V-B(\d+)K(\d+)V(\d+)-\d+-(\w+)", ab.get("{http://www.w3.org/XML/1998/namespace}id") or "")
        if not m or m.group(4) not in NOMBRES: continue
        lid, c, v = NOMBRES[m.group(4)], int(m.group(2)), int(m.group(3))
        if v == 0: continue
        orig, corr = [], []
        def recorrer(el, en_corr):
            for ch in el:
                if ch.tag == "rdg":
                    recorrer(ch, en_corr or ch.get("type") == "corr")
                elif ch.tag == "w":
                    if ch.get("lemma") or (ch.text or "").strip() or len(ch):
                        (corr if en_corr else orig).append(re.sub(r"\D", "", ch.get("lemma") or "") or "?")
                elif ch.tag == "seg" and ch.get("type") == "margin":
                    continue  # notas al margen (títulos, secciones)
                else:
                    recorrer(ch, en_corr)
        recorrer(ab, False)
        d = out.setdefault(lid, {}).setdefault((c, v), {"strongs": [], "corr": False})
        d["strongs"] += orig
        if corr and not orig: d["corr"] = True
    return out
if __name__ == "__main__":
    import sys
    d = leer(sys.argv[1])
    print({k: len(v) for k, v in d.items()})
    print(d["juan"][(1,4)], d["marcos"].get((16,9)), d["juan"].get((8,3)), d["mateo"].get((17,21)))
