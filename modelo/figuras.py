import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

def coma(ax):
    f = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",").replace("-", "−"))
    ax.yaxis.set_major_formatter(f)
    if ax.get_xlabel() != "Mes de emisión":
        ax.xaxis.set_major_formatter(f)

plt.rcParams.update({"font.family": ["Arial", "Liberation Sans"], "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
MESES = ["Oct", "Nov", "Dic", "Ene", "Feb", "Mar"]
t = pd.read_csv("salidas/tabla_por_emision.csv")
r = pd.read_csv("resultados_ridge.csv")

# Habilidad por emisión con intervalo del 95 %
fig, ax = plt.subplots(figsize=(6, 3.5))
x = np.arange(6)
ax.errorbar(x, t.habilidad, yerr=[t.habilidad - t.IC_inf, t.IC_sup - t.habilidad], fmt="o-", color="#1f4e79", capsize=4)
ax.axhline(0, color="grey", lw=0.8)
# Recta ajustada sobre los seis meses (prueba de H3)
b = np.polyfit(x, t.habilidad, 1)
ax.plot(x, np.polyval(b, x), color="#c55a11", lw=1.2, ls="--", label=f"Recta ajustada, {b[0]:+.3f} por mes".replace(".", ","))
ax.legend(frameon=False, loc="upper left")
ax.set_xticks(x, MESES); ax.set_xlabel("Mes de emisión"); ax.set_ylabel("Índice de habilidad, ecuación (5)")
coma(ax); fig.tight_layout(); fig.savefig("salidas/fig_habilidad.png", dpi=300)

# Confiabilidad de febrero con bandas de consistencia
f = r[r.emision == 2].copy()
f["tramo"] = pd.cut(f.p_mala, [0, .1, .2, .3, .5, 1], include_lowest=True)
rng = np.random.default_rng(2026)
k = []
for _, g in f.groupby("tramo", observed=True):
    sim = (rng.random((2000, len(g))) < g.p_mala.to_numpy()).mean(axis=1)
    k.append((g.p_mala.mean(), g.mala.mean(), *np.percentile(sim, [2.5, 97.5]), len(g)))
k = pd.DataFrame(k, columns=["p", "o", "lo", "hi", "n"])
fig, ax = plt.subplots(figsize=(4.5, 4.5))
ax.plot([0, 1], [0, 1], color="grey", lw=0.8, ls="--")
ax.vlines(k.p, k.lo, k.hi, color="#9dc3e6", lw=6)
ax.plot(k.p, k.o, "o-", color="#1f4e79")
for _, q in k.iterrows():
    ax.annotate(f"n = {int(q.n)}", (q.p, q.o), textcoords="offset points", xytext=(-6, 8), ha="right", fontsize=8)
ax.set_xlim(0, 1); ax.set_ylim(0, 1)
ax.set_xlabel("Probabilidad pronosticada de campaña mala"); ax.set_ylabel("Frecuencia observada")
coma(ax); fig.tight_layout(); fig.savefig("salidas/fig_confiabilidad.png", dpi=300)

# Valor económico relativo según la razón C/L
c = pd.read_csv("salidas/curva_valor.csv")
fig, ax = plt.subplots(figsize=(6, 3.5))
for e, nombre, color in [(10, "Octubre", "#9dc3e6"), (2, "Febrero", "#1f4e79")]:
    q = c[c.emision == e]
    ax.plot(q.CL, q.valor, color=color, label=nombre)
ax.axhline(0, color="grey", lw=0.8); ax.axvline(0.15, color="grey", lw=0.8, ls=":")
ax.set_ylim(-0.5, 1); ax.set_xlim(0, 1)
ax.set_xlabel("Razón entre costo y pérdida, C/L"); ax.set_ylabel("Valor económico relativo, ecuación (10)")
ax.legend(frameon=False)
coma(ax); fig.tight_layout(); fig.savefig("salidas/fig_valor.png", dpi=300)
print("listo")
