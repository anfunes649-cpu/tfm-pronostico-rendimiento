"""Análisis exploratorios registrados (preregistro, pregunta 25).

1. Ridge con la lluvia del último mes, el EVI máximo desde el 1 de diciembre y el TVDI
   medio del último mes agregados a las cinco variables confirmatorias, de a una y las tres juntas.
2. Resultados por departamento del modelo principal, en febrero y marzo.
No cambian las pruebas de las hipótesis. Uso, desde 05_codigo/modelo:
    python exploratorios.py
"""
import numpy as np, pandas as pd
from scipy.stats import norm
from modelo import objetivo, panel, X_COLS, SIN_DATO, ajustar, elegir_alfa
from referencias import habilidades

# Variables exploratorias por departamento, campaña y emisión
m = pd.read_csv("../panel/datos/panel_mensual.csv")
m = m[m.in1 != 14028]
m["i"] = m.mes.map({9: 0, 10: 1, 11: 2, 12: 3, 1: 4, 2: 5})
EMISIONES = {1: 10, 2: 11, 3: 12, 4: 1, 5: 2, 6: 3}
filas = []
for e, em in EMISIONES.items():
    ult = m[m.i == e - 1].set_index(["in1", "campania"])
    t = pd.DataFrame(index=ult.index)
    t["emision"] = em
    t["lluvia_mes"] = ult.lluvia                                  # lluvia del último mes
    dic = m[(m.i >= 3) & (m.i < e)].groupby(["in1", "campania"]).EVI.max()
    t["EVI_max"] = dic.reindex(t.index)                           # máximo mensual desde diciembre
    filas.append(t.reset_index())
x = pd.concat(filas).sort_values("campania")
g = x.groupby(["in1", "emision"])
media = lambda c: g[c].transform(lambda s: s.expanding().mean().shift(1))
desvio = lambda c: g[c].transform(lambda s: s.expanding().std().shift(1))
x["lluvia_mes_anom"] = 100 * (x.lluvia_mes / media("lluvia_mes") - 1)
x["EVI_max_anom"] = (x.EVI_max - media("EVI_max")) / desvio("EVI_max")
tv = pd.read_csv("../panel/datos/tvdi_anomalias.csv")[["in1", "campania", "emision", "tvdi_anom"]]
x = x.merge(tv, on=["in1", "campania", "emision"], how="left")
pan = panel.merge(x[["in1", "campania", "emision", "lluvia_mes_anom", "EVI_max_anom", "tvdi_anom"]],
                  on=["in1", "campania", "emision"], how="left")

# Meses sin dato de cada variable exploratoria
SIN_EXP = {"EVI_max_anom": (10, 11, 12), "tvdi_anom": (10, 11)}

def evaluar(extra):
    res = []
    for c in range(2010, 2025):
        y = objetivo(c)
        u = y[y.campania < c].groupby("in1").A.apply(lambda a: np.percentile(a, 15))
        prev = y[y.campania < c]
        ph = (prev.A < prev.in1.map(u)).groupby(prev.in1).mean()
        for e in [10, 11, 12, 1, 2, 3]:
            cols = [v for v in X_COLS if e not in SIN_DATO.get(v, ())]
            cols += [v for v in extra if e not in SIN_EXP.get(v, ())]
            dat = y.merge(pan[pan.emision == e], on=["in1", "campania"]).dropna(subset=cols)
            tr, ts = dat[dat.campania < c], dat[dat.campania == c].copy()
            alfa, sigma = elegir_alfa(tr, cols)
            ts["A_hat"], ts["sigma"] = ajustar(tr, cols, alfa)(ts), sigma
            ts["p_mala"] = norm.cdf((ts.in1.map(u) - ts.A_hat) / sigma)
            ts["mala"], ts["p_hist"] = ts.A < ts.in1.map(u), ts.in1.map(ph)
            res.append(ts)
    return pd.concat(res)

if __name__ == "__main__":
    ri = pd.read_csv("resultados_ridge.csv")
    MODELOS = {"lluvia del último mes": ["lluvia_mes_anom"], "EVI máximo": ["EVI_max_anom"],
               "TVDI": ["tvdi_anom"], "las tres": ["lluvia_mes_anom", "EVI_max_anom", "tvdi_anom"]}
    print("Ridge principal: emisión, pares, habilidad MSE, BSS")
    for e in [10, 11, 12, 1, 2, 3]:
        print(e, (ri.emision == e).sum(), *habilidades(ri[ri.emision == e]))
    for nombre, extra in MODELOS.items():
        r = evaluar(extra)
        r.to_csv(f"salidas/resultados_exp_{extra[0].split('_')[0] if len(extra) == 1 else 'tres'}.csv", index=False)
        print(f"\nCinco variables + {nombre}: emisión, pares, habilidad MSE, BSS", flush=True)
        for e in [10, 11, 12, 1, 2, 3]:
            print(e, (r.emision == e).sum(), *habilidades(r[r.emision == e]))

    # Resultados por departamento del modelo principal
    print("\nPor departamento (Ridge principal): habilidad MSE y BSS en febrero y marzo, campañas malas")
    filas = []
    for d_, gd in ri.groupby("in1"):
        f, mz = gd[gd.emision == 2], gd[gd.emision == 3]
        filas.append((d_, gd.departamento.iloc[0], *habilidades(f), *habilidades(mz), int(f.mala.sum())))
    t = pd.DataFrame(filas, columns=["in1", "departamento", "hab_feb", "bss_feb", "hab_mar", "bss_mar", "malas"])
    t.to_csv("salidas/por_departamento.csv", index=False)
    print(t.to_string(index=False))
