# Boletín mensual de pronóstico (Tabla 12, sección VI.4)
# Lee las salidas del modelo principal y genera, por emisión, un PDF de dos páginas A4, sus PNG y un CSV.
# Uso, python boletin.py            (las dos emisiones del prototipo)
#      python boletin.py 2022 2     (campaña 2022/23, emisión de febrero)
import re, subprocess, sys
from pathlib import Path
from statistics import NormalDist
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.path import Path as MPath
from matplotlib.patches import Polygon, Rectangle, FancyBboxPatch
from matplotlib.backends.backend_pdf import PdfPages

AQUI = Path(__file__).resolve().parent
MODELO = AQUI.parent / "modelo"
SALIDAS = AQUI / "salidas"

def version():
    """Versión del repositorio con que se genera el boletín (el último commit)"""
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=AQUI, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "sin versión"

COMMIT = version()
PROTOTIPO = [(2022, 2), (2024, 2)]

FUENTE = "Arial" if "Arial" in {t.name for t in font_manager.fontManager.ttflist} else "Liberation Sans"
plt.rcParams.update({"font.family": FUENTE, "font.size": 8, "pdf.fonttype": 42,
                     "axes.linewidth": 0.5, "hatch.linewidth": 0.4})
TINTA, GRIS, GRIS2, FILETE, FONDO, ACENTO = "#1f2328", "#5f6368", "#9aa0a6", "#d9d9d9", "#f4f2ee", "#9b2c1f"
EM = [10, 11, 12, 1, 2, 3]
MES = {10: "octubre", 11: "noviembre", 12: "diciembre", 1: "enero", 2: "febrero", 3: "marzo", 4: "abril"}
FIN = {10: "30 de septiembre", 11: "31 de octubre", 12: "30 de noviembre", 1: "31 de diciembre", 2: "31 de enero"}
Z80 = NormalDist().inv_cdf(0.9)

def num(v, d=0, signo=False):
    v = round(float(v), d) + 0.0
    s = f"{abs(v):,.{d}f}".replace(",", "x").replace(".", ",").replace("x", ".")
    return ("−" if v < 0 else "+" if signo and v > 0 else "") + s

pct = lambda p: "menos de 1 %" if p < 0.005 else f"{num(100 * p)} %"
corto = lambda n: n.replace("Presidente Roque Sáenz Peña", "Pte. Roque Sáenz Peña")
camp_txt = lambda c: f"{c}/{(c + 1) % 100:02d}"
anio = lambda c, e: c if e >= 10 else c + 1

# ------------------------------- datos y métricas -------------------------------
R = pd.read_csv(MODELO / "resultados_ridge.csv")
GEO = {}
for l in open(AQUI / "cordoba_departamentos.txt", encoding="utf-8"):
    if not l.startswith("#") and l.strip():
        n, c = l.strip().split("|")
        GEO[n] = np.array([[-float(a) for a in p.split(",")] for p in c.split()])

def indices(g):
    """Habilidad (ecuación 5) e índice de Brier (ecuación 7), con intervalo del 95 % por remuestreo de campañas"""
    d = pd.DataFrame({"c": g.campania, "em": (g["T"] * (g.A - g.A_hat)) ** 2, "et": (g["T"] * g.A) ** 2,
                      "bm": (g.p_mala - g.mala) ** 2, "bh": (g.p_hist - g.mala) ** 2})
    S = d.groupby("c")[["em", "et", "bm", "bh"]].sum().to_numpy(float)
    f = lambda s: np.stack([1 - s[..., 0] / s[..., 1], 1 - s[..., 2] / s[..., 3]], -1)
    idx = np.random.default_rng(2026).integers(0, len(S), (2000, len(S)))   # mismo remuestreo que pruebas.py
    ic = np.percentile(f(S[idx].sum(1)), [2.5, 97.5], axis=0)
    return f(S.sum(0)), ic

