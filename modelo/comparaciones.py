import numpy as np, pandas as pd
from scipy.stats import norm
from sklearn.linear_model import Ridge
from lightgbm import LGBMRegressor
from modelo import objetivo, panel, X_COLS, SIN_DATO, ALFAS

def ridge(tr, cols, alfa):
    mu, sd = tr[cols].mean(), tr[cols].std()
    m = Ridge(alpha=alfa).fit((tr[cols] - mu) / sd, tr.A)
    return lambda x: m.predict((x[cols] - mu) / sd)

def lgbm(tr, cols, _):
    m = LGBMRegressor(n_estimators=100, max_depth=3, learning_rate=0.05,
                      min_child_samples=20, verbose=-1).fit(tr[cols], tr.A)
    return lambda x: m.predict(x[cols])

def interno(tr, cols, ajuste, alfas):
    X = tr.drop(columns=["T", "A"])
    cortes = []
    for k in sorted(tr.campania.unique())[-5:]:
        d = X.merge(objetivo(k), on=["in1", "campania"])
        cortes.append((d[d.campania < k], d[d.campania == k]))
    mejor = None
    for a in alfas:
        err = np.concatenate([v.A - ajuste(t, cols, a)(v) for t, v in cortes])
        if mejor is None or np.mean(err ** 2) < mejor[0]:
            mejor = (np.mean(err ** 2), a, np.std(err))
    return mejor[1], mejor[2]

def evaluar(ajuste, alfas, cuadratico=False):
    res = []
    for c in range(2010, 2025):
        y = objetivo(c)
        u = y[y.campania < c].groupby("in1").A.apply(lambda a: np.percentile(a, 15))
        prev = y[y.campania < c]
        ph = (prev.A < prev.in1.map(u)).groupby(prev.in1).mean()
        for e in [10, 11, 12, 1, 2, 3]:
            cols = [x for x in X_COLS if e not in SIN_DATO.get(x, ())]
            dat = y.merge(panel[panel.emision == e], on=["in1", "campania"]).dropna(subset=cols)
            if cuadratico:
                for x in list(cols):
                    dat[x + "_2"] = dat[x] ** 2; cols.append(x + "_2")
            tr, ts = dat[dat.campania < c], dat[dat.campania == c].copy()
            a, sigma = interno(tr, cols, ajuste, alfas)
            ts["A_hat"], ts["sigma"] = ajuste(tr, cols, a)(ts), sigma
            ts["p_mala"] = norm.cdf((ts.in1.map(u) - ts.A_hat) / sigma)
            ts["mala"], ts["p_hist"] = ts.A < ts.in1.map(u), ts.in1.map(ph)
            res.append(ts)
    return pd.concat(res)

if __name__ == "__main__":
    for nombre, ajuste, alfas, cuad in [("Ridge cuadrático", ridge, ALFAS, True), ("LightGBM", lgbm, [None], False)]:
        r = evaluar(ajuste, alfas, cuad)
        r.to_csv(f"salidas/resultados_{nombre.split()[0].lower()}{'_cuad' if cuad else ''}.csv", index=False)
        print(f"\n{nombre}: emisión, habilidad MSE, habilidad Brier")
        for e, g in r.groupby("emision", sort=False):
            hm = 1 - ((g.A - g.A_hat) ** 2 * g["T"] ** 2).sum() / ((g.A * g["T"]) ** 2).sum()
            hb = 1 - ((g.p_mala - g.mala) ** 2).sum() / ((g.p_hist - g.mala) ** 2).sum()
            print(e, round(hm, 3), round(hb, 3))
