import xml.etree.ElementTree as ET, re, json, unicodedata
X="{http://www.w3.org/XML/1998/namespace}id"
root=ET.parse("/home/claude/fuentes/codex-sinaiticus/sinaiticus_full_v195.xml").getroot()
libros=set()
def crudo(el,out):
    for ch in el:
        if ch.tag=="rdg":
            if ch.get("type")=="corr": continue
            crudo(ch,out)
        elif ch.tag in("note",): continue
        elif ch.tag=="seg" and ch.get("type")=="margin": continue
        elif ch.tag=="w": out.append("".join(t for t in ch.itertext()).strip())
        else: crudo(ch,out)
gr=[]
for ab in root.iter("ab"):
    m=re.match(r"V-B\d+K(\d+)V(\d+)-\d+-(\w+)$",ab.get(X) or "")
    if not m: continue
    libros.add(m.group(3))
    if m.group(3) in("John","Jn","JOHN") and int(m.group(1))==1 and m.group(2)!="0":
        o=[];crudo(ab,o);gr.append(" ".join(o))
print(sorted(libros)[:80])
g=" ".join(gr)
print(g[:600])
# Hebreo: Isaías 52:13-53:12 consonantal
import xml.etree.ElementTree as E2
ns={"o":"http://www.bibletechnologies.net/2003/OSIS/namespace"}
r=E2.parse("/home/claude/fuentes/morphhb/wlc/Isa.xml").getroot()
he=[]
for v in r.iter("{http://www.bibletechnologies.net/2003/OSIS/namespace}verse"):
    c,n=v.get("osisID").split(".")[1:]
    c,n=int(c),int(n)
    if (c==52 and n>=13) or c==53 or (c==40 and False):
        ws=[]
        for w in v.iter("{http://www.bibletechnologies.net/2003/OSIS/namespace}w"):
            t="".join(w.itertext())
            t="".join(ch for ch in unicodedata.normalize("NFD",t) if "א"<=ch<="ת")
            if t: ws.append(t)
        he.append(" ".join(ws))
h=" ".join(he)
print(h[:300])
json.dump({"gr":g,"he":h},open("textos.json","w"),ensure_ascii=False)
