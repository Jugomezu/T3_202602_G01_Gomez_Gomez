"""Diagnostico de M2 V1 (despues de calibrar): busca errores que se compensan detras del NSE global.

Compara M2 y M1 (V1, mismos bloques A y B) en: sesgo por percentil del caudal observado (bajos, medios, altos, picos),
cociente simulado/observado de los maximos anuales, sesgo mensual, parte de flujo base, y cuan plana es la funcion
objetivo cerca del optimo (cuantos juegos de parametros quedan a menos de 0.005, 0.01 y 0.02 de NSE del mejor).
Lee: resultados/m2/m2_V1_diaria.csv, evaluaciones_V1.csv; resultados/m1/m1_v1_diaria.csv. No corre modelos.
Salidas (resultados/m2/): diagnostico_V1_percentiles.csv, diagnostico_V1_mensual.csv, diagnostico_V1_equifinalidad.csv,
diagnostico_V1_resumen.csv
Uso: python codigo/17_diagnostico_m2_v1.py
"""
import numpy as np
import pandas as pd

import forzantes as f

BLOQUES = {"A": ("1999", "2010"), "B": ("2011", "2022")}
PERCENTILES = [(0, 50, "bajos (p0-50)"), (50, 90, "medios (p50-90)"), (90, 99, "altos (p90-99)"), (99, 100, "picos (p99-100)")]
SALIDA = f.RAIZ / "resultados/m2"

m2 = pd.read_csv(SALIDA / "m2_V1_diaria.csv", parse_dates=["fecha"], index_col="fecha")
m1 = pd.read_csv(f.RAIZ / "resultados/m1/m1_v1_diaria.csv", parse_dates=["fecha"], index_col="fecha")
ev = m2[m2.index > "1998-12-31"].dropna(subset=["q_obs"]).copy()
ev["q_m1"] = m1.q.reindex(ev.index)


def sesgo_pct(sim, obs):
    return 100 * (sim.sum() - obs.sum()) / obs.sum()


perc, mensual = [], []
for bloque, (a, b) in BLOQUES.items():
    d = ev.loc[a:b]
    for modelo, col in (("M2", "q"), ("M1", "q_m1")):
        for lo, hi, nombre in PERCENTILES:
            l, h = np.percentile(d.q_obs, [lo, hi])
            m = (d.q_obs >= l) & (d.q_obs <= h)
            perc.append({"bloque": bloque, "modelo": modelo, "grupo": nombre, "sesgo_pct": sesgo_pct(d[col][m], d.q_obs[m]),
                         "sim_sobre_obs_medio": d[col][m].mean() / d.q_obs[m].mean()})
        maximos = d.groupby(d.index.year).agg(sim=(col, "max"), obs=("q_obs", "max"))
        perc.append({"bloque": bloque, "modelo": modelo, "grupo": "maximo anual (mediana sim/obs)", "sesgo_pct": np.nan,
                     "sim_sobre_obs_medio": float((maximos.sim / maximos.obs).median())})
        for mes, g in d.groupby(d.index.month):
            mensual.append({"bloque": bloque, "modelo": modelo, "mes": mes, "sesgo_pct": sesgo_pct(g[col], g.q_obs)})
pd.DataFrame(perc).round(3).to_csv(SALIDA / "diagnostico_V1_percentiles.csv", index=False)
pd.DataFrame(mensual).round(2).to_csv(SALIDA / "diagnostico_V1_mensual.csv", index=False)

e = pd.read_csv(SALIDA / "evaluaciones_V1.csv").dropna()
mejor = e.objetivo_cal.max()
equi = []
for umbral in (0.005, 0.01, 0.02):
    c = e[e.objetivo_cal >= mejor - umbral]
    fila = {"umbral_NSE": umbral, "juegos": len(c), "de_total": len(e)}
    for p in ("FC", "beta", "LP", "PERC", "k1", "k2"):
        fila[f"{p}_min"], fila[f"{p}_max"] = c[p].min(), c[p].max()
    equi.append(fila)
pd.DataFrame(equi).round(3).to_csv(SALIDA / "diagnostico_V1_equifinalidad.csv", index=False)


def lyne_hollick(q, alfa=0.925):
    """Filtro de Lyne-Hollick, 3 pasadas (adelante, atras, adelante). Devuelve el flujo base."""
    def pasada(x):
        rapido = np.zeros_like(x)
        for i in range(1, len(x)):
            rapido[i] = min(x[i], max(0.0, alfa * rapido[i - 1] + (1 + alfa) / 2 * (x[i] - x[i - 1])))
        return x - rapido
    return pasada(pasada(pasada(q)[::-1])[::-1])


def bfi(serie, margen=10):
    """BFI sobre los tramos continuos de al menos 30 dias; sin los primeros y ultimos dias de cada tramo."""
    ok = serie.notna()
    tramos = (ok != ok.shift()).cumsum()
    base = total = 0.0
    for _, g in serie[ok].groupby(tramos[ok]):
        if len(g) >= 30:
            base += lyne_hollick(g.values)[margen:-margen].sum()
            total += g.values[margen:-margen].sum()
    return base / total


todo = m2[m2.index > "1998-12-31"]
resumen = {"BFI_filtro_obs": bfi(todo.q_obs), "BFI_filtro_M2_mismos_dias": bfi(todo.q.where(todo.q_obs.notna())),
           "qb_sobre_q_M2": todo.qb.sum() / todo.q.sum(), "L_min_mm": todo.L.min(), "L_medio_mm": todo.L.mean(),
           "L_max_mm": todo.L.max(), "dias_L_menor_5mm": int((todo.L < 5).sum()), "SM_min_mm": todo.SM.min(),
           "SM_medio_mm": todo.SM.mean(), "U_medio_mm": todo.U.mean()}
mm = todo.groupby(todo.index.month).agg(E=("E", "sum"), ETp=("ETp", "sum"))
for mes, v in (mm.E / mm.ETp).items():
    resumen[f"E_sobre_ETp_mes{mes:02d}"] = v
pd.Series(resumen).round(4).to_frame("valor").to_csv(SALIDA / "diagnostico_V1_resumen.csv")
print(pd.DataFrame(perc).round(2).to_string())
print(pd.Series(resumen).round(3).to_string())
