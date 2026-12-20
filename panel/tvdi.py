"""TVDI mensual por departamento (Sandholt et al., 2002), referencia del objetivo 8.

Uso, desde 05_codigo/panel y con el .venv de la raíz activado:
    python tvdi.py prueba      # enero de 2023: bordes y TVDI de cada departamento
    python tvdi.py exportar    # nov a feb, campañas 2000/01 a 2024/25, a Drive (tfm_panel)
"""
import os
import sys
import ee
import numpy as np
import pandas as pd
from panel import deptos, mascara, modis, verdor

cordoba = deptos.geometry()

# Meses que usan las emisiones de diciembre a marzo (el TVDI, como el NDVI,
# no entra en octubre ni en noviembre)
MESES = [11, 12, 1, 2]

def lst(anio, mes):
    """Temperatura de superficie diurna media del mes en K (MOD11A2, 8 días a 1 km).
    Se conservan los píxeles de calidad buena u otra calidad (bits 0-1 de QC_Day <= 1)."""
    ini = ee.Date.fromYMD(anio, mes, 1)
    col = ee.ImageCollection("MODIS/061/MOD11A2").filterDate(ini, ini.advance(1, "month"))
    def limpiar(i):
        ok = i.select("QC_Day").bitwiseAnd(3).lte(1)
        return i.select("LST_Day_1km").updateMask(ok).multiply(0.02)
    return col.map(limpiar).mean().rename("lst")

def par(anio, mes):
    """NDVI (MOD13Q1, el mismo del modelo) y LST del mes sobre la máscara de soja"""
    ndvi = verdor(anio, mes).select("NDVI")
    return ndvi.addBands(lst(anio, mes)).updateMask(mascara)

def tramos(anio, mes):
    """Percentiles 1 y 99 de la LST en tramos de NDVI de 0,02, sobre los píxeles de soja de Córdoba"""
    img = par(anio, mes)
    tramo = img.select("NDVI").multiply(50).floor().int().rename("tramo")
    red = ee.Reducer.percentile([1, 99]).combine(ee.Reducer.count(), sharedInputs=True) \
        .group(groupField=1, groupName="tramo")
    r = img.select("lst").addBands(tramo).reduceRegion(
        reducer=red, geometry=cordoba, crs=modis, maxPixels=1e10, tileScale=4)
    return pd.DataFrame(r.getInfo()["groups"])

def bordes(g):
    """Borde seco (percentil 99) y húmedo (percentil 1), rectas en función del NDVI.
    Se usan los tramos con NDVI >= 0,2 y al menos 100 píxeles. El borde seco se ajusta
    desde el tramo de LST máxima hacia NDVI altos, como en Sandholt et al. (2002)."""
    g = g[g["count"] >= 100].copy()
    g["ndvi"] = (g.tramo + 0.5) / 50
    g = g[g.ndvi >= 0.2]
    pico = g.loc[g.p99.idxmax(), "ndvi"]
    s = g[g.ndvi >= pico]
    b1, a1 = np.polyfit(s.ndvi, s.p99, 1)
    b2, a2 = np.polyfit(g.ndvi, g.p1, 1)
    return dict(a_seco=a1, b_seco=b1, a_humedo=a2, b_humedo=b2, tramos_seco=len(s), tramos=len(g))

def tvdi(anio, mes, b):
    img = par(anio, mes)
    n, t = img.select("NDVI"), img.select("lst")
    seco = n.multiply(b["b_seco"]).add(b["a_seco"])
    humedo = n.multiply(b["b_humedo"]).add(b["a_humedo"])
    return t.subtract(humedo).divide(seco.subtract(humedo)).clamp(0, 1).rename("tvdi")

def tabla_mes(campania, mes, b=None):
    anio = campania if mes >= 9 else campania + 1
    if b is None:
        b = bordes(tramos(anio, mes))
    fc = tvdi(anio, mes, b).reduceRegions(collection=deptos, reducer=ee.Reducer.mean(),
                                         crs=modis, tileScale=4)
    fc = fc.map(lambda f: ee.Feature(None, {"in1": f.get("in1"), "tvdi": f.get("mean")})
                .set("campania", campania, "anio", anio, "mes", mes))
    return fc, dict(campania=campania, anio=anio, mes=mes, **b)

if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "prueba"
    if modo == "prueba":
        fc, b = tabla_mes(2022, 1)
        print({k: round(v, 3) if isinstance(v, float) else v for k, v in b.items()})  # Punilla no tiene soja y sale None
        filas = sorted((f["properties"]["in1"], f["properties"].get("tvdi")) for f in fc.getInfo()["features"])
        for cod, v in filas:
            print(cod, None if v is None else round(v, 3))
    elif modo == "exportar":
        # Los bordes se guardan mes a mes en datos/tvdi_bordes.csv; si el proceso se corta,
        # al volver a correrlo retoma desde el primer mes que falta
        arch = "datos/tvdi_bordes.csv"
        hechos = pd.read_csv(arch) if os.path.exists(arch) else pd.DataFrame()
        for c in range(2000, 2025):
            for m in MESES:
                if len(hechos) and ((hechos.campania == c) & (hechos.mes == m)).any():
                    continue
                _, b = tabla_mes(c, m)
                hechos = pd.concat([hechos, pd.DataFrame([b])], ignore_index=True)
                hechos.to_csv(arch, index=False)
                print(c, m, round(b["b_seco"], 1), round(b["a_seco"], 1), flush=True)
        CLAVES = ["a_seco", "b_seco", "a_humedo", "b_humedo"]
        fcs = [tabla_mes(int(r.campania), int(r.mes), {k: float(r[k]) for k in CLAVES})[0]
               for _, r in hechos.iterrows()]
        tarea = ee.batch.Export.table.toDrive(
            collection=ee.FeatureCollection(fcs).flatten(), description="tvdi_mensual",
            folder="tfm_panel", fileFormat="CSV", selectors=["in1", "campania", "anio", "mes", "tvdi"])
        tarea.start()
        print(len(hechos), "meses. Tarea enviada:", tarea.id)
