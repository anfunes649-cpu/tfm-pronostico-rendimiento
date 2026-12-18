import numpy as np, pandas as pd
from scipy.stats import norm

r = pd.read_csv("resultados_ridge.csv")
B, EM, TRAMOS = 2000, [10, 11, 12, 1, 2, 3], [0, .1, .2, .3, .5, 1]
camp = np.sort(r.campania.unique())
idx = np.random.default_rng(2026).integers(0, len(camp), (B, len(camp)))

def murphy(g):
    t = pd.cut(g.p_mala, TRAMOS, include_lowest=True)
    k = g.groupby(t, observed=True).agg(n=("mala", "size"), p=("p_mala", "mean"), o=("mala", "mean"))
    o = g.mala.mean(); N = len(g)
    return (k.n * (k.p - k.o) ** 2).sum() / N, (k.n * (k.o - o) ** 2).sum() / N, o * (1 - o)

def crps(g):
    z = (g.A - g.A_hat) / g.sigma
    return np.mean(g["T"] * g.sigma * (z * (2 * norm.cdf(z) - 1) + 2 * norm.pdf(z) - 1 / np.sqrt(np.pi)))

filas = []
for e in EM:
    g = r[r.emision == e]
    em, et = (g["T"] * (g.A - g.A_hat)) ** 2, (g["T"] * g.A) ** 2
    S = pd.DataFrame({"m": em, "t": et, "c": g.campania}).groupby("c").sum().loc[camp].to_numpy()
    lo, hi = np.percentile(1 - S[idx, 0].sum(1) / S[idx, 1].sum(1), [2.5, 97.5])
    rel, res, unc = murphy(g)
    filas.append({"emision": e,
        "RMSE_modelo": np.sqrt(em.mean()), "RMSE_tendencia": np.sqrt(et.mean()),
        "MAE_modelo": np.mean(np.sqrt(em)), "MAE_tendencia": np.mean(np.sqrt(et)),
        "habilidad": 1 - em.sum() / et.sum(), "IC_inf": lo, "IC_sup": hi,
        "Brier": np.mean((g.p_mala - g.mala) ** 2), "confiabilidad": rel, "resolucion": res, "incertidumbre": unc,
        "CRPS": crps(g)})
tabla = pd.DataFrame(filas)
tabla.to_csv("salidas/tabla_por_emision.csv", index=False)

# Curva de valor económico para razones C/L de 0,01 a 0,99
curva = []
for e in EM:
    g = r[r.emision == e]; s = g.mala.mean()
    for a in np.arange(0.01, 1.0, 0.01):
        prot = g.p_mala > a
        ef = (a * prot.sum() + (~prot & g.mala).sum()) / len(g)
        ec = min(a, s)
        curva.append({"emision": e, "CL": round(a, 2), "valor": (ec - ef) / (ec - a * s)})
pd.DataFrame(curva).to_csv("salidas/curva_valor.csv", index=False)

pd.set_option("display.width", 200)
print(tabla.round(3).to_string(index=False))