def curva_confiabilidad(g):
    tramo = pd.cut(g.p_mala, [0, .1, .2, .3, .5, 1], include_lowest=True)
    rng = np.random.default_rng(2026); k = []
    for t, q in g.groupby(tramo, observed=True):
        sim = (rng.random((2000, len(q))) < q.p_mala.to_numpy()).mean(axis=1)
        k.append((q.p_mala.mean(), q.mala.mean(), *np.percentile(sim, [2.5, 97.5]), len(q), t.left, t.right))
    return np.array(k)

def preparar(c, e):
    g = R[(R.campania == c) & (R.emision == e)].copy()
    g["mediana"] = g["T"] * (1 + g.A_hat)
    g["inf80"], g["sup80"] = g["T"] * (1 + g.A_hat - Z80 * g.sigma), g["T"] * (1 + g.A_hat + Z80 * g.sigma)
    g["umbral"] = g["T"] * (1 + g.A_hat + g.sigma * g.p_mala.map(NormalDist().inv_cdf))   # inversa de la ecuación (11)
    ant = EM[EM.index(e) - 1] if e != 10 else None
    prev = R[(R.campania == c) & (R.emision == ant)].set_index("in1").p_mala if ant else pd.Series(dtype=float)
    g["p_anterior"] = g.in1.map(prev)
    return g.sort_values("p_mala", ascending=False), ant

# ------------------------------- dibujo -------------------------------
LOGO = [(k, [np.array([p.split() for p in t.split("L")], float) for t in re.findall(r"M([^Z]+)Z", d)])
        for k, d in re.findall(r'fill="(#\w+)"[^>]*? d="([^"]+)"', (AQUI / "logo.svg").read_text(encoding="utf-8"))]

W, H, M = 8.27, 11.69, 0.6
fx = lambda x: x / W
fy = lambda y: 1 - y / H
linea = lambda f, y, color, lw, x0=M, x1=W - M: f.add_artist(plt.Line2D([fx(x0), fx(x1)], [fy(y)] * 2, color=color, lw=lw))

def marco(f, pagina):
    f.text(fx(M), fy(0.42), "PRONÓSTICO PROBABILÍSTICO DEL RENDIMIENTO DE SOJA EN CÓRDOBA", fontsize=7, color=GRIS)
    f.text(fx(W - M), fy(0.42), f"Página {pagina} de 2", fontsize=7, color=GRIS, ha="right")
    linea(f, 0.52, TINTA, 0.8); linea(f, H - 0.62, FILETE, 0.5)
    f.text(fx(M), fy(H - 0.45), "Prototipo retrospectivo, calculado solo con las campañas anteriores a la que se pronostica.", fontsize=6.5, color=ACENTO, weight="bold")
    f.text(fx(W - M), fy(H - 0.45), "Todas las cifras, en el CSV que acompaña al boletín", fontsize=6.5, color=GRIS, ha="right")

def logo(f, derecha, arriba, lado):
    """Dibuja logo.svg (cuadro de 100 x 100) como vector, en pulgadas, con su borde derecho y superior en esa posición"""
    P = np.vstack([p for _, ps in LOGO for p in ps]); x1, y0 = P[:, 0].max(), P[:, 1].min(); q = lado / 100
    for color, ps in LOGO:
        for p in ps:
            f.add_artist(Polygon(np.c_[fx(derecha + (p[:, 0] - x1) * q), fy(arriba + (p[:, 1] - y0) * q)], closed=True, fc=color, ec="none", transform=f.transFigure))

def seccion(f, y, titulo, sub=None, x=M):
    f.text(fx(x), fy(y), titulo, fontsize=11, color=TINTA, weight="bold")
    if sub: f.text(fx(x), fy(y + 0.2), sub, fontsize=7.4, color=GRIS)

def sobrio(ax):
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    for s in ("left", "bottom"): ax.spines[s].set_color(GRIS2)
    ax.tick_params(colors=GRIS, labelsize=6.8, length=2, width=0.5)

