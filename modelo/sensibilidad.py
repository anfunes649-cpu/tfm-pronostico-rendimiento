import numpy as np, pandas as pd
from scipy.stats import norm
from sklearn.linear_model import Ridge
from modelo import s as principal, panel, X_COLS, SIN_DATO, ALFAS

EM = [10, 11, 12, 1, 2, 3]
base = pd.read_csv("../linea_base/estimaciones-agricolas-2026-03.csv")
base = base[(base.provincia_id == 14) & base.anio.between(2000, 2024)].drop(columns="campania").rename(columns={"anio": "campania"})
base["in1"] = base.departamento_id.astype(int)
base = base[base.in1.isin(principal.in1.unique())]
SOJA1 = next(c for c in base.cultivo.unique() if c.startswith("soja") and "1" in c)

def serie(cultivo="soja total", sembrada=False):
    d = base[base.cultivo == cultivo].copy()
    d["R"] = d.produccion_tm * 1000 / d.superficie_sembrada_ha if sembrada else d.rendimiento_kgxha
    d["sup"] = d.superficie_sembrada_ha
    return d[["in1", "campania", "R", "sup"]]

def objetivo(s, c, grado):
    filas = []
    for d_, g in s.groupby("in1"):
        prev = g[g.campania < c]
        p = np.polyfit(prev.campania - 2000, prev.R, grado)
        for k, r, w in zip(g.campania, g.R, g.sup):
            if k <= c:
                t = np.polyval(p, k - 2000)
                filas.append((d_, k, t, (r - t) / t, w))
    return pd.DataFrame(filas, columns=["in1", "campania", "T", "A", "sup"])

def ridge(tr, cols, alfa):
    mu, sd = tr[cols].mean(), tr[cols].std()
    m = Ridge(alpha=alfa).fit((tr[cols] - mu) / sd, tr.A)
    return lambda x: m.predict((x[cols] - mu) / sd)

def interno(s, tr, cols, grado):
    X, cortes = tr.drop(columns=["T", "A", "sup"]), []
    for k in sorted(tr.campania.unique())[-5:]:
        d = X.merge(objetivo(s, k, grado), on=["in1", "campania"])
        cortes.append((d[d.campania < k], d[d.campania == k]))
    mejor = None
    for a in ALFAS:
        err = np.concatenate([v.A - ridge(t, cols, a)(v) for t, v in cortes])
        if mejor is None or np.mean(err ** 2) < mejor[0]:
            mejor = (np.mean(err ** 2), a, np.std(err))
    return mejor[1], mejor[2]

def evaluar(s, grado=1, pct=15):
    res = []
    for c in range(2010, 2025):
        y = objetivo(s, c, grado); prev = y[y.campania < c]
        u = prev.groupby("in1").A.apply(lambda a: np.percentile(a, pct))
        ph = (prev.A < prev.in1.map(u)).groupby(prev.in1).mean()
        for e in EM:
            cols = [x for x in X_COLS if e not in SIN_DATO.get(x, ())]
            dat = y.merge(panel[panel.emision == e].drop(columns=["R"]), on=["in1", "campania"]).dropna(subset=cols)
            tr, ts = dat[dat.campania < c], dat[dat.campania == c].copy()
            a, sigma = interno(s, tr, cols, grado)
            ts["A_hat"] = ridge(tr, cols, a)(ts)
            ts["p_mala"] = norm.cdf((ts.in1.map(u) - ts.A_hat) / sigma)
            ts["mala"], ts["p_hist"] = ts.A < ts.in1.map(u), ts.in1.map(ph)
            res.append(ts)
    return pd.concat(res)

def pruebas(r, ponderar=False):
    r = r.copy(); w = r.sup if ponderar else 1.0
    r["em"], r["et"] = w * (r["T"] * (r.A - r.A_hat)) ** 2, w * (r["T"] * r.A) ** 2
    r["bm"], r["bh"] = w * (r.p_mala - r.mala) ** 2, w * (r.p_hist - r.mala) ** 2
    prot = r.p_mala > 0.15
    r["h"], r["fa"], r["mi"] = w * (prot & r.mala), w * (prot & ~r.mala), w * (~prot & r.mala)
    r["n"], r["o"] = w * 1.0, w * r.mala
    camp = np.sort(r.campania.unique())
    idx = np.random.default_rng(2026).integers(0, len(camp), (2000, len(camp)))
    S = lambda e, c: r[r.emision == e].groupby("campania")[c].sum().loc[camp].to_numpy(float)
    hab = lambda X: 1 - X[..., 0] / X[..., 1]
    def vre(X):
        h, fa, mi, n, o = (X[..., i] for i in range(5)); s_ = o / n
        ef, ec = (0.15 * (h + fa) + mi) / n, np.minimum(0.15, s_)
        return np.where(ec - 0.15 * s_ > 0, (ec - ef) / np.where(ec - 0.15 * s_ > 0, ec - 0.15 * s_, 1), np.nan)
    fmt = lambda p, b: f"{p:+.3f} [{np.nanpercentile(b, 2.5):+.3f}; {np.nanpercentile(b, 97.5):+.3f}]"
    S1 = {e: S(e, ["em", "et"]) for e in EM}
    m0 = np.array([hab(S1[e].sum(0)) for e in EM])
    M = np.column_stack([hab(S1[e][idx].sum(1)) for e in EM])
    x = np.arange(6) - 2.5
    S2, S4 = S(2, ["bm", "bh"]), S(2, ["h", "fa", "mi", "n", "o"])
    return {"H1": fmt(m0[4], M[:, 4]), "H2": fmt(hab(S2.sum(0)), hab(S2[idx].sum(1))),
            "H3": fmt((m0 * x).sum() / (x ** 2).sum(), (M * x).sum(1) / (x ** 2).sum()),
            "H4": fmt(vre(S4.sum(0)), vre(S4[idx].sum(1)))}

if __name__ == "__main__":
    print("Serie de soja de primera:", SOJA1)
    r0 = evaluar(serie())
    variantes = {"Principal": (r0, False),
                 "Percentil 10": (evaluar(serie(), pct=10), False),
                 "Percentil 20": (evaluar(serie(), pct=20), False),
                 "Superficie sembrada": (evaluar(serie(sembrada=True)), False),
                 "Soja de primera": (evaluar(serie(SOJA1)), False),
                 "Tendencia cuadrática": (evaluar(serie(), grado=2), False),
                 "Ponderado por superficie": (r0, True)}
    tabla = pd.DataFrame({k: pruebas(r, p) for k, (r, p) in variantes.items()}).T
    tabla.to_csv("salidas/sensibilidad.csv")
    pd.set_option("display.width", 200)
    print(tabla.to_string())
