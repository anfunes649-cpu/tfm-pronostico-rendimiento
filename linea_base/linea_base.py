"""
Línea base de la sección V.3 (Tabla 7).

Cómo correrlo desde una terminal nueva
    cd ~/proyectos/tfm-pronostico-rendimiento/05_codigo/linea_base
    source .venv/bin/activate
    python linea_base.py

Resultado en resultados/linea_base_pares.csv
"""
import pandas as pd

# Paso 2. Leer el CSV de la SAGyP
df = pd.read_csv("estimaciones-agricolas-2026-03.csv")

# Filtrar soja total, Córdoba, desde 2000/01
soja = df[
    (df["cultivo"] == "soja total")
    & (df["provincia_id"] == 14)
    & (df["anio"] >= 2000)
].copy()

# Quedarse con los departamentos con las 25 campañas
n_camp = soja.groupby("departamento")["campania"].nunique()
completos = n_camp[n_camp == 25].index
soja = soja[soja["departamento"].isin(completos)]

# Dejar solo las columnas necesarias y ordenar
soja = soja[["departamento", "anio", "campania", "rendimiento_kgxha"]]
soja = soja.sort_values(["departamento", "anio"]).reset_index(drop=True)

import numpy as np

# Paso 3. Tendencia lineal con ventana creciente
# Paso 3. Tendencia lineal con ventana creciente y campañas malas
# Decisiones. El umbral es el percentil 15 de los residuos de la recta
# ajustada con las campañas previas, con la interpolación lineal de numpy.
# Nota. Con anomalías en kg/ha salen 49 campañas malas (17,2 %).
# Con anomalías relativas a la tendencia salen 43 (15,1 %), las de la Tabla 7.
# Se usan las relativas.
filas = []
for depto, d in soja.groupby("departamento"):
    for anio_eval in range(2010, 2025):
        previas = d[d["anio"] < anio_eval]
        actual = d[d["anio"] == anio_eval]

        b, a = np.polyfit(previas["anio"], previas["rendimiento_kgxha"], 1)
        pronostico = a + b * anio_eval
        observado = actual["rendimiento_kgxha"].iloc[0]
        error = observado - pronostico
        error_rel = error / pronostico

        ajuste_previas = a + b * previas["anio"]
        residuos = (previas["rendimiento_kgxha"] - ajuste_previas) / ajuste_previas
        umbral = np.percentile(residuos, 15)

        filas.append({
            "departamento": depto,
            "anio": anio_eval,
            "campania": actual["campania"].iloc[0],
            "observado": observado,
            "pronostico": pronostico,
            "error": error,
            "error_rel": error_rel,
            "umbral_p15": umbral,
            "mala": error_rel < umbral,
        })

res = pd.DataFrame(filas)

rmse = np.sqrt((res["error"] ** 2).mean())
mae = res["error"].abs().mean()
print(len(res), round(rmse), round(mae))

print(res["mala"].sum(), round(res["mala"].mean() * 100, 1))
print(res[res["mala"]].groupby("campania").size().sort_values(ascending=False))
import os
os.makedirs("resultados", exist_ok=True)
res.to_csv("resultados/linea_base_pares.csv", index=False)