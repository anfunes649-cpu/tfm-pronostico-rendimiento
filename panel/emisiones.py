import pandas as pd

d = pd.read_csv("datos/panel_mensual.csv")
d = d[d.in1 != 14028]  # Punilla, sin soja

# Posición de cada mes en la campaña (sep = 0 ... feb = 5)
d["i"] = d.mes.map({9: 0, 10: 1, 11: 2, 12: 3, 1: 4, 2: 5})
# Emisión e (1 = octubre ... 6 = marzo) usa los meses con i < e
EMISIONES = {1: 10, 2: 11, 3: 12, 4: 1, 5: 2, 6: 3}
CLAVE = ["in1", "campania"]

def acumulado(col, desde, e, idx):
    s = d[(d.i >= desde) & (d.i < e)].groupby(CLAVE)[col].sum()
    return s.reindex(idx).fillna(0)

tablas = []
for e, mes_em in EMISIONES.items():
    ult = d[d.i == e - 1].set_index(CLAVE)
    t = pd.DataFrame(index=ult.index)
    t["emision"] = mes_em
    t["lluvia_acum"] = acumulado("lluvia", 1, e, t.index)   # desde el 1 de octubre
    t["calor_acum"] = acumulado("calor", 3, e, t.index)     # desde el 1 de diciembre
    t["humedad"] = ult.humedad                              # último mes
    t["NDVI"] = ult.NDVI if e >= 3 else float("nan")        # desde la emisión de diciembre
    tablas.append(t.reset_index())

emis = pd.concat(tablas, ignore_index=True)

if __name__ == "__main__":
    emis.to_csv("datos/emisiones.csv", index=False)
    print(len(emis))
    print(emis[(emis.in1 == 14007) & (emis.campania == 2023)].round(3).to_string(index=False))

# Paso 6. Anomalías respecto de la climatología de las campañas previas
def anomalias(emis):
    a = emis.sort_values("campania").copy()
    g = a.groupby(["in1", "emision"])
    for col in ["lluvia_acum", "calor_acum", "humedad", "NDVI"]:
        a[col + "_media"] = g[col].transform(lambda s: s.expanding().mean().shift(1))
        a[col + "_desvio"] = g[col].transform(lambda s: s.expanding().std().shift(1))
    a["lluvia_anom"] = (100 * (a.lluvia_acum / a.lluvia_acum_media - 1)).fillna(0).where(a.lluvia_acum_media.notna())
    a["calor_anom"] = a.calor_acum - a.calor_acum_media
    a["humedad_anom"] = (a.humedad - a.humedad_media) / a.humedad_desvio
    a["NDVI_anom"] = (a.NDVI - a.NDVI_media) / a.NDVI_desvio
    return a[["in1", "campania", "emision", "lluvia_anom", "calor_anom", "humedad_anom", "NDVI_anom"]]

if __name__ == "__main__":
    an = anomalias(emis)
    an.to_csv("datos/anomalias.csv", index=False)
    print(an[(an.in1 == 14007) & (an.campania == 2022)].round(2).to_string(index=False))

# Paso 7. RONI del último trimestre publicado al día 1 de cada emisión (CPC)
TRIMESTRE = {10: "JJA", 11: "JAS", 12: "ASO", 1: "SON", 2: "OND", 3: "NDJ"}

def agregar_roni(an):
    r = pd.read_csv("datos/roni.txt", sep=r"\s+")
    r = r.rename(columns={"SEAS": "trimestre", "YR": "campania", "ANOM": "roni"})
    an = an.assign(trimestre=an.emision.map(TRIMESTRE))
    return an.merge(r, on=["trimestre", "campania"], how="left").drop(columns="trimestre")

if __name__ == "__main__":
    final = agregar_roni(an)
    final.to_csv("datos/variables.csv", index=False)
    print(final.roni.isna().sum(), "faltantes de RONI")
    print(final[final.in1 == 14007].groupby("campania").roni.first().loc[[2010, 2015, 2022]])
