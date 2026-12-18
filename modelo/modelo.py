import pandas as pd

# Rendimiento de soja total de Córdoba, 2000/01 a 2024/25 (SAGyP)
s = pd.read_csv("../linea_base/estimaciones-agricolas-2026-03.csv")
s = s[(s.cultivo == "soja total") & (s.provincia_id == 14) & s.anio.between(2000, 2024)]
s = s[s.rendimiento_kgxha > 0]
s = s.drop(columns="campania").rename(columns={"anio": "campania", "rendimiento_kgxha": "R"})
s["in1"] = s.departamento_id.astype(int)
# Solo los 19 departamentos con serie completa
completos = s.groupby("in1").campania.count().loc[lambda n: n == 25].index
s = s[s.in1.isin(completos)][["in1", "departamento", "campania", "R"]]

v = pd.read_csv("../panel/datos/variables.csv")
panel = s.merge(v, on=["in1", "campania"], how="left")

if __name__ == "__main__":
    print(s.in1.nunique(), "departamentos,", len(s), "campañas con rendimiento")
    print(len(panel), "filas;", panel.roni.isna().sum(), "sin variables")

import numpy as np
from sklearn.linear_model import Ridge
from scipy.stats import norm

X_COLS = ["lluvia_anom", "humedad_anom", "calor_anom", "NDVI_anom", "roni"]
ALFAS = np.logspace(-3, 3, 13)

def objetivo(c):
    """Anomalía relativa A = (R - T) / T con la tendencia ajustada a las campañas previas a c"""
    filas = []
    for d_, g in s.groupby("in1"):
        prev = g[g.campania < c]
        b, a = np.polyfit(prev.campania, prev.R, 1)
        for k, r in zip(g.campania, g.R):
            if k <= c:
                t = a + b * k
                filas.append((d_, k, t, (r - t) / t))
    return pd.DataFrame(filas, columns=["in1", "campania", "T", "A"])

# Meses de emisión en que cada variable todavía no tiene datos
SIN_DATO = {
    "lluvia_anom": (10,),
    "calor_anom": (10, 11, 12),
    "NDVI_anom": (10, 11),
}

def ajustar(tr, cols, alfa):
    mu, sd = tr[cols].mean(), tr[cols].std()
    m = Ridge(alpha=alfa).fit((tr[cols] - mu) / sd, tr.A)
    return lambda x: m.predict((x[cols] - mu) / sd)

def elegir_alfa(tr, cols):
    """Elige alfa y estima sigma; en cada corte k la tendencia usa solo campañas previas a k"""
    X = tr.drop(columns=["T", "A"])
    cortes = []
    for k in sorted(tr.campania.unique())[-5:]:
        d = X.merge(objetivo(k), on=["in1", "campania"])
        cortes.append((d[d.campania < k], d[d.campania == k]))
    mejor = None
    for alfa in ALFAS:
        err = np.concatenate([v.A - ajustar(t, cols, alfa)(v) for t, v in cortes])
        mse = np.mean(err ** 2)
        if mejor is None or mse < mejor[0]:
            mejor = (mse, alfa, np.std(err))
    return mejor[1], mejor[2]

def evaluar():
    res = []
    for c in range(2010, 2025):
        y = objetivo(c)
        u = y[y.campania < c].groupby("in1").A.apply(lambda a: np.percentile(a, 15))
        for e in [10, 11, 12, 1, 2, 3]:
            cols = [x for x in X_COLS if e not in SIN_DATO.get(x, ())]
            dat = y.merge(panel[panel.emision == e], on=["in1", "campania"]).dropna(subset=cols)
            tr, ts = dat[dat.campania < c], dat[dat.campania == c].copy()
            alfa, sigma = elegir_alfa(tr, cols)
            ts["A_hat"] = ajustar(tr, cols, alfa)(ts)
            ts["sigma"], ts["alfa"] = sigma, alfa
            ts["p_mala"] = norm.cdf((ts.in1.map(u) - ts.A_hat) / sigma)
            ts["mala"] = ts.A < ts.in1.map(u)
            prev = y[y.campania < c]
            ts["p_hist"] = ts.in1.map((prev.A < prev.in1.map(u)).groupby(prev.in1).mean())
            res.append(ts)
    return pd.concat(res)

if __name__ == "__main__":
    r = evaluar()
    r.to_csv("resultados_ridge.csv", index=False)
    for e, g in r.groupby("emision", sort=False):
        rmse_m = np.sqrt(np.mean((g["T"] * (g.A - g.A_hat)) ** 2))
        rmse_t = np.sqrt(np.mean((g["T"] * g.A) ** 2))
        brier = np.mean((g.p_mala - g.mala) ** 2)
        print(e, len(g), g.mala.sum(), round(rmse_t), round(rmse_m), round(1 - rmse_m**2 / rmse_t**2, 3), round(brier, 3))
