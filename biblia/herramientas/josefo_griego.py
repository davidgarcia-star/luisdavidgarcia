import xml.etree.ElementTree as ET, re, sys, json
NS="{http://www.tei-c.org/ns/1.0}"
OBRAS={"Ant":"tlg001","Guerra":"tlg004"}
_cache={}
def texto(obra):
    if obra in _cache: return _cache[obra]
    t=ET.parse(f"perseus/data/tlg0526/{OBRAS[obra]}/tlg0526.{OBRAS[obra]}.perseus-grc2.xml").getroot()
    d={}
    for lib in t.iter(NS+"div"):
        if lib.get("subtype")!="book": continue
        b=int(lib.get("n"))
        for sec in lib.iter(NS+"div"):
            if sec.get("subtype")!="section": continue
            s=int(re.sub(r"\D","",sec.get("n")) or 0)
            d[(b,s)]=re.sub(r"\s+"," ","".join(sec.itertext())).strip()
    _cache[obra]=d; return d
def pasaje(obra,b,s1,s2=None):
    d=texto(obra); return " ".join(d.get((b,s),"") for s in range(s1,(s2 or s1)+1))
if __name__=="__main__":
    for a in sys.argv[1:]:
        o,b,r=a.split(":"); s=[int(x) for x in r.split("-")]
        print(f"== {o} {b}.{r}\n"+pasaje(o,int(b),s[0],s[-1])+"\n")
