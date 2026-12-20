"""Referencia TVDI del objetivo 8 (Tabla 11 del plan y preregistro).

Anomalía del TVDI medio del último mes como única variable de una regresión lineal
ajustada con las campañas previas, con la misma distribución normal, ventana creciente
y métricas que el modelo principal. Uso, desde 05_codigo/modelo:
    python tvdi_referencia.py
"""
import numpy as np, pandas as pd
from scipy.stats import norm
from modelo import objetivo
from referencias import habilidades

# Paso 1. Anomalía estandarizada respecto de las campañas previas (como el NDVI)
t = pd.read_csv("../panel/datos/tvdi_mensual.csv")
t = t[t.in1 != 14028]                                     # Punilla, sin soja
t["emision"] = t.mes.map({11: 12, 12: 1, 1: 2, 2: 3})     # último mes de cada emisión
t = t.sort_values("campania")
g = t.groupby(["in1", "emision"]).tvdi
t["tvdi_anom"] = (t.tvdi - g.transform(lambda s: s.expanding().mean().shift(1))) \
    / g.transform(lambda s: s.expanding().std().shift(1))
t = t[["in1", "campania", "emision", "tvdi", "tvdi_anom"]]
t.to_csv("../panel/datos/tvdi_anomalias.csv", index=False)

# Paso 2. Regresión lineal con una sola variable
def lineal(tr):
    b, a = np.polyfit(tr.tvdi_anom, tr.A, 1)
    return lambda x: a + b * x.tvdi_anom

def sigma_interna(tr):
    """Desvío de los errores en los cinco últimos cortes internos, con la tendencia
    de cada corte ajustada solo con campañas previas (igual que el modelo principal)"""
    X = tr.drop(columns=["T", "A"])
    err = []
    for k in sorted(tr.campania.unique())[-5:]:
        d = X.merge(objetivo(k), on=["in1", "campania"])
        a, v = d[d.campania < k], d[d.campania == k]
        err.append(v.A - lineal(a)(v))
    return np.std(np.concatenate(err))

# Paso 3. Evaluación fuera de muestra, 2010/11 a 2024/25
res = []
for c in range(2010, 2025):
    y = objetivo(c)
    u = y[y.campania < c].groupby("in1").A.apply(lambda a: np.percentile(a, 15))
    prev = y[y.campania < c]
    ph = (prev.A < prev.in1.map(u)).groupby(prev.in1).mean()
    for e in [12, 1, 2, 3]:
        dat = y.merge(t[t.emision == e], on=["in1", "campania"]).dropna(subset=["tvdi_anom"])
        tr, ts = dat[dat.campania < c], dat[dat.campania == c].copy()
        sigma = sigma_interna(tr)
        ts["A_hat"], ts["sigma"] = lineal(tr)(ts), sigma
        ts["p_mala"] = norm.cdf((ts.in1.map(u) - ts.A_hat) / sigma)
        ts["mala"], ts["p_hist"] = ts.A < ts.in1.map(u), ts.in1.map(ph)
        res.append(ts)
r = pd.concat(res)
r.to_csv("salidas/resultados_tvdi.csv", index=False)

# Paso 4. Comparación con el Ridge principal en las mismas emisiones
ri = pd.read_csv("resultados_ridge.csv")
print(len(r), "pares evaluados (deberían ser 285 por emisión)")
print("Emisión, habilidad MSE y BSS del TVDI | del Ridge")
for e in [12, 1, 2, 3]:
    print(e, *habilidades(r[r.emision == e]), "|", *habilidades(ri[ri.emision == e]))
f = r[r.emision == 2]
print("Correlación de la anomalía del TVDI de enero con la anomalía de rendimiento:",
      round(np.corrcoef(f.tvdi_anom, f.A)[0, 1], 2))
