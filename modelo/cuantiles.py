import numpy as np, pandas as pd
from sklearn.linear_model import QuantileRegressor
from lightgbm import LGBMRegressor
from modelo import objetivo, panel, X_COLS, SIN_DATO, ALFAS
from comparaciones import ridge, interno

QS = np.round(np.arange(0.05, 0.96, 0.05), 2)

def cuant_lineal(tr, ts, cols):
    mu, sd = tr[cols].mean(), tr[cols].std()
    Z, Zt = (tr[cols] - mu) / sd, (ts[cols] - mu) / sd
    return np.column_stack([QuantileRegressor(quantile=q, alpha=0, solver="highs").fit(Z, tr.A).predict(Zt) for q in QS])

def cuant_lgbm(tr, ts, cols):
    return np.column_stack([LGBMRegressor(objective="quantile", alpha=q, n_estimators=100, max_depth=3,
        learning_rate=0.05, min_child_samples=20, verbose=-1).fit(tr[cols], tr.A).predict(ts[cols]) for q in QS])

def prob_cuantiles(Q, u):
    """Probabilidad de quedar bajo el umbral u, interpolando entre los cuantiles (ordenados para que no se crucen)"""
    return np.array([np.interp(ui, q, QS, left=0.01, right=0.99) for q, ui in zip(np.sort(Q, axis=1), u)])

def conforme(tr, ts, cols):
    alfa, _ = interno(tr, cols, ridge, ALFAS)
    X, err = tr.drop(columns=["T", "A"]), []
    for k in sorted(tr.campania.unique())[-5:]:
        d = X.merge(objetivo(k), on=["in1", "campania"])
        t, v = d[d.campania < k], d[d.campania == k]
        err += list(v.A - ridge(t, cols, alfa)(v))
    return ridge(tr, cols, alfa)(ts), np.array(err)

def evaluar(tipo):
    res = []
    for c in range(2010, 2025):
        y = objetivo(c)
        u = y[y.campania < c].groupby("in1").A.apply(lambda a: np.percentile(a, 15))
        prev = y[y.campania < c]
        ph = (prev.A < prev.in1.map(u)).groupby(prev.in1).mean()
        for e in [10, 11, 12, 1, 2, 3]:
            cols = [x for x in X_COLS if e not in SIN_DATO.get(x, ())]
            dat = y.merge(panel[panel.emision == e], on=["in1", "campania"]).dropna(subset=cols)
            tr, ts = dat[dat.campania < c], dat[dat.campania == c].copy()
            uu = ts.in1.map(u).to_numpy()
            if tipo == "conforme":
                a_hat, err = conforme(tr, ts, cols)
                ts["A_hat"] = a_hat
                ts["p_mala"] = ((a_hat[:, None] + err[None, :]) < uu[:, None]).mean(axis=1)
            else:
                Q = (cuant_lineal if tipo == "cuantiles" else cuant_lgbm)(tr, ts, cols)
                ts["A_hat"] = np.sort(Q, axis=1)[:, list(QS).index(0.5)]
                ts["p_mala"] = prob_cuantiles(Q, uu)
            ts["mala"], ts["p_hist"] = ts.A < ts.in1.map(u), ts.in1.map(ph)
            res.append(ts)
    return pd.concat(res)

if __name__ == "__main__":
    for tipo in ["cuantiles", "lgbm_cuantiles", "conforme"]:
        r = evaluar(tipo)
        r.to_csv(f"salidas/resultados_{tipo}.csv", index=False)
        print(f"\n{tipo}: emisión, habilidad MSE, habilidad Brier")
        for e, g in r.groupby("emision", sort=False):
            hm = 1 - ((g.A - g.A_hat) ** 2 * g["T"] ** 2).sum() / ((g.A * g["T"]) ** 2).sum()
            hb = 1 - ((g.p_mala - g.mala) ** 2).sum() / ((g.p_hist - g.mala) ** 2).sum()
            print(e, round(hm, 3), round(hb, 3))
