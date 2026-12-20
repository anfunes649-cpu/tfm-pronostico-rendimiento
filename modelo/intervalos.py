import numpy as np, pandas as pd
r = pd.read_csv("05_codigo/modelo/resultados_ridge.csv")
r["em"] = (r["T"] * (r.A - r.A_hat))**2
r["et"] = (r["T"] * r.A)**2
r["bm"] = (r.p_mala - r.mala)**2
r["b0"] = (0.15 - r.mala)**2
r["z"] = (r.A - r.A_hat) / r.sigma
for nombre, q in [("Todas", r), ("Sin 2022", r[r.campania != 2022])]:
    rng = np.random.default_rng(42)
    print(f"\n{nombre}: emision | MSE [IC 95 %] | Brier [IC 95 %] | media z | desvío z")
    for e in [10, 11, 12, 1, 2, 3]:
        g = q[q.emision == e]
        S = g.groupby("campania")[["em", "et", "bm", "b0"]].sum().to_numpy()
        B = S[rng.integers(0, len(S), (10000, len(S)))].sum(axis=1)
        t = S.sum(axis=0)
        out = []
        for a, b in [(0, 1), (2, 3)]:
            lo, hi = np.percentile(1 - B[:, a] / B[:, b], [2.5, 97.5])
            out.append(f"{1 - t[a]/t[b]:+.3f} [{lo:+.3f}; {hi:+.3f}]")
        print(e, "|", " | ".join(out), "|", f"{g.z.mean():+.2f} | {g.z.std():.2f}")
