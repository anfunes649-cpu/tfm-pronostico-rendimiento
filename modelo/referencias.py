import numpy as np, pandas as pd
from sklearn.isotonic import IsotonicRegression
from modelo import objetivo, panel

def fase(roni):
    return np.where(roni < -0.5, "Niña", np.where(roni > 0.5, "Niño", "Neutral"))

def enos():
    res = []
    for c in range(2010, 2025):
        y = objetivo(c)
        u = y[y.campania < c].groupby("in1").A.apply(lambda a: np.percentile(a, 15))
        for e in [10, 11, 12, 1, 2, 3]:
            d = y.merge(panel[panel.emision == e][["in1", "campania", "emision", "roni"]], on=["in1", "campania"])
            d["fase"], d["mala"] = fase(d.roni), d.A < d.in1.map(u)
            tr, ts = d[d.campania < c], d[d.campania == c].copy()
            misma = tr[tr.fase == ts.fase.iloc[0]]
            if misma.campania.nunique() < 3:   # muy pocas campañas en esa fase: se usan todas
                misma = tr
            ts["A_hat"] = ts.in1.map(misma.groupby("in1").A.mean())
            ts["p_mala"] = ts.in1.map(misma.groupby("in1").mala.mean())
            ts["p_hist"] = ts.in1.map(tr.groupby("in1").mala.mean())
            res.append(ts)
    return pd.concat(res)

def isotonica(r):
    r = r.copy(); r["p_iso"] = r.p_mala
    for e in r.emision.unique():
        for c in range(2011, 2025):
            prev = r[(r.emision == e) & (r.campania < c)]
            m = (r.emision == e) & (r.campania == c)
            iso = IsotonicRegression(y_min=0, y_max=1, out_of_bounds="clip").fit(prev.p_mala, prev.mala)
            r.loc[m, "p_iso"] = iso.predict(r.loc[m, "p_mala"])
    return r

def habilidades(g, p="p_mala"):
    hm = 1 - ((g.A - g.A_hat) ** 2 * g["T"] ** 2).sum() / ((g.A * g["T"]) ** 2).sum()
    hb = 1 - ((g[p] - g.mala) ** 2).sum() / ((g.p_hist - g.mala) ** 2).sum()
    return round(hm, 3), round(hb, 3)

if __name__ == "__main__":
    r = enos(); r.to_csv("salidas/resultados_enos.csv", index=False)
    print("Climatología ENOS: emisión, habilidad MSE, habilidad Brier")
    for e, g in r.groupby("emision", sort=False): print(e, *habilidades(g))

    ri = isotonica(pd.read_csv("resultados_ridge.csv")); ri.to_csv("salidas/resultados_isotonica.csv", index=False)
    print("\nRidge con isotónica: emisión, Brier sin y con recalibrar")
    for e, g in ri.groupby("emision", sort=False): print(e, habilidades(g)[1], habilidades(g, "p_iso")[1])
    f = ri[ri.emision == 2].copy(); f["tramo"] = pd.cut(f.p_iso, [0, .1, .2, .3, .5, 1], include_lowest=True)
    print("\nConfiabilidad de febrero recalibrada")
    print(f.groupby("tramo", observed=True).agg(p=("p_iso", "mean"), frec=("mala", "mean"), n=("mala", "size")).round(3).to_string())
