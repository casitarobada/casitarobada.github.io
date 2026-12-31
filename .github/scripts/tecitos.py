"""Lee los tecitos publicos de Tecito y arma tecitos.json para la web."""
import json, sys, time, urllib.request
from datetime import datetime, timezone, timedelta

API, PAGINA = "https://api.tecito.app", "casitarobadaprod"

def leer(ruta):
    for intento in range(3):
        try:
            req = urllib.request.Request(f"{API}/{ruta}", headers={"User-Agent": "casitarobada-web", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception:
            if intento == 2:
                raise
            time.sleep(5)

precio = int(leer(f"currency/{PAGINA}")["coffee_price"])
compras, p = {}, 1
while p <= 200:
    d = leer(f"user/recents/paginator?pln={PAGINA}&p={p}")
    for s in d["recent_supporters"]:
        compras[s["key"]] = (s["date_support_received"][:10], int(s["support_received"]), (s.get("name") or "").strip())
    if not d["has_next_page"]:
        break
    p += 1
if not compras:
    sys.exit("Tecito no devolvio compras: no piso el dato anterior")
lista = sorted(compras.values(), reverse=True)
ahora = datetime.now(timezone(timedelta(hours=-3)))
json.dump({"tecitos": sum(c[1] for c in lista), "compras": len(lista), "precio": precio,
           "ultimas": [{"fecha": f, "tecitos": n, "nombre": q} for f, n, q in lista[:10]],
           "actualizado": ahora.strftime("%d/%m/%Y")},
          open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
