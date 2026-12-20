import numpy as np, pandas as pd

r = pd.read_csv("resultados_ridge.csv")
ALFA, B, EM = 0.15, 2000, [10, 11, 12, 1, 2, 3]
r["em"], r["et"] = (r["T"] * (r.A - r.A_hat)) ** 2, (r["T"] * r.A) ** 2
r["bm"], r["bh"] = (r.p_mala - r.mala) ** 2, (r.p_hist - r.mala) ** 2
prot = r.p_mala > ALFA
r["h"], r["fa"], r["mi"], r["n"], r["o"] = prot & r.mala, prot & ~r.mala, ~prot & r.mala, 1, r.mala

camp = np.sort(r.campania.unique())
idx = np.random.default_rng(2026).integers(0, len(camp), (B, len(camp)))
sumas = lambda e, c: r[r.emision == e].groupby("campania")[c].sum().loc[camp].to_numpy(float)
hab = lambda S: 1 - S[..., 0] / S[..., 1]
ic = lambda x: np.percentile(x, [2.5, 97.5])
def vre(S):
    h, fa, mi, n, o = (S[..., i] for i in range(5))
    s = o / n; ef = (ALFA * (h + fa) + mi) / n; ec = np.minimum(ALFA, s)
    return (ec - ef) / (ec - ALFA * s)
def informe(nombre, punto, boot):
    lo, hi = ic(boot)
    print(f"{nombre}: {punto:+.3f} [{lo:+.3f}; {hi:+.3f}] ->", "se sostiene" if lo > 0 else "se refuta")

S1 = {e: sumas(e, ["em", "et"]) for e in EM}
informe("H1 habilidad MSE, febrero", hab(S1[2].sum(0)), hab(S1[2][idx].sum(1)))
S2 = sumas(2, ["bm", "bh"])
informe("H2 habilidad Brier, febrero", hab(S2.sum(0)), hab(S2[idx].sum(1)))
x = np.arange(6) - 2.5
M = np.column_stack([hab(S1[e][idx].sum(1)) for e in EM])
m0 = np.array([hab(S1[e].sum(0)) for e in EM])
informe("H3 pendiente de la habilidad", (m0 * x).sum() / (x ** 2).sum(), (M * x).sum(1) / (x ** 2).sum())
S4 = sumas(2, ["h", "fa", "mi", "n", "o"])
informe("H4 valor económico en 0,15, febrero", vre(S4.sum(0)), vre(S4[idx].sum(1)))

print("\nHabilidad por emisión:", dict(zip(EM, m0.round(3))))
f = r[r.emision == 2].copy()
f["tramo"] = pd.cut(f.p_mala, [0, .1, .2, .3, .5, 1], include_lowest=True)
print("\nConfiabilidad, febrero")
print(f.groupby("tramo", observed=True).agg(p_media=("p_mala", "mean"), frecuencia=("mala", "mean"), n=("mala", "size")).round(3).to_string())

# Bandas de consistencia (Bröcker y Smith, 2007): frecuencias esperables si p_mala fuera correcta
rng = np.random.default_rng(2026)
print("\nBandas de consistencia, febrero")
for tramo, g in f.groupby("tramo", observed=True):
    p = g.p_mala.to_numpy()
    sim = (rng.random((B, len(p))) < p).mean(axis=1)
    lo, hi = np.percentile(sim, [2.5, 97.5])
    obs = g.mala.mean()
    print(f"{tramo}: observada {obs:.3f}, banda [{lo:.3f}; {hi:.3f}]", "fuera" if not lo <= obs <= hi else "dentro")

# Tabla 18: habilidad de Brier por emisión y descomposición de la frecuencia histórica
print("\nHabilidad de Brier por emisión")
for e in EM:
    S = sumas(e, ["bm", "bh"]); lo, hi = ic(hab(S[idx].sum(1)))
    print(f"{e}: {hab(S.sum(0)):+.3f} [{lo:+.3f}; {hi:+.3f}]")
k = f.groupby(pd.cut(f.p_hist, [0, .1, .2, .3, .5, 1], include_lowest=True), observed=True).agg(n=("mala", "size"), p=("p_hist", "mean"), o=("mala", "mean"))
print(f"Frecuencia histórica: confiabilidad {(k.n * (k.p - k.o) ** 2).sum() / len(f):.4f}, resolución {(k.n * (k.o - f.mala.mean()) ** 2).sum() / len(f):.4f}")