def punto_interior(p):
    xx, yy = np.meshgrid(np.linspace(p[:, 0].min(), p[:, 0].max(), 60), np.linspace(p[:, 1].min(), p[:, 1].max(), 60))
    q = np.c_[xx.ravel(), yy.ravel()]; q = q[MPath(p).contains_points(q)]
    d = np.full(len(q), np.inf)
    for a, b in zip(p[:-1], p[1:]):
        ab = b - a; t = np.clip(((q - a) @ ab) / (ab @ ab + 1e-12), 0, 1)
        d = np.minimum(d, np.hypot(*(q - (a + t[:, None] * ab)).T))
    return q[np.argmax(d)]
FIJOS = {"Tulumba": (-63.75, -30.33), "Santa María": (-64.25, -31.7), "General San Martín": (-63.28, -32.68)}

def clases_riesgo(fh):
    h = num(100 * fh)
    return [(-1, fh, "#e9e6df", f"Hasta {h} %, normal o menor"), (fh, .3, "#f2c9a8", f"{h} a 30 %"),
            (.3, .5, "#de8a5f", "30 a 50 %"), (.5, .7, "#b8472d", "50 a 70 %"), (.7, 1.01, "#7a1d12", "Más de 70 %")]

def dibujar_mapa(ax, g, color, cuerpo=7.2):
    P = dict(zip(g.departamento, g.p_mala))
    assert set(P) <= set(GEO), set(P) - set(GEO)
    for n, p in GEO.items():
        if n in P: ax.add_patch(Polygon(p, closed=True, fc=color(P[n]), ec="white", lw=0.7))
        else: ax.add_patch(Polygon(p, closed=True, fc="white", ec=FILETE, lw=0.5, hatch="////"))
    ax.set_xlim(-65.9, -61.6); ax.set_ylim(-35.15, -29.4); ax.set_aspect(1 / np.cos(np.radians(32.3))); ax.axis("off")
    for n, p in P.items():
        x, y = FIJOS[n] if n in FIJOS else punto_interior(GEO[n])
        ax.text(x, y, "<1" if p < .005 else num(100 * p), fontsize=cuerpo * .77 if n == "Capital" else cuerpo, ha="center", va="center",
                weight="bold", color="white" if p > .5 else TINTA)

def figura_mapas():
    """Los mapas de las dos emisiones del prototipo, lado a lado, para el cuerpo del TFM"""
    f, ejes = plt.subplots(1, 2, figsize=(6.3, 4.5))
    f.subplots_adjust(left=0, right=1, top=0.9, bottom=0.12, wspace=0)
    for ax, (c, e) in zip(ejes, PROTOTIPO):
        g, _ = preparar(c, e); fh = g.p_hist.iloc[0]; cl = clases_riesgo(fh)
        dibujar_mapa(ax, g, lambda p: next(k for lo, hi, k, _ in cl if lo < p <= hi), 8)
        ax.set_title(f"1 de {MES[e]} de {anio(c, e)}, campaña {camp_txt(c)}\nRiesgo normal, {num(100 * fh)} %", fontsize=9.5, color=TINTA)
    ets = ["Normal o menor", "Hasta 30 %", "30 a 50 %", "50 a 70 %", "Más de 70 %", "Sin pronóstico"]
    h = [Rectangle((0, 0), 1, 1, fc=k) for _, _, k, _ in cl] + [Rectangle((0, 0), 1, 1, fc="white", ec=GRIS2, hatch="////", lw=0.5)]
    f.legend(h, ets, loc="lower center", ncol=6, frameon=False, fontsize=8, handlelength=1.3, columnspacing=1.2, handletextpad=0.5)
    f.savefig(SALIDAS / "fig_boletin_mapas.png", dpi=300); plt.close(f)

