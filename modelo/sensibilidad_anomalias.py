"""Análisis de sensibilidad declarado como desvío (20 dic 2026).

En el plan registrado, las anomalías estandarizadas de la humedad del suelo y del NDVI
se calculan desde la segunda campaña previa. En 2002/03, con solo dos campañas previas,
el desvío estándar es casi cero y las anomalías salen extremas (humedad hasta −2.477,
NDVI hasta 408), y esas filas entran en el entrenamiento de todas las ventanas.
La variante exige al menos cinco campañas previas para calcular todas las anomalías,
de modo que el entrenamiento efectivo empieza en 2005/06. Se informan las cuatro pruebas
principales con y sin el cambio. Uso, desde 05_codigo/modelo:
    caffeinate -i python sensibilidad_anomalias.py
"""
import numpy as np, pandas as pd
import sensibilidad as sb
from modelo import s
from referencias import habilidades

MIN_PREVIAS = 5

def anomalias(emis, minimo):
    a = emis.sort_values("campania").copy()
    g = a.groupby(["in1", "emision"])
    for col in ["lluvia_acum", "calor_acum", "humedad", "NDVI"]:
        a[col + "_media"] = g[col].transform(lambda v: v.expanding(min_periods=minimo).mean().shift(1))
        a[col + "_desvio"] = g[col].transform(lambda v: v.expanding(min_periods=minimo).std().shift(1))
    a["lluvia_anom"] = (100 * (a.lluvia_acum / a.lluvia_acum_media - 1)).fillna(0).where(a.lluvia_acum_media.notna())
    a["calor_anom"] = (a.calor_acum - a.calor_acum_media).where(a.calor_acum_media.notna())
    a["humedad_anom"] = (a.humedad - a.humedad_media) / a.humedad_desvio
    a["NDVI_anom"] = (a.NDVI - a.NDVI_media) / a.NDVI_desvio
    return a[["in1", "campania", "emision", "lluvia_anom", "calor_anom", "humedad_anom", "NDVI_anom"]]

emis = pd.read_csv("../panel/datos/emisiones.csv")
roni = pd.read_csv("../panel/datos/variables.csv")[["in1", "campania", "emision", "roni"]]
v = anomalias(emis, MIN_PREVIAS).merge(roni, on=["in1", "campania", "emision"], how="left")
print("Anomalías con al menos", MIN_PREVIAS, "campañas previas")
print(v[["humedad_anom", "NDVI_anom"]].describe().round(2).loc[["count", "min", "max"]])

r0 = sb.evaluar(sb.serie())                 # principal, con el panel registrado

def ridge(tr, cols, alfa):
    """Igual que sensibilidad.ridge, pero una columna constante en el entrenamiento
    (posible cuando el corte interno tiene una sola campaña previa) se deja en cero"""
    mu, sd = tr[cols].mean(), tr[cols].std().replace(0, 1).fillna(1)
    m = sb.Ridge(alpha=alfa).fit((tr[cols] - mu) / sd, tr.A)
    return lambda x: m.predict((x[cols] - mu) / sd)

def interno(s_, tr, cols, grado):
    """Igual que sensibilidad.interno, pero los cortes internos se toman entre las campañas
    que tienen al menos una campaña previa en el entrenamiento. Solo cambia la ventana de
    2010/11, que con el entrenamiento desde 2005/06 usa cuatro cortes en lugar de cinco."""
    X, cortes = tr.drop(columns=["T", "A", "sup"]), []
    for k in sorted(tr.campania.unique())[1:][-5:]:
        d = X.merge(sb.objetivo(s_, k, grado), on=["in1", "campania"])
        cortes.append((d[d.campania < k], d[d.campania == k]))
    mejor = None
    for a in sb.ALFAS:
        err = np.concatenate([v.A - ridge(t, cols, a)(v) for t, v in cortes])
        if mejor is None or np.mean(err ** 2) < mejor[0]:
            mejor = (np.mean(err ** 2), a, np.std(err))
    return mejor[1], mejor[2]

sb.panel = s.merge(v, on=["in1", "campania"], how="left")
sb.interno, sb.ridge = interno, ridge
r1 = sb.evaluar(sb.serie())                 # variante
r1.to_csv("salidas/resultados_anomalias_5previas.csv", index=False)

print("\nPruebas principales")
tabla = pd.DataFrame({"Principal": sb.pruebas(r0), f"Anomalías con {MIN_PREVIAS} campañas previas": sb.pruebas(r1)}).T
pd.set_option("display.width", 200)
print(tabla.to_string())
tabla.to_csv("salidas/sensibilidad_anomalias.csv")
print("\nEmisión, pares, habilidad MSE y BSS | principal")
for e in sb.EM:
    print(e, (r1.emision == e).sum(), *habilidades(r1[r1.emision == e]), "|", *habilidades(r0[r0.emision == e]))
