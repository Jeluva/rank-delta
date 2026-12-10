"""Lógica de comparación de posiciones de keywords entre dos snapshots."""
import csv

# CTR aproximado por posición (curva orientativa, no es un dato medido).
CTR = {1: 0.30, 2: 0.15, 3: 0.10, 4: 0.07, 5: 0.05,
       6: 0.04, 7: 0.03, 8: 0.025, 9: 0.02, 10: 0.015}


def leer(path):
    """Lee un CSV con columnas keyword,position[,volume][,url]. Devuelve {keyword: fila}."""
    datos = {}
    with open(path, newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        faltan = {"keyword", "position"} - set(rd.fieldnames or [])
        if faltan:
            raise ValueError(f"{path}: faltan columnas {sorted(faltan)}")
        for n, r in enumerate(rd, start=2):
            kw = r["keyword"].strip().lower()
            try:
                pos = int(r["position"])
                vol = int(r.get("volume") or 0)
            except ValueError:
                raise ValueError(f"{path} línea {n}: position/volume deben ser enteros")
            if pos < 1:
                raise ValueError(f"{path} línea {n}: position debe ser >= 1")
            datos[kw] = {"keyword": kw, "position": pos, "volume": vol,
                         "url": (r.get("url") or "").strip()}
    return datos


def visibilidad(datos):
    """Visibilidad estimada: suma de volumen * CTR(posición). Fuera del top 10 aporta 0."""
    return sum(d["volume"] * CTR.get(d["position"], 0) for d in datos.values())


def comparar(antes, despues):
    """Clasifica cada keyword: subio, bajo, igual, nueva, perdida."""
    res = {"subio": [], "bajo": [], "igual": [], "nueva": [], "perdida": []}
    for kw in sorted(set(antes) | set(despues)):
        a, d = antes.get(kw), despues.get(kw)
        if a is None:
            res["nueva"].append(d)
        elif d is None:
            res["perdida"].append(a)
        else:
            delta = a["position"] - d["position"]  # positivo = mejoró
            item = {**d, "antes": a["position"], "delta": delta}
            res["subio" if delta > 0 else "bajo" if delta < 0 else "igual"].append(item)
    res["subio"].sort(key=lambda x: -x["delta"])
    res["bajo"].sort(key=lambda x: x["delta"])
    return res


def top10_cambios(antes, despues):
    """Keywords que entraron o salieron del top 10."""
    entran = [k for k, d in despues.items()
              if d["position"] <= 10 and (k not in antes or antes[k]["position"] > 10)]
    salen = [k for k, a in antes.items()
             if a["position"] <= 10 and (k not in despues or despues[k]["position"] > 10)]
    return sorted(entran), sorted(salen)


def por_url(despues, antes):
    """Visibilidad por URL, antes y después."""
    out = {}
    for etiqueta, datos in (("antes", antes), ("despues", despues)):
        for d in datos.values():
            u = d["url"] or "(sin url)"
            out.setdefault(u, {"antes": 0.0, "despues": 0.0})
            out[u][etiqueta] += d["volume"] * CTR.get(d["position"], 0)
    return out