def boletin(c, e):
    g, ant = preparar(c, e)
    a, fh, sigma, roni = anio(c, e), g.p_hist.iloc[0], g.sigma.iloc[0], g.roni.iloc[0]
    mes, sig = MES[e], (e % 12) + 1
    # Todo el desempeño se mide solo con las campañas anteriores a la que se pronostica
    previas = R[R.campania < c]; de_mes = previas[previas.emision == e]
    if de_mes.empty: raise SystemExit("No hay campañas evaluadas antes de esa emisión")
    (hab, bss), ic = indices(de_mes); n_camp = de_mes.campania.nunique()
    clases = clases_riesgo(fh)
    color = lambda p: next(k for lo, hi, k, _ in clases if lo < p <= hi)

    # ---------------- página 1 ----------------
    f = plt.figure(figsize=(W, H)); marco(f, 1); logo(f, W - M, 0.62, 0.6)
    f.text(fx(M), fy(1.0), "Boletín mensual de riesgo de campaña mala", fontsize=19, color=TINTA, weight="bold")
    f.text(fx(M), fy(1.32), f"Soja, campaña {camp_txt(c)}, 19 departamentos de Córdoba", fontsize=10, color=GRIS)
    f.add_artist(FancyBboxPatch((fx(W - M - 1.75), fy(1.36)), fx(1.75), 0.017, boxstyle="round,pad=0,rounding_size=0.002",
                                fc="none", ec=ACENTO, lw=0.8, transform=f.transFigure))
    f.text(fx(W - M - 0.875), fy(1.36) + 0.008, "EMISIÓN RETROSPECTIVA", fontsize=7, color=ACENTO, weight="bold", ha="center", va="center")
    ficha = [("Emisión", f"1 de {mes} de {a}"), ("Datos hasta el", f"{FIN.get(e, 'último día de febrero')} de {a - (e == 1)}"),
             ("Código", f"commit {COMMIT}"), ("Próxima emisión", f"1 de {MES[sig]} de {a + (e == 12)}" if e != 3 else "Octubre")]
    ancho = (W - 2 * M) / 4
    for i, (k, v) in enumerate(ficha):
        f.text(fx(M + i * ancho), fy(1.64), k, fontsize=7, color=GRIS)
        f.text(fx(M + i * ancho), fy(1.82), v, fontsize=8.2, color=TINTA)
    sobre, alto, media = int((g.p_mala > fh).sum()), g.iloc[0], g.p_mala.mean()
    claves = [(f"{sobre} de 19", "departamentos con riesgo\nmayor que el normal", sobre > 9),
              (pct(alto.p_mala), f"riesgo más alto,\n{corto(alto.departamento)}", alto.p_mala > .3),
              (pct(media), f"riesgo medio de los departamentos,\nfrente a {num(100 * fh)} % normal", media > fh),
              (num(bss, 2), f"índice de habilidad de Brier en {mes},\nIC 95 % de {num(ic[0, 1], 2)} a {num(ic[1, 1], 2)}", False)]
    linea(f, 2.05, FILETE, 0.5); linea(f, 3.05, FILETE, 0.5)
    for i, (v, t, rojo) in enumerate(claves):
        f.text(fx(M + i * ancho), fy(2.5), v, fontsize=20, color=ACENTO if rojo else TINTA, weight="bold")
        f.text(fx(M + i * ancho), fy(2.64), t, fontsize=7, color=GRIS, va="top", linespacing=1.35)

    seccion(f, 3.36, "Mapa de riesgo", "Probabilidad de campaña mala, en %, frente a la frecuencia histórica")
    ax = f.add_axes([fx(M - 0.1), fy(7.05), fx(3.75), 3.4 / H])
    dibujar_mapa(ax, g, color)
    xl, yl = M + 3.85, 3.85
    f.text(fx(xl), fy(yl), "Probabilidad de campaña mala", fontsize=7.8, color=TINTA, weight="bold")
    for i, (_, _, k, et) in enumerate(clases + [(0, 0, "white", "Sin pronóstico, serie incompleta")]):
        yy = yl + 0.22 + i * 0.2
        f.add_artist(Rectangle((fx(xl), fy(yy + 0.055)), fx(0.22), 0.11 / H, fc=k, ec=FILETE if i == 5 else "none", lw=0.5,
                               hatch="////" if i == 5 else None, transform=f.transFigure))
        f.text(fx(xl + 0.3), fy(yy), et, fontsize=7.2, color=GRIS if i == 5 else TINTA, va="center_baseline")
    f.text(fx(xl), fy(yl + 1.65), "Cómo leer el mapa", fontsize=7.8, color=TINTA, weight="bold")
    f.text(fx(xl), fy(yl + 1.76),
           "Una campaña es mala cuando el rendimiento cae, respecto\nde su tendencia, más que en el percentil 15 de la historia\n"
           f"del departamento. En las campañas anteriores eso pasó\nen el {num(100 * fh)} % de los casos, que es el riesgo normal.", fontsize=7.4, color=TINTA, va="top", linespacing=1.45)

    seccion(f, 7.35, "Tabla por departamento", "Rendimientos en kg/ha, ordenados de mayor a menor probabilidad de campaña mala")
    yt, dy, x0, x1 = 7.86, 0.13, M + 4.75, M + 5.95
    for t, x, ha in [("Departamento", M, "left"), ("Tendencia", M + 2.55, "right"), ("Mediana", M + 3.3, "right"),
                     ("Intervalo del 80 %", M + 4.5, "right"), ("Probabilidad de campaña mala", x0, "left"), ("Frecuencia\nhistórica", W - M, "right")]:
        f.text(fx(x), fy(yt), t, fontsize=7, color=GRIS, ha=ha, va="bottom", linespacing=1.1)
    linea(f, yt + 0.05, TINTA, 0.6)
    for i, r in enumerate(g.itertuples()):
        top = yt + 0.05 + i * dy; y = top + 0.72 * dy; yb = top + 0.5 * dy
        if i % 2: f.add_artist(Rectangle((fx(M), fy(top + dy)), fx(W - 2 * M), dy / H, fc=FONDO, ec="none", transform=f.transFigure, zorder=0))
        f.text(fx(M), fy(y), corto(r.departamento), fontsize=7.2, color=TINTA)
        f.text(fx(M + 2.55), fy(y), num(round(r.T, -1)), fontsize=7.2, color=GRIS, ha="right")
        f.text(fx(M + 3.3), fy(y), num(round(r.mediana, -1)), fontsize=7.2, color=TINTA, ha="right", weight="bold")
        f.text(fx(M + 4.5), fy(y), f"{num(round(r.inf80, -1))} a {num(round(r.sup80, -1))}", fontsize=7.2, color=TINTA, ha="right")
        for q, k in [(1, "#dedad2"), (r.p_mala, ACENTO if r.p_mala > fh else GRIS2)]:
            f.add_artist(Rectangle((fx(x0), fy(yb + 0.03)), fx((x1 - x0) * q), 0.06 / H, fc=k, ec="none", transform=f.transFigure))
        xf = x0 + (x1 - x0) * fh
        f.add_artist(plt.Line2D([fx(xf)] * 2, [fy(yb - 0.05), fy(yb + 0.05)], color=TINTA, lw=0.9))
        f.text(fx(x1 + 0.42), fy(y), "< 1 %" if r.p_mala < .005 else pct(r.p_mala), fontsize=7.2, color=TINTA, weight="bold", ha="right")
        f.text(fx(W - M), fy(y), pct(r.p_hist), fontsize=7.2, color=GRIS, ha="right")
    yf = yt + 0.05 + len(g) * dy; linea(f, yf, TINTA, 0.6)
    f.text(fx(M), fy(yf + 0.1),
           "La tendencia es el rendimiento esperado en una campaña normal. Según el modelo, el rendimiento cae dentro del intervalo en 8 de cada 10 casos.\n"
           "La marca vertical de cada barra es la frecuencia histórica de campañas malas, calculada con las campañas anteriores a esta emisión.",
           fontsize=6.6, color=GRIS, va="top", linespacing=1.4)

    # ---------------- página 2 ----------------
    f2 = plt.figure(figsize=(W, H)); marco(f2, 2)
    seccion(f2, 0.95, "Confianza del pronóstico", f"Desempeño fuera de muestra de las emisiones de {mes}, campañas {camp_txt(de_mes.campania.min())} a {camp_txt(de_mes.campania.max())}, {len(de_mes)} pronósticos")
    for y, v, k, t in [(1.75, hab, 0, "índice de habilidad,\nfrente a la tendencia"), (2.85, bss, 1, "índice de habilidad de Brier,\nfrente a la frecuencia histórica")]:
        f2.text(fx(M), fy(y), num(v, 2), fontsize=20, color=TINTA, weight="bold")
        f2.text(fx(M), fy(y + 0.12), f"{t}\nIC 95 % de {num(ic[0, k], 2)} a {num(ic[1, k], 2)}", fontsize=7.2, color=GRIS, va="top", linespacing=1.35)
    fmt = lambda v, _: f"{num(100 * v)} %"
    ax = f2.add_axes([fx(M + 2.35), fy(3.7), fx(2.1), 2.1 / H])
    k = curva_confiabilidad(de_mes)
    ax.plot([0, 1], [0, 1], color=GRIS2, lw=0.7, ls=(0, (3, 2)))
    ax.vlines(k[:, 0], k[:, 2], k[:, 3], color="#d9d3c7", lw=6)
    ax.plot(k[:, 0], k[:, 1], "o-", color=ACENTO, lw=1, ms=3.5)
    for q in k:   # cantidad de pronósticos sobre cada banda, o al costado si la banda llega al borde
        alto = q[3] > .95
        ax.text(q[0] + (.04 if alto else 0), .93 if alto else q[3] + .015, num(q[4]), fontsize=6.4, color=GRIS, ha="left" if alto else "center", va="center" if alto else "bottom")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_xticks([0, .25, .5, .75, 1]); ax.set_yticks([0, .25, .5, .75, 1])
    ax.xaxis.set_major_formatter(fmt); ax.yaxis.set_major_formatter(fmt)
    ax.set_xlabel("Probabilidad pronosticada", fontsize=7, color=GRIS); ax.set_ylabel("Frecuencia observada", fontsize=7, color=GRIS)
    ax.set_title(f"Curva de confiabilidad, {mes}", fontsize=7.8, color=TINTA, loc="left", weight="bold", pad=6); sobrio(ax)
    ax = f2.add_axes([fx(M + 5.0), fy(3.7), fx(2.07), 2.1 / H])
    b = [indices(previas[previas.emision == m])[0][1] for m in EM]
    ax.bar(range(6), b, width=0.6, color=[ACENTO if m == e else "#cfc9be" for m in EM])
    for x, v in enumerate(b):
        ax.text(x, v + (0.008 if v >= 0 else -0.008), num(v, 2), ha="center", va="bottom" if v >= 0 else "top", fontsize=6.6, color=TINTA)
    ax.axhline(0, color=GRIS, lw=0.6); ax.set_ylim(-0.3, 0.2); ax.set_yticks([-.3, -.2, -.1, 0, .1, .2])
    ax.set_xticks(range(6), ["Oct", "Nov", "Dic", "Ene", "Feb", "Mar"]); ax.yaxis.set_major_formatter(lambda v, _: num(v, 1))
    ax.set_title("Habilidad de Brier por mes de emisión", fontsize=7.8, color=TINTA, loc="left", weight="bold", pad=6); sobrio(ax)
    f2.text(fx(M + 2.35), fy(4.2),
            "Si los puntos siguen la diagonal, las probabilidades se cumplen. Las barras claras son las bandas de\n"
            "consistencia del 95 %, con la cantidad de pronósticos de cada tramo. Un índice de habilidad de cero\n"
            "equivale a la referencia y uno negativo es peor.",
            fontsize=6.6, color=GRIS, va="top", linespacing=1.4)

    yc = 4.95
    seccion(f2, yc, "Condiciones de la campaña", "Anomalías respecto de las campañas anteriores" + (f", y cambio del riesgo desde {MES[ant]}" if ant else ""))
    fase = "La Niña" if roni <= -.5 else "El Niño" if roni >= .5 else "Neutral"
    f2.add_artist(Rectangle((fx(W - M - 1.9), fy(yc + 0.22)), fx(1.9), 0.42 / H, fc=FONDO, ec="none", transform=f2.transFigure))
    f2.text(fx(W - M - 1.8), fy(yc - 0.04), "Fase del ENOS", fontsize=6.8, color=GRIS)
    f2.text(fx(W - M - 1.8), fy(yc + 0.13), f"{fase}, RONI {num(roni, 2)}", fontsize=8.6, color=TINTA, weight="bold")
    # columna, título, unidad, decimales, escala de color (con signo, + favorable), meses sin dato
    var = [("lluvia_anom", "Lluvia desde el\n1 de octubre, %", 0, 40, (10,)), ("humedad_anom", "Humedad del suelo\n0 a 100 cm, desvíos", 1, 2, ()),
           ("calor_anom", "Días con más de\n35 °C, días", 0, -15, (10, 11, 12)), ("NDVI_anom", "NDVI del último\nmes, desvíos", 1, 2, (10, 11))]
    yt, dy = yc + 0.76, 0.14; xc = [M + 2.45 + i * 1.0 for i in range(4)]
    f2.text(fx(M), fy(yt), "Departamento", fontsize=7, color=GRIS, va="bottom")
    for (_, t, *_), x in zip(var, xc): f2.text(fx(x), fy(yt), t, fontsize=6.8, color=GRIS, ha="center", va="bottom", linespacing=1.1)
    if ant: f2.text(fx(W - M), fy(yt), f"Riesgo en {MES[ant]}\ny en {mes}", fontsize=6.8, color=GRIS, ha="right", va="bottom", linespacing=1.1)
    linea(f2, yt + 0.05, TINTA, 0.6); cm = plt.get_cmap("BrBG")
    for i, r in enumerate(g.itertuples()):
        top = yt + 0.05 + i * dy; y = top + 0.72 * dy
        f2.text(fx(M), fy(y), corto(r.departamento), fontsize=7.2, color=TINTA)
        for (col, _, dec, esc, sin), x in zip(var, xc):
            v = getattr(r, col)
            if e in sin: f2.text(fx(x), fy(y), "sin dato", fontsize=6.6, ha="center", color=GRIS2); continue
            q = np.clip(v / esc, -1, 1)
            f2.add_artist(Rectangle((fx(x - 0.45), fy(top + dy - 0.012)), fx(0.9), (dy - 0.024) / H, fc=cm(0.5 + 0.36 * q), ec="none", transform=f2.transFigure))
            f2.text(fx(x), fy(y), num(v, dec, True), fontsize=7, ha="center", color="white" if abs(q) > .8 else TINTA)
        if ant:
            f2.text(fx(W - M - 0.62), fy(y), "< 1 %" if r.p_anterior < .005 else pct(r.p_anterior), fontsize=7.2, color=GRIS, ha="right")
            f2.text(fx(W - M - 0.48), fy(y), "→", fontsize=7, color=GRIS2, ha="center")
            f2.text(fx(W - M), fy(y), "< 1 %" if r.p_mala < .005 else pct(r.p_mala), fontsize=7.2, color=ACENTO if r.p_mala > fh else TINTA, ha="right", weight="bold")
    yf = yt + 0.05 + len(g) * dy; linea(f2, yf, TINTA, 0.6)
    f2.text(fx(M), fy(yf + 0.1), "Marrón, condición desfavorable para la soja. Verde, favorable. En los días de calor el signo se invierte, porque más días es peor.\n"
            "La lluvia es la diferencia porcentual con el promedio, los días de calor, la diferencia en días, y las otras dos, desvíos estándar.",
            fontsize=6.6, color=GRIS, va="top", linespacing=1.4)

    yg = yf + 0.75; n15, n30 = int((g.p_mala > .15).sum()), int((g.p_mala > .3).sum())
    actua = lambda n: "ninguno" if n == 0 else f"{n} de los 19"
    seccion(f2, yg, "Guía de lectura")
    f2.text(fx(M), fy(yg + 0.12),
            "El boletín entrega una probabilidad y no una recomendación.\nCada usuario la compara con su propia razón entre el costo de\nprotegerse (C) y la pérdida que evita (L), y se protege cuando\n"
            f"la probabilidad supera la razón C/L.\nEn esta emisión, con una razón de 0,15 se protegería en\n{actua(n15)} departamentos, y con una de 0,30, en {actua(n30)}.",
            fontsize=7.4, color=TINTA, va="top", linespacing=1.45)
    xa = M + 3.7
    seccion(f2, yg, "Advertencias", x=xa)
    # Advertencias según lo que se sabía a la fecha de emisión
    if bss <= 0:
        aviso = f"Con las {n_camp} campañas evaluadas, la probabilidad de {mes} no\nmejora a la frecuencia histórica. Conviene guiarse por esta."
    elif ic[0, 1] <= 0:
        aviso = f"La mejora de {mes} no es segura, porque su intervalo incluye\nel cero" + (
            " y depende sobre todo de la sequía de 2022/23." if e == 2 and c > 2022 else ".")
    else:
        aviso = f"La mejora de {mes} se apoya en solo {n_camp} campañas."
    bajos = k[k[:, 1] < k[:, 2]]   # tramos con menos campañas malas que las anunciadas, fuera de la banda
    if len(bajos):
        aviso += f"\nEntre {num(100 * max(bajos[0, 5], 0))} y {num(100 * bajos[-1, 6])} %, el modelo anunció más campañas malas\nde las que hubo."
    f2.text(fx(xa), fy(yg + 0.12), aviso + "\nEl prototipo usa las versiones finales de los datos. En tiempo\nreal serían las preliminares y el NDVI de VIIRS.\n"
            "No capta granizo, plagas ni diferencias entre lotes.", fontsize=7.4, color=TINTA, va="top", linespacing=1.45)
    f2.text(fx(M), fy(H - 0.92), "Fuentes, SAGyP (rendimientos), CHIRPS (lluvia), ERA5-Land (humedad del suelo y temperatura), MODIS (NDVI) y NOAA (RONI).\n"
            "Modelo Ridge con distribución normal. Plan de análisis registrado en OSF, doi.org/10.17605/OSF.IO/EV4UD.", fontsize=6.4, color=GRIS, linespacing=1.35)

    # ---------------- salidas ----------------
    SALIDAS.mkdir(exist_ok=True); base = SALIDAS / f"boletin_{a}-{e:02d}"
    with PdfPages(f"{base}.pdf") as pdf: pdf.savefig(f); pdf.savefig(f2)
    f.savefig(f"{base}_p1.png", dpi=200); f2.savefig(f"{base}_p2.png", dpi=200); plt.close("all")
    t = g[["in1", "departamento", "T", "umbral", "mediana", "inf80", "sup80", "p_mala", "p_hist", "p_anterior", "lluvia_anom", "humedad_anom", "calor_anom", "NDVI_anom", "roni"]]
    t = t.rename(columns={"in1": "codigo_indec", "T": "tendencia_kgha", "umbral": "umbral_p15_kgha", "mediana": "mediana_kgha", "inf80": "inferior80_kgha", "sup80": "superior80_kgha"})
    t.insert(0, "emision", f"{a}-{e:02d}-01")
    t.round({c_: 0 for c_ in t if c_.endswith("kgha")}).round(4).to_csv(f"{base}.csv", index=False)
    z = g.set_index("departamento")
    print(f"{camp_txt(c)}, 1 de {mes}. Riesgo medio {media:.3f}, sobre lo normal {sobre}/19, C/L 0,15 {n15}, 0,30 {n30}")
    print(f"  ocurrió, malas {z.mala.sum()}/19, dentro del intervalo {((z.R >= z.inf80) & (z.R <= z.sup80)).sum()}/19, "
          f"umbral coherente {((z.R < z.umbral) == z.mala).all()}, medio observado {z.R.mean():.0f}, mediana {z.mediana.mean():.0f}")
    print(f"  índices {hab:.3f} {bss:.3f}, IC {ic.round(3).tolist()}, {n_camp} campañas, {len(de_mes)} pronósticos")

if __name__ == "__main__":
    for c, e in ([tuple(map(int, sys.argv[1:3]))] if len(sys.argv) > 2 else PROTOTIPO): boletin(c, e)
    if len(sys.argv) < 3: figura_mapas()
