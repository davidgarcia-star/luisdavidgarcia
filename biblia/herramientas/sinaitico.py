"""Lee el Nuevo Testamento del Códice Sinaítico (texto del copista original, sin correcciones posteriores).
Devuelve {libro_id: {(cap, ver): {"strongs": [...], "corr": bool}}}"""
import xml.etree.ElementTree as ET, re
NOMBRES = {"MATT":"mateo","MARK":"marcos","LUKE":"lucas","JOHN":"juan","ACTS":"hechos","ROM":"romanos","1COR":"1corintios",
 "2COR":"2corintios","GAL":"galatas","EPH":"efesios","PHIL":"filipenses","COL":"colosenses","1THESS":"1tesalonicenses",
 "2THESS":"2tesalonicenses","1TIM":"1timoteo","2TIM":"2timoteo","TITUS":"tito","PHLM":"filemon","HEB":"hebreos","JAS":"santiago",
 "1PET":"1pedro","2PET":"2pedro","1JOHN":"1juan","2JOHN":"2juan","3JOHN":"3juan","JUDE":"judas","REV":"apocalipsis"}
# Nombres sagrados (nomina sacra): los copistas los escribían abreviados con una raya encima.
# Cuando la transcripción no trae el número Strong, se reconoce por la abreviatura.
SACRA = [(r"^θ[σςυων]$", "2316"), (r"^κ[σςυωνε]$", "2962"), (r"^ι[σςυν]$", "2424"), (r"^ιη[σςυν]$", "2424"),
         (r"^χ[σςυων]$", "5547"), (r"^χρ[σςυων]$", "5547"), (r"^πν(α|σ|ς|ι|ατα|ατων|ασιν|ευματ\w*)$", "4151"),
         (r"^υ[σςυων]$", "5207"), (r"^π(ηρ|ρ[σςια]|ατ\w+)$", "3962"), (r"^αν(ος|ου|ω|ον|οι|ων|οις|ους)$", "444"),
         (r"^ουν(ος|ου|ω|ον|οι|ων|οις)$", "3772"), (r"^στ(ρ|σ)\w*$", "4716"), (r"^ισλ$|^ιηλ$", "2474"), (r"^ιλημ$", "2419"), (r"^δαδ$", "1138")]
def sacra(texto):
    t = re.sub(r"[^\w]", "", texto.replace("ϲ","σ").replace("ϊ","ι").replace("ϋ","υ")).lower()
    for patron, n in SACRA:
        if re.match(patron, t): return n
    return None
def leer(ruta):
    parser = ET.XMLParser()
    root = ET.parse(ruta, parser).getroot()
    out = {}
    for ab in root.iter("ab"):
        m = re.match(r"V-B(\d+)K(\d+)V(\d+)-\d+-(\w+)", ab.get("{http://www.w3.org/XML/1998/namespace}id") or "")
        if not m or m.group(4) not in NOMBRES: continue
        lid, c, v = NOMBRES[m.group(4)], int(m.group(2)), int(m.group(3))
        if v == 0: continue
        orig, corr, crudo = [], [], []
        def recorrer(el, en_corr):
            for ch in el:
                if ch.tag == "rdg":
                    recorrer(ch, en_corr or ch.get("type") == "corr")
                elif ch.tag == "w":
                    if ch.get("lemma") or (ch.text or "").strip() or len(ch):
                        n = re.sub(r"\D", "", ch.get("lemma") or "") or sacra("".join(ch.itertext())) or "?"
                        (corr if en_corr else orig).append(n)
                        if not en_corr: crudo.append("".join(ch.itertext()).strip())
                elif ch.tag == "seg" and ch.get("type") == "margin":
                    continue  # notas al margen (títulos, secciones)
                else:
                    recorrer(ch, en_corr)
        recorrer(ab, False)
        d = out.setdefault(lid, {}).setdefault((c, v), {"strongs": [], "corr": False, "crudo": ""})
        d["strongs"] += orig
        d["crudo"] += " " + re.sub(r"\s+", "", " ".join(crudo)).replace("ϲ","σ") if False else " " + " ".join(re.sub(r"\s+","",x).replace("ϲ","σ").replace("ϊ","ι").replace("ϋ","υ") for x in crudo)
        if corr and not orig: d["corr"] = True
    return out
if __name__ == "__main__":
    import sys
    d = leer(sys.argv[1])
    print({k: len(v) for k, v in d.items()})
    print(d["juan"][(1,4)], d["marcos"].get((16,9)), d["juan"].get((8,3)), d["mateo"].get((17,21)))
