import argparse
import json
import sys

from . import core


def main(argv=None):
    p = argparse.ArgumentParser(prog="rank-delta",
                                description="Compara dos exportaciones de posiciones de keywords.")
    p.add_argument("antes", help="CSV del snapshot anterior")
    p.add_argument("despues", help="CSV del snapshot nuevo")
    p.add_argument("--top", type=int, default=5, help="cuántos movimientos mostrar (default 5)")
    p.add_argument("--json", action="store_true", help="salida en JSON")
    a = p.parse_args(argv)

    try:
        antes, despues = core.leer(a.antes), core.leer(a.despues)
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    r = core.comparar(antes, despues)
    entran, salen = core.top10_cambios(antes, despues)
    va, vd = core.visibilidad(antes), core.visibilidad(despues)
    urls = core.por_url(despues, antes)

    if a.json:
        print(json.dumps({"visibilidad": {"antes": va, "despues": vd},
                          "contadores": {k: len(v) for k, v in r.items()},
                          "subio": r["subio"][:a.top], "bajo": r["bajo"][:a.top],
                          "nuevas": [x["keyword"] for x in r["nueva"]],
                          "perdidas": [x["keyword"] for x in r["perdida"]],
                          "entran_top10": entran, "salen_top10": salen,
                          "por_url": urls}, ensure_ascii=False, indent=2))
        return 0

    pct = ((vd - va) / va * 100) if va else 0.0
    print(f"Keywords: {len(antes)} -> {len(despues)}")
    print(f"Visibilidad estimada: {va:.1f} -> {vd:.1f} ({pct:+.1f}%)")
    print("Subieron {subio}, bajaron {bajo}, iguales {igual}, nuevas {nueva}, perdidas {perdida}"
          .format(**{k: len(v) for k, v in r.items()}))
    print(f"\nMayores subas (top {a.top}):")
    for x in r["subio"][:a.top]:
        print(f"  +{x['delta']:<3} {x['keyword']}  ({x['antes']} -> {x['position']})")
    print(f"\nMayores caídas (top {a.top}):")
    for x in r["bajo"][:a.top]:
        print(f"  {x['delta']:<4} {x['keyword']}  ({x['antes']} -> {x['position']})")
    print("\nEntran al top 10:", ", ".join(entran) or "-")
    print("Salen del top 10:", ", ".join(salen) or "-")
    print("\nVisibilidad por URL:")
    for u, v in sorted(urls.items(), key=lambda kv: kv[1]["despues"] - kv[1]["antes"]):
        print(f"  {u}: {v['antes']:.1f} -> {v['despues']:.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
