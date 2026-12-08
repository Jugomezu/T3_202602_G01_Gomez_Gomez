"""Diagnostico de M2 (V1 por defecto; V2 con argumento) despues de calibrar: busca errores que se compensan detras del NSE global.

Compara M2 y M1 (V1, mismos bloques A y B) en: sesgo por percentil del caudal observado (bajos, medios, altos, picos),
cociente simulado/observado de los maximos anuales, sesgo mensual, parte de flujo base, y cuan plana es la funcion
objetivo cerca del optimo (cuantos juegos de parametros quedan a menos de 0.005, 0.01 y 0.02 de NSE del mejor).
Con V1 el contraste es M1 V1; con otro experimento (V2) el contraste es M2 V1 (columna q_m1 = el otro modelo/ajuste).
Lee: resultados/m2/m2_<exp>_diaria.csv, evaluaciones_<exp>.csv; resultados/m1/m1_v1_diaria.csv (o m2_V1_diaria.csv).
Salidas (resultados/m2/): diagnostico_<exp>_percentiles.csv, _mensual.csv, _equifinalidad.csv, _resumen.csv
Uso: python codigo/17_diagnostico_m2_v1.py [V1|V2]
"""
import sys

import numpy as np
import pandas as pd

import forzantes as f

BLOQUES = {"A": ("1999", "2010"), "B": ("2011", "2022")}
HUMEDOS = [1999, 2003, 2007, 2008, 2010, 2011, 2017, 2022]   # terciles de P anual (enunciado 5.1), los de H12-H13
SECOS = [2001, 2002, 2009, 2012, 2014, 2015, 2016, 2020]
PERCENTILES = [(0, 50, "bajos (p0-50)"), (50, 90, "medios (p50-90)"), (90, 99, "altos (p90-99)"), (99, 100, "picos (p99-100)")]
SALIDA = f.RAIZ / "resultados/m2"
EXP = sys.argv[1] if len(sys.argv) > 1 else "V1"
OTRO = "M1" if EXP == "V1" else "M2 V1"
POR_ANOS = EXP in ("V3", "V4")   # en V3 y V4 los bloques son grupos de anos y no 1999-2010 / 2011-2022   # con quien se compara

m2 = pd.read_csv(SALIDA / f"m2_{EXP}_diaria.csv", parse_dates=["fecha"], index_col="fecha")
m1 = pd.read_csv(f.RAIZ / ("resultados/m1/m1_v1_diaria.csv" if EXP == "V1" else "resultados/m2/m2_V1_diaria.csv"),
                 parse_dates=["fecha"], index_col="fecha")
ev = m2[m2.index > "1998-12-31"].dropna(subset=["q_obs"]).copy()
ev["q_m1"] = m1.q.reindex(ev.index)


def sesgo_pct(sim, obs):
    return 100 * (sim.sum() - obs.sum()) / obs.sum()


perc, mensual = [], []
for bloque, (a, b) in BLOQUES.items():
    d = ev[ev.index.year.isin(HUMEDOS if bloque == "A" else SECOS)] if POR_ANOS else ev.loc[a:b]   # V3/V4: A = humedos, B = secos
    for modelo, col in ((f"M2 {EXP}" if EXP != "V1" else "M2", "q"), (OTRO, "q_m1")):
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
pd.DataFrame(perc).round(3).to_csv(SALIDA / f"diagnostico_{EXP}_percentiles.csv", index=False)
pd.DataFrame(mensual).round(2).to_csv(SALIDA / f"diagnostico_{EXP}_mensual.csv", index=False)

e = pd.read_csv(SALIDA / f"evaluaciones_{EXP}.csv").dropna()
mejor = e.objetivo_cal.max()
equi = []
for umbral in (0.005, 0.01, 0.02):
    c = e[e.objetivo_cal >= mejor - umbral]
    fila = {"umbral_NSE": umbral, "juegos": len(c), "de_total": len(e)}
    for p in ("FC", "beta", "LP", "PERC", "k1", "k2"):
        fila[f"{p}_min"], fila[f"{p}_max"] = c[p].min(), c[p].max()
    equi.append(fila)
pd.DataFrame(equi).round(3).to_csv(SALIDA / f"diagnostico_{EXP}_equifinalidad.csv", index=False)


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
fp = {}
for bloque in BLOQUES:
    d = ev[ev.index.year.isin(HUMEDOS if bloque == "A" else SECOS)] if POR_ANOS else ev.loc[BLOQUES[bloque][0]:BLOQUES[bloque][1]]
    for modelo, col in ((f"M2 {EXP}", "q"), (OTRO, "q_m1")):
        pico = d.q_obs >= np.percentile(d.q_obs, 90)
        fp[f"dias_sim_mayor_1.5obs_pct_{bloque}_{modelo}"] = 100 * float((d[col] > 1.5 * d.q_obs).mean())
        fp[f"dias_sim_menor_0.5obs_pct_{bloque}_{modelo}"] = 100 * float((d[col] < 0.5 * d.q_obs).mean())
        fp[f"corr_diaria_{bloque}_{modelo}"] = float(np.corrcoef(d[col], d.q_obs)[0, 1])
        fp[f"std_sim_sobre_std_obs_{bloque}_{modelo}"] = float(d[col].std() / d.q_obs.std())
resumen = {**fp, "BFI_filtro_obs": bfi(todo.q_obs), "BFI_filtro_M2_mismos_dias": bfi(todo.q.where(todo.q_obs.notna())),
           "qb_sobre_q_M2": todo.qb.sum() / todo.q.sum(), "L_min_mm": todo.L.min(), "L_medio_mm": todo.L.mean(),
           "L_max_mm": todo.L.max(), "dias_L_menor_5mm": int((todo.L < 5).sum()), "SM_min_mm": todo.SM.min(),
           "SM_medio_mm": todo.SM.mean(), "U_medio_mm": todo.U.mean()}
mm = todo.groupby(todo.index.month).agg(E=("E", "sum"), ETp=("ETp", "sum"))
for mes, v in (mm.E / mm.ETp).items():
    resumen[f"E_sobre_ETp_mes{mes:02d}"] = v
pd.Series(resumen).round(4).to_frame("valor").to_csv(SALIDA / f"diagnostico_{EXP}_resumen.csv")
print(pd.DataFrame(perc).round(2).to_string())
print(pd.Series(resumen).round(3).to_string())
